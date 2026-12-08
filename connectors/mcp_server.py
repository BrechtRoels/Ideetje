#!/usr/bin/env python3
"""MCP connector: use the experts selected for one engagement from your own AI (Claude Code, the AI Brain,
or any other MCP client). Standard library only.

Add it to Claude Code (the key comes from the engagement page, "Use from your own AI"):

    claude mcp add localexpert -e LOCALEXPERT_KEY=lx_... -- python3 /path/to/connectors/mcp_server.py

Settings (environment):
    LOCALEXPERT_KEY   the engagement's access key (required)
    LOCALEXPERT_URL   where the platform runs (default http://localhost:8000)

Tools:
    list_experts   the engagement and the experts selected for it
    ask_expert     ask one of them; returns the answer, confidence and whether an expert check is advised.
                   Each question costs credits, like on the platform.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

URL = os.environ.get("LOCALEXPERT_URL", "http://localhost:8000").rstrip("/")
KEY = os.environ.get("LOCALEXPERT_KEY", "")

TOOLS = [
    {
        "name": "list_experts",
        "description": "List the outside experts selected for this consultancy engagement on the LocalExpert "
                       "platform: who they are, their region, which expertise gap they fill and their price per question.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "ask_expert",
        "description": "Ask one of the selected experts a question. Costs credits (see list_experts). Send a short "
                       "brief with only what the expert needs for this question: no client names, no raw transcripts. "
                       "The answer says how confident it is and whether to have the expert check it in person.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "expert": {"type": "string", "description": "The expert's id or first name, from list_experts"},
                "question": {"type": "string"},
                "brief": {"type": "string", "description": "Short, anonymised context from the engagement"},
                "deadline": {"type": "string", "description": "Optional, YYYY-MM-DD"},
            },
            "required": ["expert", "question"],
        },
    },
]


def call(method: str, path: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(
        URL + path, method=method, data=json.dumps(body).encode() if body is not None else None,
        headers={"X-Access-Key": KEY, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        detail = json.loads(e.read() or b"{}").get("detail", str(e))
        raise RuntimeError(detail if isinstance(detail, str) else json.dumps(detail))
    except urllib.error.URLError as e:
        raise RuntimeError(f"The platform at {URL} is not reachable: {e.reason}")


def list_experts() -> str:
    d = call("GET", "/api/v1/experts")
    lines = [f"Engagement: {d['engagement']} · {d['credits']} credits left", ""]
    for e in d["experts"]:
        rating = f", rated {e['rating']} ({e['reviews']})" if e.get("rating") else ""
        lines.append(f"- {e['expert']} (id {e['expert_id']}) · {e['region']} · fills '{e['gap']}' · "
                     f"{e['price']} credits per question{rating}")
    if not d["experts"]:
        lines.append("No experts selected yet. Select them on the engagement page first.")
    return "\n".join(lines)


def ask_expert(args: dict) -> str:
    d = call("POST", "/api/v1/ask", {
        "expert": str(args.get("expert", "")), "question": args.get("question", ""),
        "brief": args.get("brief", ""), "deadline": args.get("deadline", ""),
    })
    flags = [f"confidence {d['confidence']}", f"answered by {d['answered_by']}"]
    if d["outside_expertise"]:
        flags.append("OUTSIDE this expert's expertise")
    if d["expert_check_advised"]:
        flags.append("expert check advised before deciding")
    return (f"{d['expert']} (fills '{d['gap']}'):\n\n{d['answer']}\n\n"
            f"[{' · '.join(flags)} · {d['charged']} credits charged, {d['credits_left']} left]")


def handle(msg: dict) -> dict | None:
    method, mid = msg.get("method"), msg.get("id")
    if mid is None:  # a notification: no reply
        return None
    if method == "initialize":
        version = (msg.get("params") or {}).get("protocolVersion", "2025-06-18")
        result = {"protocolVersion": version, "capabilities": {"tools": {}},
                  "serverInfo": {"name": "localexpert", "version": "0.1.0"}}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = msg.get("params") or {}
        try:
            if not KEY:
                raise RuntimeError("Set LOCALEXPERT_KEY to the engagement's key.")
            name = params.get("name")
            if name == "list_experts":
                text = list_experts()
            elif name == "ask_expert":
                text = ask_expert(params.get("arguments") or {})
            else:
                raise RuntimeError(f"Unknown tool {name}")
            result = {"content": [{"type": "text", "text": text}]}
        except Exception as exc:
            result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"Unknown method {method}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            reply = handle(json.loads(line))
        except json.JSONDecodeError:
            reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
