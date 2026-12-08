"""The expert pack standard: how an expert's knowledge is stored, checked and exchanged.

A pack is a plain folder of Markdown files, so an expert can write it in any tool:

    EXPERT.md        who I am, region, languages, what I do NOT answer
    cv.md            the CV the platform shows
    knowledge/*.md   one file per subject, with region, sources and "valid until"
    cases/*.md       anonymised past cases
    faq.md           questions I get often, with my answer

Each file may start with a short header between two '---' lines (key: value, lists as [a, b]).
The platform keeps the files in the pack_files table; the search index (passages) is built from them.
The full specification is standard/EXPERT-PACK-STANDARD.md.
"""
from __future__ import annotations

import io
import json
import re
import sqlite3
import zipfile
from datetime import date, timedelta
from pathlib import Path

from . import knowledge

ROOT = Path(__file__).resolve().parent.parent
CVS = Path(__file__).resolve().parent / "cvs.json"  # demo CVs per pack title, invented
KIT = ROOT / "standard"  # the specification, the instructions for any AI and the template

ALLOWED = re.compile(r"^(EXPERT\.md|cv\.md|faq\.md|knowledge/[\w .()&,'-]+\.md|cases/[\w .()&,'-]+\.md)$")
INDEXED = ("knowledge/", "cases/", "faq.md")  # what the expert's agent answers from
MAX_FILE = 200_000
MAX_FILES = 200


# ---------------------------------------------------------------- headers
def parse(text: str) -> tuple[dict, str]:
    """Split a file into its header (dict) and its body."""
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            value = [v.strip().strip("'\"") for v in value[1:-1].split(",") if v.strip()]
        else:
            value = value.strip("'\"")
        meta[key.strip().lower()] = value
    return meta, text[m.end():]


def header(meta: dict) -> str:
    def fmt(v):
        return "[" + ", ".join(v) + "]" if isinstance(v, list) else str(v)
    return "---\n" + "".join(f"{k}: {fmt(v)}\n" for k, v in meta.items() if v not in (None, "", [])) + "---\n\n"


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "subject"


def load_cvs() -> dict:
    return json.loads(CVS.read_text()) if CVS.exists() else {}


# ---------------------------------------------------------------- reading and writing a pack
def files(con: sqlite3.Connection, pack_id: int) -> dict[str, str]:
    return {r["path"]: r["body"] for r in con.execute(
        "SELECT path, body FROM pack_files WHERE pack_id = ? ORDER BY path", (pack_id,)
    )}


def put(con: sqlite3.Connection, pack_id: int, path: str, body: str) -> None:
    con.execute(
        "INSERT INTO pack_files (pack_id, path, body, updated) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(pack_id, path) DO UPDATE SET body = excluded.body, updated = excluded.updated",
        (pack_id, path, body, date.today().isoformat()),
    )


def reindex(con: sqlite3.Connection, pack_id: int) -> int:
    """Rebuild the search index of one pack from its files. Returns the number of notes."""
    con.execute("DELETE FROM passages WHERE pack_id = ?", (pack_id,))
    n = 0
    for path, body in files(con, pack_id).items():
        if path.startswith(INDEXED):
            n += knowledge.add_text(con, pack_id, path, parse(body)[1])
    return n


def replace_all(con: sqlite3.Connection, pack_id: int, new: dict[str, str]) -> int:
    """Use an imported or synced folder as the pack. The CV and EXPERT.md stay when the folder has none."""
    keep = {p: b for p, b in files(con, pack_id).items() if p in ("EXPERT.md", "cv.md") and p not in new}
    con.execute("DELETE FROM pack_files WHERE pack_id = ?", (pack_id,))
    for path, body in {**keep, **new}.items():
        put(con, pack_id, path, body)
    return reindex(con, pack_id)


def clean_path(name: str) -> str | None:
    """A file name from a zip or a folder, as a path inside the pack, or None when it is not part of the standard."""
    parts = [p for p in name.replace("\\", "/").split("/") if p and p != "."]
    if ".." in parts or not parts:
        return None
    # A zip often has one top folder (sophie-dumont/EXPERT.md): look for the standard names inside it.
    for i in range(len(parts)):
        path = "/".join(parts[i:])
        if ALLOWED.match(path):
            return path
    return None


def read_zip(data: bytes) -> dict[str, str]:
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise ValueError("That is not a valid .zip file.")
    out = {}
    for info in z.infolist():
        path = clean_path(info.filename)
        if path and not info.is_dir() and info.file_size <= MAX_FILE and len(out) < MAX_FILES:
            out[path] = z.read(info).decode("utf-8", errors="replace")
    if not out:
        raise ValueError("No pack files found. A pack has EXPERT.md, knowledge/*.md and so on: see the starter kit.")
    return out


def read_folder(folder: str) -> dict[str, str]:
    root = Path(folder).expanduser()
    if not root.is_dir():
        raise ValueError("That folder does not exist on this computer.")
    out = {}
    for f in sorted(root.rglob("*.md")):
        path = clean_path(str(f.relative_to(root)))
        if path and f.stat().st_size <= MAX_FILE and len(out) < MAX_FILES:
            out[path] = f.read_text(encoding="utf-8", errors="replace")
    if not out:
        raise ValueError("No pack files in that folder. A pack has EXPERT.md, knowledge/*.md and so on.")
    return out


def to_zip(pack_files: dict[str, str], top: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for path, body in pack_files.items():
            z.writestr(f"{top}/{path}", body)
    return buf.getvalue()


# ---------------------------------------------------------------- the check
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"(?<!\d)(\+\d{2}|0)\d{1,3}[ /.-]?\d{2,3}[ .-]?\d{2}[ .-]?\d{2}(?!\d)")
SECRET = re.compile(r"\b(confidential|under nda|vertrouwelijk|strictly private)\b", re.I)


def check(pack_files: dict[str, str]) -> list[dict]:
    """What a pack needs for the platform's agents to work well. level: ok, tip, fix (must fix before going live)."""
    out: list[dict] = []
    add = lambda level, text: out.append({"level": level, "text": text})
    today = date.today().isoformat()
    knowledge_files = {p: b for p, b in pack_files.items() if p.startswith("knowledge/")}
    cases = [p for p in pack_files if p.startswith("cases/")]

    if "EXPERT.md" not in pack_files:
        add("fix", "Add EXPERT.md: who you are, your region and what you do not answer.")
    else:
        meta, body = parse(pack_files["EXPERT.md"])
        if not meta.get("region"):
            add("tip", "EXPERT.md: add your region, so buyers know where your advice applies.")
        if not re.search(r"^#+\s*what i do not answer", body, re.I | re.M):
            add("tip", "EXPERT.md: add a section 'What I do not answer', so your agent knows when to say no.")
    if "cv.md" not in pack_files:
        add("tip", "Add cv.md, the CV buyers see before they select you.")

    if not knowledge_files:
        add("fix", "Add at least one file in knowledge/: your agent answers from these.")
    expired, missing = [], []
    for path, body in knowledge_files.items():
        meta, _ = parse(body)
        need = [k for k in ("region", "sources", "valid_until") if not meta.get(k)]
        if need:
            missing.append(f"{path} ({', '.join(n.replace('_', ' ') for n in need)})")
        elif str(meta["valid_until"]) < today:
            expired.append(f"{path} (valid until {meta['valid_until']})")
    for m in missing:
        add("tip", f"Add to {m}.")
    for e in expired:
        add("fix", f"Out of date: {e}. Review it and set a new date.")
    good = len(knowledge_files) - len(missing) - len(expired)
    if good:
        add("ok", f"{good} knowledge file{'s' if good > 1 else ''} with region, sources and a valid date.")

    if cases:
        add("ok", f"{len(cases)} anonymised case{'s' if len(cases) > 1 else ''}.")
    else:
        add("tip", "Add one or more anonymised cases in cases/: buyers trust real examples.")

    leaks = []
    for path, body in pack_files.items():
        if path == "cv.md":
            continue  # a CV may hold the expert's own contact details
        if EMAIL.search(body) or PHONE.search(body):
            leaks.append(f"{path}: e-mail address or phone number")
        if SECRET.search(body):
            leaks.append(f"{path}: marked confidential")
    for leak in leaks:
        add("fix", f"Remove client details before going live: {leak}.")
    if not leaks:
        add("ok", "No e-mail addresses, phone numbers or confidential markings found.")
    return out


def quality(con: sqlite3.Connection, pack_id: int) -> dict:
    """The line buyers see on the CV: how fresh and how well sourced the knowledge is."""
    pack_files = files(con, pack_id)
    last = con.execute("SELECT MAX(updated) FROM pack_files WHERE pack_id = ?", (pack_id,)).fetchone()[0]
    sourced = 0
    for path, body in pack_files.items():
        if path.startswith("knowledge/") and parse(body)[0].get("sources"):
            sourced += con.execute(
                "SELECT COUNT(*) FROM passages WHERE pack_id = ? AND source = ?", (pack_id, path)
            ).fetchone()[0]
    days = (date.today() - date.fromisoformat(last)).days if last else None
    return {
        "updated": last, "days": days, "sourced_notes": sourced,
        "cases": sum(1 for p in pack_files if p.startswith("cases/")), "files": len(pack_files),
    }


# ---------------------------------------------------------------- building packs
def expert_md(pack: dict, cv: dict | None = None) -> str:
    meta = {
        "name": pack["expert"].replace(" (fictional)", ""), "region": pack["region"], "subject": pack["topic"],
        "languages": cv["languages"] if cv else [], "price_per_question": pack["price"],
    }
    return header(meta) + (
        f"# {meta['name']}\n\n## What I know\n\n{pack.get('credential') or pack.get('description', '')}\n\n"
        f"## Who it is for\n\n{pack.get('description', '').replace(' Sample content invented for the demo, not real advice.', '')}\n\n"
        "## What I do not answer\n\n"
        f"- Questions outside {pack['topic'].lower()} or outside {pack['region']}.\n"
        "- Advice on one specific client file without the documents: book a call for that.\n"
        "- Anything that needs a signed legal or tax opinion.\n"
    )


def cv_md(name: str, cv: dict) -> str:
    lines = [header({"name": name, "headline": cv["headline"], "location": cv["location"],
                     "languages": cv["languages"], "years": cv["years"]}),
             f"# {name}\n\n{cv['headline']}\n\n## About\n\n{cv['summary']}\n\n## Highlights\n"]
    lines += [f"- {h}" for h in cv["highlights"]]
    lines.append("\n## Experience\n")
    for x in cv["experience"]:
        lines.append(f"### {x['role']} · {x['org']}, {x['place']} ({x['from']} – {x['to']})\n")
        lines += [f"- {p}" for p in x["points"]] + [""]
    lines.append("## Selected engagements\n")
    for x in cv["projects"]:
        lines.append(f"### {x['title']} ({x['client']}, {x['year']})\n\n{x['result']}\n")
    lines.append("## Education\n")
    lines += [f"- {x['degree']}, {x['school']}, {x['year']}" for x in cv["education"]]
    for title, key in (("Certifications", "certifications"), ("Memberships", "memberships")):
        lines.append(f"\n## {title}\n")
        lines += [f"- {x}" for x in cv[key]]
    lines.append(f"\n## Skills\n\n{', '.join(cv['skills'])}\n")
    return "\n".join(lines)


def seed_files(con: sqlite3.Connection, pack: dict, cv: dict | None) -> None:
    """Write a sample pack in the standard from what the demo already has (notes, CV). Some packs get a
    gap on purpose (an expired date, missing sources) so the check has something to show."""
    pid = pack["id"]
    name = pack["expert"].replace(" (fictional)", "")
    put(con, pid, "EXPERT.md", expert_md(pack, cv))
    if cv:
        put(con, pid, "cv.md", cv_md(name, cv))
    notes = "\n\n".join(r["text"] for r in con.execute(
        "SELECT text FROM passages WHERE pack_id = ? ORDER BY rowid", (pid,)
    ))
    if notes:
        meta = {
            "subject": pack["title"], "region": pack["region"],
            "sources": [f"{cv['years'] if cv else 10} years of own practice", "own case files", "official guidance"],
            "valid_until": (date.today() + timedelta(days=120 + pid * 9)).isoformat(),
        }
        if pid % 6 == 5:
            meta["valid_until"] = "2026-09-30"  # out of date on purpose
        elif pid % 9 == 2:
            meta.pop("sources")  # missing on purpose
        put(con, pid, f"knowledge/{slug(pack['title'])}.md", header(meta) + notes + "\n")
    for x in (cv or {}).get("projects", []):
        body = header({"region": pack["region"], "year": x["year"]}) + (
            f"# {x['title']}\n\n## Situation\n\n{x['client']}.\n\n## What I advised\n\n{x['title']}.\n\n"
            f"## Result\n\n{x['result']}\n"
        )
        put(con, pid, f"cases/{slug(x['title'])}.md", body)
    # Spread the "last updated" dates so the quality line differs per expert.
    con.execute(
        "UPDATE pack_files SET updated = ? WHERE pack_id = ?",
        ((date.today() - timedelta(days=(pid * 11) % 75 + 2)).isoformat(), pid),
    )
    reindex(con, pid)


def starter_kit(example: dict[str, str] | None) -> bytes:
    """The zip an expert downloads: specification, instructions for any AI, empty template, one example pack."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(KIT.rglob("*")):
            if f.is_file():
                z.writestr(f"expert-pack-starter-kit/{f.relative_to(KIT)}", f.read_text())
        for path, body in (example or {}).items():
            z.writestr(f"expert-pack-starter-kit/example-pack/{path}", body)
    return buf.getvalue()
