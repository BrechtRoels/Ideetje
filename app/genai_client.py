"""Minimal client for the PwC GenAI shared service. Copy this file into your project.

Depends on httpx only. Verified against the live service on 2026-11-15
(see ../references/endpoints.md for what each call returns).

Defaults use the openai.eu. IDs, which are approved for client-confidential data. Embeddings, rerank and Claude
have no EU variant in the catalogue; their approval status is open (see SKILL.md).

Config (first found wins): environment variables, a .env in the working directory,
~/.aibrain/genai.env.
    GENAI_API_KEY        required
    GENAI_BASE_URL       default https://genai-sharedservice-emea.pwc.com
    GENAI_API_VERSION    optional query parameter
    GENAI_LLM_MODEL, GENAI_STT_MODEL, GENAI_TTS_MODEL, GENAI_EMBEDDINGS_MODEL,
    GENAI_RERANK_MODEL   defaults below; see references/models.md

Every function has an async form (`name`) and a sync form (`name_sync`) where it matters.
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import random
import time
from pathlib import Path
from typing import Any, AsyncIterator, Iterator

import httpx


# ---------------------------------------------------------------- config
def _load_env() -> dict[str, str]:
    env: dict[str, str] = {}
    for f in (Path.home() / ".aibrain" / "genai.env", Path(".env")):  # later file wins
        if f.is_file():
            for line in f.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    env.update({k: v for k, v in os.environ.items() if k.startswith("GENAI_")})
    return env


_ENV = _load_env()
BASE_URL = _ENV.get("GENAI_BASE_URL", "https://genai-sharedservice-emea.pwc.com").rstrip("/")
API_KEY = _ENV.get("GENAI_API_KEY", "")
API_VERSION = _ENV.get("GENAI_API_VERSION", "")
LLM_MODEL = _ENV.get("GENAI_LLM_MODEL", "openai.eu.gpt-5.4-mini")
STT_MODEL = _ENV.get("GENAI_STT_MODEL", "openai.eu.gpt-4o-mini-transcribe")
TTS_MODEL = _ENV.get("GENAI_TTS_MODEL", "openai.eu.tts-1")
EMBEDDINGS_MODEL = _ENV.get("GENAI_EMBEDDINGS_MODEL", "azure.text-embedding-3-large")
RERANK_MODEL = _ENV.get("GENAI_RERANK_MODEL", "bedrock.cohere.rerank-3-5")

RETRY_STATUS = {408, 429, 500, 502, 503, 504}
MAX_RETRIES = 4
TIMEOUTS = {"llm": 120, "stt": 300, "tts": 120, "embed": 60, "rerank": 60}


class GenAIError(RuntimeError):
    """Non-retryable API error. `.status` and `.body` hold the response."""

    def __init__(self, status: int, body: str):
        super().__init__(f"HTTP {status}: {body[:500]}")
        self.status, self.body = status, body


def _headers(json_body: bool = True) -> dict[str, str]:
    if not API_KEY:
        raise RuntimeError("GENAI_API_KEY is not set (env, .env or ~/.aibrain/genai.env)")
    h = {"api-key": API_KEY}  # `Authorization: Bearer` also works; api-key is the documented form
    if json_body:
        h["Content-Type"] = "application/json"
    return h


def _params() -> dict[str, str]:
    return {"api-version": API_VERSION} if API_VERSION else {}


def _delay(attempt: int, resp: httpx.Response | None) -> float:
    if resp is not None and (ra := resp.headers.get("retry-after")):
        try:
            return min(float(ra), 60.0)
        except ValueError:
            pass
    return min(2 ** attempt, 30) + random.random()  # 1s, 2s, 4s, 8s + jitter


def _raise(resp: httpx.Response) -> None:
    if resp.status_code >= 400:
        raise GenAIError(resp.status_code, resp.text)


# ---------------------------------------------------------------- transport
def _request_sync(method: str, path: str, *, timeout: float, **kw) -> httpx.Response:
    last: Exception | None = None
    for attempt in range(MAX_RETRIES):
        resp = None
        try:
            with httpx.Client(timeout=timeout) as c:
                resp = c.request(method, BASE_URL + path, params=_params(), **kw)
            if resp.status_code not in RETRY_STATUS:
                _raise(resp)
                return resp
            last = GenAIError(resp.status_code, resp.text)
        except (httpx.TransportError, OSError) as e:
            last = e
        if attempt < MAX_RETRIES - 1:
            time.sleep(_delay(attempt, resp))
    raise last  # type: ignore[misc]


async def _request(method: str, path: str, *, timeout: float, **kw) -> httpx.Response:
    last: Exception | None = None
    for attempt in range(MAX_RETRIES):
        resp = None
        try:
            async with httpx.AsyncClient(timeout=timeout) as c:
                resp = await c.request(method, BASE_URL + path, params=_params(), **kw)
            if resp.status_code not in RETRY_STATUS:
                _raise(resp)
                return resp
            last = GenAIError(resp.status_code, resp.text)
        except (httpx.TransportError, OSError) as e:
            last = e
        if attempt < MAX_RETRIES - 1:
            await asyncio.sleep(_delay(attempt, resp))
    raise last  # type: ignore[misc]


# ---------------------------------------------------------------- models
def models_sync() -> list[dict[str, Any]]:
    """Model catalogue. Note: GET /models works, GET /v1/models is blocked (403)."""
    return _request_sync("GET", "/models", timeout=60, headers=_headers(False)).json()["data"]


# ---------------------------------------------------------------- LLM (Responses API)
def output_text(data: dict[str, Any]) -> str:
    """Concatenate all output_text parts of a /v1/responses reply."""
    parts = [
        c.get("text", "")
        for item in data.get("output", [])
        if item.get("type") == "message"
        for c in item.get("content", [])
        if c.get("type") == "output_text"
    ]
    return "".join(parts)


def function_calls(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Function calls in a reply: [{'call_id', 'name', 'arguments': dict}]."""
    return [
        {"call_id": i["call_id"], "name": i["name"], "arguments": json.loads(i.get("arguments") or "{}")}
        for i in data.get("output", [])
        if i.get("type") == "function_call"
    ]


def _llm_body(input, model, instructions, max_output_tokens, temperature, effort, schema, tools, extra) -> dict:
    body: dict[str, Any] = {"model": model or LLM_MODEL, "input": input}
    if instructions:
        body["instructions"] = instructions
    if max_output_tokens:
        body["max_output_tokens"] = max_output_tokens
    if temperature is not None:
        body["temperature"] = temperature
    if effort:
        body["reasoning"] = {"effort": effort}
    if schema:
        body["text"] = {"format": {"type": "json_schema", "name": "result", "strict": True, "schema": schema}}
    if tools:
        body["tools"] = tools
    body.update(extra)
    return body


async def respond(input, *, model=None, instructions=None, max_output_tokens=None, temperature=None,
                  effort=None, schema=None, tools=None, **extra) -> dict[str, Any]:
    """POST /v1/responses. `input` is a string or a list of {'role','content'} messages.
    Returns the full response dict; use output_text() / function_calls() on it."""
    body = _llm_body(input, model, instructions, max_output_tokens, temperature, effort, schema, tools, extra)
    r = await _request("POST", "/v1/responses", timeout=TIMEOUTS["llm"], headers=_headers(), json=body)
    return r.json()


def respond_sync(input, *, model=None, instructions=None, max_output_tokens=None, temperature=None,
                 effort=None, schema=None, tools=None, **extra) -> dict[str, Any]:
    body = _llm_body(input, model, instructions, max_output_tokens, temperature, effort, schema, tools, extra)
    r = _request_sync("POST", "/v1/responses", timeout=TIMEOUTS["llm"], headers=_headers(), json=body)
    return r.json()


async def complete(prompt: str, **kw) -> str:
    """Shortcut: prompt in, text out."""
    return output_text(await respond(prompt, **kw))


async def stream(input, *, model=None, instructions=None, **extra) -> AsyncIterator[str]:
    """Yield text deltas. Events are `data: {...}` lines (no `event:` lines); only
    type == response.output_text.delta carries text. No retry once streaming has started."""
    body = _llm_body(input, model, instructions, None, None, None, None, None, extra)
    body["stream"] = True
    async with httpx.AsyncClient(timeout=TIMEOUTS["llm"]) as c:
        async with c.stream("POST", BASE_URL + "/v1/responses", params=_params(), headers=_headers(), json=body) as r:
            if r.status_code >= 400:
                raise GenAIError(r.status_code, (await r.aread()).decode(errors="replace"))
            async for line in r.aiter_lines():
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    return
                try:
                    ev = json.loads(payload)
                except json.JSONDecodeError:
                    continue
                if ev.get("type") == "response.output_text.delta" and ev.get("delta"):
                    yield ev["delta"]


# ---------------------------------------------------------------- speech to text
def transcribe_sync(path: str | Path, *, model: str | None = None, response_format: str = "json",
                    language: str | None = None, prompt: str | None = None) -> dict[str, Any]:
    """POST /v1/audio/transcriptions (multipart). Returns the JSON dict ({'text', 'usage', ...}).
    response_format: 'json' or 'text' for gpt-4o-* models; 'verbose_json' (segments) only for
    whisper-1; 'diarized_json' only for gpt-4o-transcribe-diarize."""
    p = Path(path)
    mime = {".wav": "audio/wav", ".mp3": "audio/mpeg", ".flac": "audio/flac", ".m4a": "audio/mp4",
            ".ogg": "audio/ogg", ".webm": "audio/webm", ".mp4": "audio/mp4"}.get(p.suffix.lower(), "application/octet-stream")
    data = {"model": model or STT_MODEL, "response_format": response_format}
    if language:
        data["language"] = language
    if prompt:
        data["prompt"] = prompt
    r = _request_sync("POST", "/v1/audio/transcriptions", timeout=TIMEOUTS["stt"], headers=_headers(False),
                      data=data, files={"file": (p.name, p.read_bytes(), mime)})
    return r.json() if response_format != "text" else {"text": r.text.strip()}


async def transcribe(path: str | Path, **kw) -> dict[str, Any]:
    return await asyncio.to_thread(transcribe_sync, path, **kw)


# ---------------------------------------------------------------- text to speech
def speak_sync(text: str, out_path: str | Path, *, voice: str = "alloy", model: str | None = None) -> Path:
    """Classic TTS: POST /v1/audio/speech -> binary MP3. Models: tts-1, tts-1-hd, vertex_ai.chirp.
    Voices on tts-1: alloy, ash, echo, fable, nova, onyx, sage, shimmer (marin etc. are rejected)."""
    r = _request_sync("POST", "/v1/audio/speech", timeout=TIMEOUTS["tts"], headers=_headers(),
                      json={"model": model or TTS_MODEL, "input": text, "voice": voice, "response_format": "mp3"})
    Path(out_path).write_bytes(r.content)
    return Path(out_path)


def speak_gpt_audio_sync(text: str, out_path: str | Path, *, voice: str = "marin",
                         model: str = "openai.eu.gpt-audio-mini-2025-12-15", style: str | None = None) -> dict[str, Any]:
    """Newer TTS route: a gpt-audio chat model speaks the text via /v1/chat/completions.
    Accepts the newer voices (marin, cedar, coral, verse, ballad, ...). Returns {'path', 'transcript'}.
    `style` is a plain-language steer such as 'calm, slow, warm' (steering strength untested)."""
    instruction = "Say exactly the following text aloud, word for word, and add nothing before or after it."
    if style:
        instruction += f" Delivery: {style}."
    r = _request_sync("POST", "/v1/chat/completions", timeout=TIMEOUTS["tts"], headers=_headers(), json={
        "model": model, "modalities": ["text", "audio"], "audio": {"voice": voice, "format": "mp3"},
        "messages": [{"role": "user", "content": f"{instruction}\n\n{text}"}]})
    audio = r.json()["choices"][0]["message"]["audio"]
    Path(out_path).write_bytes(base64.b64decode(audio["data"]))
    return {"path": Path(out_path), "transcript": audio.get("transcript")}


# ---------------------------------------------------------------- embeddings and rerank
async def embed(texts: list[str], *, model: str | None = None, dimensions: int | None = None) -> list[list[float]]:
    """POST /v1/embeddings. text-embedding-3-large returns 3072 dims by default; pass
    `dimensions` to shorten. Results are sorted by index."""
    body: dict[str, Any] = {"model": model or EMBEDDINGS_MODEL, "input": texts}
    if dimensions:
        body["dimensions"] = dimensions
    r = await _request("POST", "/v1/embeddings", timeout=TIMEOUTS["embed"], headers=_headers(), json=body)
    return [d["embedding"] for d in sorted(r.json()["data"], key=lambda d: d["index"])]


async def rerank(query: str, documents: list[str], *, top_n: int = 8, model: str | None = None) -> list[dict[str, Any]]:
    """POST /v1/rerank -> [{'index', 'relevance_score'}], best first."""
    r = await _request("POST", "/v1/rerank", timeout=TIMEOUTS["rerank"], headers=_headers(),
                       json={"model": model or RERANK_MODEL, "query": query, "documents": documents, "top_n": top_n})
    return r.json()["results"]


# ---------------------------------------------------------------- Anthropic-native route
async def messages(model: str, messages: list[dict[str, Any]], *, max_tokens: int = 1024, **extra) -> dict[str, Any]:
    """POST /v1/messages (Anthropic Messages API) for Claude models, e.g.
    'bedrock.anthropic.claude-sonnet-5-5'. api-key, x-api-key and Bearer all authenticate."""
    h = {**_headers(), "anthropic-version": "2023-06-01"}
    r = await _request("POST", "/v1/messages", timeout=TIMEOUTS["llm"], headers=h,
                       json={"model": model, "max_tokens": max_tokens, "messages": messages, **extra})
    return r.json()


if __name__ == "__main__":  # python genai_client.py "your prompt"
    import sys

    print(asyncio.run(complete(" ".join(sys.argv[1:]) or "Reply OK")))
