"""Turn files and text into searchable passages, and search them."""
from __future__ import annotations

import io
import re
import sqlite3

PASSAGE_CHARS = 500


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader

        return "\n\n".join((page.extract_text() or "") for page in PdfReader(io.BytesIO(data)).pages)
    if name.endswith(".docx"):
        import docx

        return "\n\n".join(p.text for p in docx.Document(io.BytesIO(data)).paragraphs)
    if name.endswith((".txt", ".md")):
        return data.decode("utf-8", errors="replace")
    raise ValueError("Use a PDF, Word (.docx), .txt or .md file.")


def split_passages(text: str) -> list[str]:
    """Group paragraphs into passages of roughly PASSAGE_CHARS characters."""
    paragraphs = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", text)]
    passages: list[str] = []
    current = ""
    for para in filter(None, paragraphs):
        while len(para) > PASSAGE_CHARS * 2:  # a very long paragraph: cut it
            passages.append(para[:PASSAGE_CHARS])
            para = para[PASSAGE_CHARS:]
        if current and len(current) + len(para) > PASSAGE_CHARS:
            passages.append(current)
            current = para
        else:
            current = f"{current}\n{para}".strip()
    if current:
        passages.append(current)
    return passages


def add_text(con: sqlite3.Connection, pack_id: int, source: str, text: str) -> int:
    passages = split_passages(text)
    con.executemany(
        "INSERT INTO passages (text, pack_id, source) VALUES (?, ?, ?)",
        [(p, pack_id, source) for p in passages],
    )
    return len(passages)


def search(con: sqlite3.Connection, pack_id: int, question: str, limit: int = 6) -> list[dict]:
    """Best-matching passages of one pack. Falls back to the first passages when nothing matches."""
    words = [w for w in re.findall(r"\w+", question.lower()) if len(w) > 2]
    rows: list = []
    if words:
        match = " OR ".join(f'"{w}"' for w in dict.fromkeys(words))
        rows = con.execute(
            "SELECT text, source FROM passages WHERE passages MATCH ? AND pack_id = ? ORDER BY bm25(passages) LIMIT ?",
            (match, pack_id, limit),
        ).fetchall()
    if not rows:
        rows = con.execute(
            "SELECT text, source FROM passages WHERE pack_id = ? LIMIT ?", (pack_id, limit)
        ).fetchall()
    return [{"text": r["text"], "source": r["source"]} for r in rows]


def top_packs(con: sqlite3.Connection, text: str, limit: int = 3, strict: bool = False) -> list[int]:
    """The published packs whose passages match the text best, best first.
    strict: a passage must contain every word, so a loose match does not suggest the wrong expert."""
    words = [w for w in re.findall(r"\w+", text.lower()) if len(w) > 3]
    if not words:
        return []
    match = (" AND " if strict else " OR ").join(f'"{w}"' for w in dict.fromkeys(words))
    rows = con.execute(
        "SELECT pack_id FROM passages WHERE passages MATCH ? "
        "AND pack_id IN (SELECT id FROM packs WHERE published = 1) ORDER BY bm25(passages)",
        (match,),
    ).fetchall()
    return list(dict.fromkeys(int(r["pack_id"]) for r in rows))[:limit]
