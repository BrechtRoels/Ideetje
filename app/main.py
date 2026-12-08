"""Expert-knowledge marketplace demo. Start with: uvicorn app.main:app --reload"""
from __future__ import annotations

import json
import re
import secrets
from datetime import date, timedelta
from pathlib import Path

import httpx
from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import agent, db, knowledge, seed, standard

STATIC = Path(__file__).resolve().parent.parent / "static"
CONNECTOR = Path(__file__).resolve().parent.parent / "connectors" / "mcp_server.py"
CREDIT_BUNDLE = 20

app = FastAPI(title="Expert marketplace demo")

db.init()
with db.connect() as _con:
    seed.run(_con)


# ---------------------------------------------------------------- helpers
def pack_dict(row) -> dict:
    d = dict(row)
    d["samples"] = json.loads(d["samples"])
    d["published"] = bool(d["published"])
    return d


def get_pack(con, pack_id: int) -> dict:
    row = con.execute("SELECT * FROM packs WHERE id = ?", (pack_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Pack not found.")
    return pack_dict(row)


def rating_info(con, pack_id: int) -> dict:
    """Average rating, number of reviews and the best written review of one expert."""
    row = con.execute("SELECT COUNT(*) AS n, AVG(rating) AS avg FROM reviews WHERE pack_id = ?", (pack_id,)).fetchone()
    quote = con.execute(
        "SELECT comment, author, rating FROM reviews WHERE pack_id = ? AND comment != '' ORDER BY rating DESC, id DESC LIMIT 1",
        (pack_id,),
    ).fetchone()
    return {
        "rating": round(row["avg"], 1) if row["n"] else None,
        "reviews": row["n"],
        "quote": dict(quote) if quote else None,
    }


def credits(con) -> int:
    return con.execute("SELECT credits FROM wallet WHERE id = 1").fetchone()[0]


def packet_for(pack: dict, question: str, situation: str = "", gap: str = "", deadline: str = "") -> dict:
    """The standard question packet: the same for the platform's agent, an expert's own agent or the expert."""
    return {
        "standard": "expert-pack/1", "expert": pack["title"], "question": question.strip(), "gap": gap,
        "region": pack["region"], "brief": situation, "reuse_allowed": False, "deadline": deadline or None,
    }


def answer_packet(con, pack: dict, packet: dict) -> dict:
    """Send a question packet to whoever answers for this expert, and get a standard answer back."""
    if pack.get("agent_url"):
        try:
            r = httpx.post(pack["agent_url"], json=packet, timeout=60)
            r.raise_for_status()
            out = r.json()
            if isinstance(out.get("answer"), str) and out["answer"].strip():
                return {
                    "answer": out["answer"], "sources": [],
                    "confidence": out.get("confidence") if out.get("confidence") in ("high", "medium", "low") else "medium",
                    "outside_expertise": bool(out.get("outside_expertise")),
                    "expert_check_advised": bool(out.get("expert_check_advised")),
                    "mode": "own", "answered_by": f"{pack['expert'].replace(' (fictional)', '')}'s own agent",
                }
        except Exception as exc:  # the expert's own agent is down: the platform's agent answers instead
            print(f"Own agent of pack {pack['id']} did not answer: {exc}")
    passages = knowledge.search(con, pack["id"], packet["question"])
    result = agent.answer(pack, packet["question"], passages, packet.get("brief", ""))
    return {**result, "answered_by": "Platform agent" + (" (own agent unreachable)" if pack.get("agent_url") else "")}


def ask_pack(
    con, pack: dict, question: str, channel: str, phase_id: int | None = None, situation: str = "", why: str = "",
    need_id: int | None = None, gap: str = "", deadline: str = "",
) -> dict:
    """Answer a question and charge the wallet. Shared by the engagement page and the connectors."""
    question = question.strip()
    if not question:
        raise HTTPException(400, "Ask a question.")
    if credits(con) < pack["price"]:
        raise HTTPException(402, f"Not enough credits. This expert costs {pack['price']} per question.")
    if need_id and not gap:
        row = con.execute("SELECT name FROM needs WHERE id = ?", (need_id,)).fetchone()
        gap = row["name"] if row else ""
    result = answer_packet(con, pack, packet_for(pack, question, situation, gap, deadline))
    charged = 0 if result["mode"] == "empty" else pack["price"]
    if charged:
        con.execute("UPDATE wallet SET credits = credits - ? WHERE id = 1", (charged,))
        question_id = con.execute(
            "INSERT INTO questions (pack_id, question, answer, credits, channel, phase_id, why, need_id, "
            "confidence, outside, check_advised, answered_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (pack["id"], question, result["answer"], charged, channel, phase_id, why, need_id,
             result["confidence"], int(result["outside_expertise"]), int(result["expert_check_advised"]),
             result["answered_by"]),
        ).lastrowid
    else:
        question_id = None
    return {
        **result, "charged": charged, "credits": credits(con), "question_id": question_id,
        "expert": pack["expert"], "pack_title": pack["title"], "region": pack["region"], "why": why,
        "outside": result["outside_expertise"], "check_advised": result["expert_check_advised"],
        **rating_info(con, pack["id"]),
    }


# ---------------------------------------------------------------- request bodies
class NewPack(BaseModel):
    title: str = Field(min_length=3)
    expert: str = Field(min_length=2)
    region: str = Field(min_length=2)
    topic: str = Field(min_length=2)
    description: str = ""
    credential: str = ""
    price: int = Field(default=1, ge=1, le=50)


class Publish(BaseModel):
    published: bool


class Question(BaseModel):
    question: str


class InterviewAnswer(BaseModel):
    answer: str = ""


class NewProject(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    team: str = Field(default="", max_length=2000)


class Done(BaseModel):
    done: bool


class Pick(BaseModel):
    question: str
    pack_id: int
    why: str = ""
    need_id: int | None = None


class Select(BaseModel):
    pack_id: int
    selected: bool


class Review(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=300)


class FolderSync(BaseModel):
    path: str = Field(default="", max_length=500)


class AgentUrl(BaseModel):
    url: str = Field(default="", max_length=500)


class Packet(BaseModel):
    """The standard question packet, as a consultancy's own AI sends it."""
    expert: int | str
    question: str = Field(min_length=3, max_length=2000)
    brief: str = Field(default="", max_length=4000)
    deadline: str = Field(default="", max_length=40)


class ConnectQuestion(BaseModel):
    question: str
    key: str | None = None


# ---------------------------------------------------------------- state and wallet
@app.get("/api/state")
def state():
    with db.connect() as con:
        return {"credits": credits(con), "ai_live": agent.ai_live(), "bundle": CREDIT_BUNDLE}


@app.post("/api/wallet/buy")
def buy_credits():
    with db.connect() as con:
        con.execute("UPDATE wallet SET credits = credits + ? WHERE id = 1", (CREDIT_BUNDLE,))
        return {"credits": credits(con)}


# ---------------------------------------------------------------- packs
@app.get("/api/packs")
def list_packs(all: bool = False):
    with db.connect() as con:
        rows = con.execute(
            "SELECT p.*, (SELECT COUNT(*) FROM passages WHERE pack_id = p.id) AS passages, "
            "(SELECT COUNT(*) FROM questions WHERE pack_id = p.id) AS asked "
            "FROM packs p WHERE ? OR p.published = 1 ORDER BY p.id",
            (all,),
        ).fetchall()
        return [{**pack_dict(r), **rating_info(con, r["id"])} for r in rows]


@app.get("/api/packs/{pack_id}")
def read_pack(pack_id: int):
    with db.connect() as con:
        pack = get_pack(con, pack_id)
        pack["sources"] = [
            dict(r)
            for r in con.execute(
                "SELECT source, COUNT(*) AS passages FROM passages WHERE pack_id = ? GROUP BY source", (pack_id,)
            )
        ]
        pack["passages"] = sum(s["passages"] for s in pack["sources"])
        pack_files = standard.files(con, pack_id)
        pack["files"] = [
            {"path": path, "valid_until": standard.parse(body)[0].get("valid_until", "")}
            for path, body in pack_files.items()
        ]
        pack["check"] = standard.check(pack_files)
        pack["quality"] = standard.quality(con, pack_id)
        pack.update(rating_info(con, pack_id))
        pack["review_list"] = [
            dict(r) for r in con.execute(
                "SELECT rating, comment, author FROM reviews WHERE pack_id = ? ORDER BY id DESC LIMIT 20", (pack_id,)
            )
        ]
        return pack


@app.get("/api/packs/{pack_id}/cv")
def read_cv(pack_id: int):
    """The expert's CV, what the platform checked, ratings and reviews: what a buyer looks at before selecting."""
    cvs = standard.load_cvs()
    with db.connect() as con:
        pack = get_pack(con, pack_id)
        cv = cvs.get(pack["title"])
        answered = con.execute("SELECT COUNT(*) FROM questions WHERE pack_id = ?", (pack_id,)).fetchone()[0]
        reviews = [
            dict(r) for r in con.execute(
                "SELECT rating, comment, author FROM reviews WHERE pack_id = ? AND comment != '' ORDER BY id DESC LIMIT 5",
                (pack_id,),
            )
        ]
        # Demo: the sample experts count as checked by the platform; experts who sign up themselves do not yet.
        checks = (
            {"identity": True, "diplomas": True, "references": 2 + pack_id % 2, "checked": "October 2026"}
            if cv else None
        )
        return {
            "pack_id": pack_id, "expert": pack["expert"], "title": pack["title"], "region": pack["region"],
            "topic": pack["topic"], "price": pack["price"], "credential": pack["credential"],
            "cv": cv, "checks": checks, "answered": answered, "review_list": reviews, **rating_info(con, pack_id),
            "quality": standard.quality(con, pack_id), "own_agent": bool(pack.get("agent_url")),
        }


@app.post("/api/packs")
def create_pack(body: NewPack):
    with db.connect() as con:
        cur = con.execute(
            "INSERT INTO packs (title, expert, region, topic, description, credential, price) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (body.title, body.expert, body.region, body.topic, body.description, body.credential, body.price),
        )
        standard.put(con, cur.lastrowid, "EXPERT.md", standard.expert_md(get_pack(con, cur.lastrowid)))
        return {"id": cur.lastrowid}


@app.post("/api/packs/{pack_id}/publish")
def publish_pack(pack_id: int, body: Publish):
    with db.connect() as con:
        get_pack(con, pack_id)
        if body.published and not con.execute(
            "SELECT 1 FROM passages WHERE pack_id = ? LIMIT 1", (pack_id,)
        ).fetchone():
            raise HTTPException(400, "Add knowledge first: upload a document or answer interview questions.")
        if body.published:
            fixes = [c["text"] for c in standard.check(standard.files(con, pack_id)) if c["level"] == "fix"]
            if fixes:
                raise HTTPException(400, "Fix this first: " + fixes[0])
        con.execute("UPDATE packs SET published = ? WHERE id = ?", (int(body.published), pack_id))
        return {"published": body.published}


@app.post("/api/packs/{pack_id}/upload")
def upload(pack_id: int, file: UploadFile = File(...)):
    """A .zip in the pack standard replaces the pack; any other document becomes one knowledge file."""
    data = file.file.read()
    name = file.filename or ""
    with db.connect() as con:
        get_pack(con, pack_id)
        if name.lower().endswith(".zip"):
            try:
                found = standard.read_zip(data)
            except ValueError as exc:
                raise HTTPException(400, str(exc))
            notes = standard.replace_all(con, pack_id, found)
            return {"passages": notes, "files": len(found), "kind": "pack"}
        try:
            text = knowledge.extract_text(name, data)
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        except Exception:
            raise HTTPException(400, "Could not read that file.")
        if not text.strip():
            raise HTTPException(400, "No text found in that file (a scanned PDF has no text).")
        stem = Path(name).stem
        path = f"knowledge/{standard.slug(stem)}.md"
        meta, body = standard.parse(text) if name.lower().endswith(".md") else ({}, text)
        standard.put(con, pack_id, path, standard.header({"subject": stem, **meta}) + body)
        notes = standard.reindex(con, pack_id)
        return {"passages": notes, "files": 1, "kind": "document", "path": path}


@app.post("/api/packs/{pack_id}/sync")
def sync_folder(pack_id: int, body: FolderSync):
    """Read the pack from a folder on this computer (for example a synced Drive, SharePoint or Git folder).
    An empty path syncs the folder used last time."""
    with db.connect() as con:
        pack = get_pack(con, pack_id)
        folder = body.path.strip() or pack["sync_path"]
        if not folder:
            raise HTTPException(400, "Give the folder of your pack.")
        try:
            found = standard.read_folder(folder)
        except ValueError as exc:
            raise HTTPException(400, str(exc))
        notes = standard.replace_all(con, pack_id, found)
        con.execute("UPDATE packs SET sync_path = ? WHERE id = ?", (folder, pack_id))
        return {"passages": notes, "files": len(found)}


@app.get("/api/packs/{pack_id}/download")
def download_pack(pack_id: int):
    """The pack as a folder in the standard, zipped: to edit in any tool and upload or sync again."""
    with db.connect() as con:
        pack = get_pack(con, pack_id)
        top = standard.slug(pack["expert"].replace(" (fictional)", "")) + "-pack"
        data = standard.to_zip(standard.files(con, pack_id), top)
    return Response(data, media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{top}.zip"'})


@app.get("/api/standard/starter-kit")
def starter_kit():
    """Specification, instructions for any AI tool, an empty template and one example pack."""
    with db.connect() as con:
        row = con.execute("SELECT id FROM packs WHERE title LIKE 'Store leases in Brussels%'").fetchone()
        example = standard.files(con, row["id"]) if row else None
    return Response(standard.starter_kit(example), media_type="application/zip",
                    headers={"Content-Disposition": 'attachment; filename="expert-pack-starter-kit.zip"'})


@app.post("/api/packs/{pack_id}/agent")
def set_agent(pack_id: int, body: AgentUrl):
    """Bring your own agent: questions for this pack go to the expert's own endpoint. Empty url: stop."""
    url = body.url.strip()
    if url and not re.match(r"^https?://", url):
        raise HTTPException(400, "Give a web address that starts with http:// or https://.")
    with db.connect() as con:
        get_pack(con, pack_id)
        con.execute("UPDATE packs SET agent_url = ? WHERE id = ?", (url, pack_id))
        return {"agent_url": url}


@app.post("/api/packs/{pack_id}/agent/test")
def test_agent(pack_id: int):
    """Send a sample question packet to the expert's own agent and show what comes back. Free."""
    with db.connect() as con:
        pack = get_pack(con, pack_id)
        if not pack["agent_url"]:
            raise HTTPException(400, "No agent connected.")
        packet = packet_for(pack, f"What should a newcomer know first about {pack['topic'].lower()}?",
                            "Connection test from the platform", "Connection test")
        try:
            r = httpx.post(pack["agent_url"], json=packet, timeout=60)
            r.raise_for_status()
            out = r.json()
        except Exception as exc:
            raise HTTPException(502, f"Your agent did not answer: {str(exc)[:200]}")
        problems = [k for k in ("answer", "confidence", "outside_expertise", "expert_check_advised") if k not in out]
        return {"ok": not problems, "missing": problems, "answer": str(out.get("answer", ""))[:400]}


@app.post("/demo/own-agent/{pack_id}")
def demo_own_agent(pack_id: int, packet: dict):
    """Stands in for an expert's own agent running in their own environment. It speaks the standard:
    a question packet in, a standard answer out. A real one would run on the expert's side."""
    with db.connect() as con:
        pack = get_pack(con, pack_id)
        q = str(packet.get("question", ""))
        r = agent.answer(pack, q, knowledge.search(con, pack_id, q), str(packet.get("brief", "")))
    return {k: r[k] for k in ("answer", "confidence", "outside_expertise", "expert_check_advised")}


# ---------------------------------------------------------------- expert interview
@app.get("/api/packs/{pack_id}/interview")
def interview_state(pack_id: int):
    with db.connect() as con:
        get_pack(con, pack_id)
        rows = con.execute(
            "SELECT question, answer FROM interview WHERE pack_id = ? ORDER BY id", (pack_id,)
        ).fetchall()
        return [dict(r) for r in rows]


@app.post("/api/packs/{pack_id}/interview")
def interview_step(pack_id: int, body: InterviewAnswer):
    """Save the answer to the open question (if any) and return the next question."""
    with db.connect() as con:
        pack = get_pack(con, pack_id)
        open_q = con.execute(
            "SELECT id, question FROM interview WHERE pack_id = ? AND answer IS NULL ORDER BY id LIMIT 1", (pack_id,)
        ).fetchone()
        if open_q:
            if not body.answer.strip():
                return {"question": open_q["question"]}
            con.execute("UPDATE interview SET answer = ? WHERE id = ?", (body.answer.strip(), open_q["id"]))
            path = "knowledge/interview.md"
            old = standard.files(con, pack_id).get(path) or standard.header({
                "subject": f"Interview: {pack['topic']}", "region": pack["region"], "sources": ["Expert interview"],
                "valid_until": (date.today() + timedelta(days=365)).isoformat(),
            })
            standard.put(con, pack_id, path, old + f"\n## {open_q['question']}\n\n{body.answer.strip()}\n")
            standard.reindex(con, pack_id)
        history = [
            dict(r)
            for r in con.execute(
                "SELECT question, answer FROM interview WHERE pack_id = ? AND answer IS NOT NULL ORDER BY id",
                (pack_id,),
            )
        ]
        question = agent.next_interview_question(pack, history)
        con.execute("INSERT INTO interview (pack_id, question) VALUES (?, ?)", (pack_id, question))
        return {"question": question}


# ---------------------------------------------------------------- buyer projects
def get_phase(con, phase_id: int) -> dict:
    row = con.execute(
        "SELECT ph.*, pr.title AS project FROM phases ph JOIN projects pr ON pr.id = ph.project_id WHERE ph.id = ?",
        (phase_id,),
    ).fetchone()
    if not row:
        raise HTTPException(404, "Phase not found.")
    return dict(row)


def situation_of(phase: dict) -> str:
    return f"they are a consultancy working on the engagement '{phase['project']}'"


@app.get("/api/examples")
def examples():
    return seed.EXAMPLES


@app.get("/api/projects")
def list_projects():
    with db.connect() as con:
        out = []
        for pr in con.execute("SELECT id, title FROM projects ORDER BY id DESC"):
            needs = con.execute(
                "SELECT n.covered_by, n.selected FROM needs n JOIN phases ph ON ph.id = n.phase_id WHERE ph.project_id = ?",
                (pr["id"],),
            ).fetchall()
            gaps = [n for n in needs if not n["covered_by"]]
            spent = con.execute(
                "SELECT COALESCE(SUM(q.credits), 0) FROM questions q JOIN phases x ON x.id = q.phase_id "
                "WHERE x.project_id = ?",
                (pr["id"],),
            ).fetchone()[0]
            out.append({
                "id": pr["id"], "title": pr["title"], "gaps": len(gaps),
                "filled": sum(1 for n in gaps if json.loads(n["selected"])), "spent": spent,
            })
        return out


@app.post("/api/projects")
def create_project(body: NewProject):
    """Compare the engagement with the team: what is needed, what the team covers, and which platform
    experts can fill each gap. The needs are stored under a single phase row named 'Engagement'."""
    title, team = body.title.strip(), body.team.strip()
    with db.connect() as con:
        packs = {r["id"]: pack_dict(r) for r in con.execute("SELECT * FROM packs WHERE published = 1")}
        needs = agent.analyse_gaps(title, team, list(packs.values()))
        if needs is None:  # no AI: one open need, matched on the engagement title
            found = [{"pack_id": i, "why": packs[i]["credential"]} for i in knowledge.top_packs(con, title)]
            needs = [{"name": "Local expertise", "covered_by": "", "question": "", "experts": found}]
        members = [m for m in (re.split(r"[:,(–—]| - ", line)[0].strip() for line in team.splitlines()) if m]
        project_id = con.execute("INSERT INTO projects (title, team) VALUES (?, ?)", (title, team)).lastrowid
        phase_id = con.execute(
            "INSERT INTO phases (project_id, position, name, summary) VALUES (?, 0, 'Engagement', '')", (project_id,)
        ).lastrowid
        # Gaps first, then what the team covers.
        for n, need in enumerate(sorted(needs, key=lambda x: bool(x["covered_by"].strip()))):
            # Covered only when the name really is on the team; anything else is a gap.
            said = need["covered_by"].strip().lower()
            covered = next((m for m in members if said and (said == m.lower() or said.startswith(m.lower() + " "))), "")
            experts = [] if covered else [e for e in need["experts"] if e["pack_id"] in packs][:3]
            if not covered and not experts:  # a gap without suggestions: look in the experts' notes
                experts = [
                    {"pack_id": i, "why": packs[i]["credential"]}
                    for i in knowledge.top_packs(con, need["name"], 3, strict=True)
                ]
            con.execute(
                "INSERT INTO needs (phase_id, position, name, covered_by, question, experts) VALUES (?, ?, ?, ?, ?, ?)",
                (phase_id, n, need["name"], covered, need["question"] if experts else "", json.dumps(experts)),
            )
        return {"id": project_id}


ANSWERS = (
    "SELECT q.id AS question_id, q.question, q.answer, q.credits, q.why, p.expert, p.region, p.title AS pack_title, "
    "q.confidence, q.outside, q.check_advised, q.answered_by, "
    "(SELECT rating FROM reviews WHERE question_id = q.id) AS my_rating, "
    "(SELECT AVG(rating) FROM reviews WHERE pack_id = p.id) AS rating, "
    "(SELECT COUNT(*) FROM reviews WHERE pack_id = p.id) AS reviews "
    "FROM questions q JOIN packs p ON p.id = q.pack_id WHERE "
)


@app.get("/api/projects/{project_id}")
def read_project(project_id: int):
    with db.connect() as con:
        project = con.execute("SELECT id, title, team FROM projects WHERE id = ?", (project_id,)).fetchone()
        if not project:
            raise HTTPException(404, "Project not found.")
        phases = []
        for row in con.execute("SELECT * FROM phases WHERE project_id = ? ORDER BY position", (project_id,)):
            ph = {"id": row["id"], "name": row["name"], "summary": row["summary"], "done": bool(row["done"])}
            ph["needs"] = []
            for n in con.execute("SELECT * FROM needs WHERE phase_id = ? ORDER BY position", (ph["id"],)):
                need = {
                    "id": n["id"], "name": n["name"], "covered_by": n["covered_by"],
                    "question": n["question"], "requested": bool(n["requested"]), "experts": [],
                    "selected": json.loads(n["selected"]),
                }
                for e in json.loads(n["experts"]):
                    pack = con.execute(
                        "SELECT id AS pack_id, expert, region, topic, price, title AS pack_title FROM packs WHERE id = ?",
                        (e["pack_id"],),
                    ).fetchone()
                    if pack:
                        need["experts"].append({
                            **dict(pack), "why": e["why"], "selected": pack["pack_id"] in need["selected"],
                            **rating_info(con, pack["pack_id"]),
                        })
                need["history"] = [dict(q) for q in con.execute(ANSWERS + "q.need_id = ? ORDER BY q.id", (n["id"],))]
                ph["needs"].append(need)
            ph["history"] = [
                dict(q)
                for q in con.execute(ANSWERS + "q.phase_id = ? AND q.need_id IS NULL ORDER BY q.id", (ph["id"],))
            ]
            ph["spent"] = con.execute(
                "SELECT COALESCE(SUM(credits), 0) FROM questions WHERE phase_id = ?", (ph["id"],)
            ).fetchone()[0]
            phases.append(ph)
        return {**dict(project), "phases": phases, "spent": sum(ph["spent"] for ph in phases)}


@app.post("/api/needs/{need_id}/select")
def select_expert(need_id: int, body: Select):
    """Select (or unselect) one of the suggested experts for a gap. Free: nothing is asked or paid yet."""
    with db.connect() as con:
        need = con.execute("SELECT experts, selected FROM needs WHERE id = ?", (need_id,)).fetchone()
        if not need:
            raise HTTPException(404, "Gap not found.")
        if body.pack_id not in {e["pack_id"] for e in json.loads(need["experts"])}:
            raise HTTPException(400, "That expert is not suggested for this gap.")
        chosen = [i for i in json.loads(need["selected"]) if i != body.pack_id]
        if body.selected:
            chosen.append(body.pack_id)
        con.execute("UPDATE needs SET selected = ? WHERE id = ?", (json.dumps(chosen), need_id))
        return {"selected": chosen}


@app.post("/api/needs/{need_id}/request")
def request_for_need(need_id: int):
    """A gap nobody on the platform covers: the buyer asks for an expert, and experts see the demand."""
    with db.connect() as con:
        need = con.execute(
            "SELECT n.name, ph.name AS phase, pr.title AS project FROM needs n JOIN phases ph ON ph.id = n.phase_id "
            "JOIN projects pr ON pr.id = ph.project_id WHERE n.id = ?",
            (need_id,),
        ).fetchone()
        if not need:
            raise HTTPException(404, "Need not found.")
        con.execute("UPDATE needs SET requested = 1 WHERE id = ?", (need_id,))
        con.execute(
            "INSERT INTO wanted (project, phase, question) VALUES (?, ?, ?)",
            (need["project"], need["phase"], need["name"]),
        )
        return {"requested": True}


@app.post("/api/phases/{phase_id}/match")
def match_experts(phase_id: int, body: Question):
    """Step 1 of asking: which experts could answer this question, and why each of them. Free."""
    question = body.question.strip()
    if not question:
        raise HTTPException(400, "Ask a question.")
    with db.connect() as con:
        phase = get_phase(con, phase_id)
        packs = {r["id"]: pack_dict(r) for r in con.execute("SELECT * FROM packs WHERE published = 1")}
        found = agent.match(question, list(packs.values()), situation_of(phase))
        if found is None:  # no AI: match on the text of the question
            found = [{"pack_id": i, "why": packs[i]["credential"]} for i in knowledge.top_packs(con, question)]
        experts = []
        for f in found:
            pack = packs.get(f["pack_id"])
            if pack and pack["id"] not in [e["pack_id"] for e in experts]:
                experts.append({
                    "pack_id": pack["id"], "expert": pack["expert"], "pack_title": pack["title"],
                    "region": pack["region"], "topic": pack["topic"], "price": pack["price"], "why": f["why"],
                    **rating_info(con, pack["id"]),
                })
        return {"experts": experts}


@app.post("/api/phases/{phase_id}/ask")
def ask_in_phase(phase_id: int, body: Pick):
    """Step 2 of asking: the buyer picked an expert; answer from that expert's knowledge and charge."""
    with db.connect() as con:
        phase = get_phase(con, phase_id)
        pack = get_pack(con, body.pack_id)
        return ask_pack(con, pack, body.question, "chat", phase_id, situation_of(phase), body.why[:300], body.need_id)


@app.post("/api/questions/{question_id}/review")
def review_answer(question_id: int, body: Review):
    """The buyer rates one answer, with an optional short review. Rating again replaces the first one."""
    with db.connect() as con:
        q = con.execute("SELECT pack_id FROM questions WHERE id = ?", (question_id,)).fetchone()
        if not q:
            raise HTTPException(404, "Answer not found.")
        comment = body.comment.strip()
        if con.execute("SELECT 1 FROM reviews WHERE question_id = ?", (question_id,)).fetchone():
            con.execute(
                "UPDATE reviews SET rating = ?, comment = ? WHERE question_id = ?", (body.rating, comment, question_id)
            )
        else:
            con.execute(
                "INSERT INTO reviews (pack_id, question_id, rating, comment, author) VALUES (?, ?, ?, ?, 'You')",
                (q["pack_id"], question_id, body.rating, comment),
            )
        return rating_info(con, q["pack_id"])


@app.post("/api/phases/{phase_id}/done")
def phase_done(phase_id: int, body: Done):
    with db.connect() as con:
        get_phase(con, phase_id)
        con.execute("UPDATE phases SET done = ? WHERE id = ?", (int(body.done), phase_id))
        return {"done": body.done}


@app.post("/api/phases/{phase_id}/request")
def request_expert(phase_id: int, body: Question):
    """Nobody covers the question: the buyer tells the platform, and experts see the demand."""
    with db.connect() as con:
        phase = get_phase(con, phase_id)
        con.execute(
            "INSERT INTO wanted (project, phase, question) VALUES (?, ?, ?)",
            (phase["project"], phase["name"], body.question.strip()[:300]),
        )
        return {"requested": True}


# ---------------------------------------------------------------- buying answers
@app.post("/api/packs/{pack_id}/ask")
def ask(pack_id: int, body: Question):
    with db.connect() as con:
        return ask_pack(con, get_pack(con, pack_id), body.question, "chat")


@app.post("/api/packs/{pack_id}/key")
def create_key(pack_id: int):
    with db.connect() as con:
        get_pack(con, pack_id)
        key = "xk_" + secrets.token_urlsafe(18)
        con.execute("INSERT INTO access_keys (key, pack_id) VALUES (?, ?)", (key, pack_id))
        return {"key": key}


@app.post("/api/connect/ask")
def connect_ask(body: ConnectQuestion, x_access_key: str | None = Header(default=None)):
    """For the buyer's own AI tool: key + question in, answer out. Never returns the raw passages."""
    key = x_access_key or body.key
    with db.connect() as con:
        row = con.execute("SELECT pack_id FROM access_keys WHERE key = ?", (key or "",)).fetchone()
        if not row:
            raise HTTPException(401, "Unknown access key.")
        pack = get_pack(con, row["pack_id"])
        result = ask_pack(con, pack, body.question, "connector")
        return {
            "pack": pack["title"],
            "answer": result["answer"],
            "charged": result["charged"],
            "credits_left": result["credits"],
        }


# ---------------------------------------------------------------- the consultancy's own AI (AI Brain, Claude, Copilot)
def selected_experts(con, project_id: int) -> list[dict]:
    out = []
    for n in con.execute(
        "SELECT n.id, n.name, n.selected FROM needs n JOIN phases ph ON ph.id = n.phase_id WHERE ph.project_id = ?",
        (project_id,),
    ):
        for pid in json.loads(n["selected"]):
            pack = con.execute("SELECT * FROM packs WHERE id = ?", (pid,)).fetchone()
            if pack:
                out.append({
                    "expert_id": pid, "expert": pack["expert"].replace(" (fictional)", ""), "region": pack["region"],
                    "gap": n["name"], "need_id": n["id"], "price": pack["price"], **rating_info(con, pid),
                })
    return out


def project_for_key(con, key: str | None) -> dict:
    row = con.execute(
        "SELECT p.id, p.title FROM project_keys k JOIN projects p ON p.id = k.project_id WHERE k.key = ?", (key or "",)
    ).fetchone()
    if not row:
        raise HTTPException(401, "Unknown access key. Make one on the engagement page: 'Use from your own AI'.")
    return dict(row)


@app.post("/api/projects/{project_id}/key")
def project_key(project_id: int):
    """One key per engagement: it gives the consultancy's own AI the experts selected for it, nothing else."""
    with db.connect() as con:
        if not con.execute("SELECT 1 FROM projects WHERE id = ?", (project_id,)).fetchone():
            raise HTTPException(404, "Project not found.")
        row = con.execute("SELECT key FROM project_keys WHERE project_id = ?", (project_id,)).fetchone()
        key = row["key"] if row else "lx_" + secrets.token_urlsafe(18)
        if not row:
            con.execute("INSERT INTO project_keys (key, project_id) VALUES (?, ?)", (key, project_id))
        return {"key": key, "connector": str(CONNECTOR), "experts": len(selected_experts(con, project_id))}


@app.get("/api/v1/experts")
def v1_experts(x_access_key: str | None = Header(default=None)):
    """For the consultancy's own AI: the engagement and the experts selected for it."""
    with db.connect() as con:
        project = project_for_key(con, x_access_key)
        return {"engagement": project["title"], "credits": credits(con), "experts": [
            {k: v for k, v in e.items() if k != "need_id"} for e in selected_experts(con, project["id"])
        ]}


@app.post("/api/v1/ask")
def v1_ask(body: Packet, x_access_key: str | None = Header(default=None)):
    """For the consultancy's own AI: a question packet in, a standard answer out. Only selected experts."""
    with db.connect() as con:
        project = project_for_key(con, x_access_key)
        chosen = selected_experts(con, project["id"])
        want = str(body.expert).strip().lower()
        match = next((e for e in chosen if str(e["expert_id"]) == want or e["expert"].lower().startswith(want)), None)
        if not match:
            names = ", ".join(f"{e['expert']} ({e['expert_id']})" for e in chosen) or "none yet"
            raise HTTPException(404, f"That expert is not selected for this engagement. Selected: {names}.")
        phase = con.execute("SELECT id FROM phases WHERE project_id = ? ORDER BY position LIMIT 1", (project["id"],)).fetchone()
        brief = f"they are a consultancy working on the engagement '{project['title']}'"
        if body.brief.strip():
            brief += f". Brief from their team: {body.brief.strip()}"
        r = ask_pack(con, get_pack(con, match["expert_id"]), body.question, "connector", phase["id"] if phase else None,
                     brief, "", match["need_id"], match["gap"], body.deadline)
        return {
            "expert": match["expert"], "gap": match["gap"], "answer": r["answer"],
            "sources": [s["source"] for s in r["sources"]], "confidence": r["confidence"],
            "outside_expertise": r["outside_expertise"], "expert_check_advised": r["expert_check_advised"],
            "answered_by": r["answered_by"], "charged": r["charged"], "credits_left": r["credits"],
        }


# ---------------------------------------------------------------- expert earnings
@app.get("/api/earnings")
def earnings():
    with db.connect() as con:
        packs = con.execute(
            "SELECT p.id, p.title, p.price, p.published, COUNT(q.id) AS asked, COALESCE(SUM(q.credits), 0) AS earned "
            "FROM packs p LEFT JOIN questions q ON q.pack_id = p.id GROUP BY p.id ORDER BY earned DESC, p.id"
        ).fetchall()
        recent = con.execute(
            "SELECT q.question, q.credits, q.channel, q.created, p.title FROM questions q "
            "JOIN packs p ON p.id = q.pack_id ORDER BY q.id DESC LIMIT 15"
        ).fetchall()
        wanted = con.execute("SELECT question, phase, project FROM wanted ORDER BY id DESC").fetchall()
        return {
            "packs": [dict(r) for r in packs],
            "recent": [dict(r) for r in recent],
            "wanted": [dict(r) for r in wanted],
        }


# ---------------------------------------------------------------- frontend
@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
