"""The two AI jobs of the demo: answer a buyer's question from a pack, and interview an expert.

Both use the PwC GenAI service. Without an API key, or when the call fails, they fall back to a
labelled demo answer so the demo can always be shown.
"""
from __future__ import annotations

from . import genai_client

FALLBACK_INTERVIEW = [
    "Who typically needs this knowledge, and in what situation do they come to you?",
    "What are the first three steps you advise someone to take?",
    "Which mistakes do you see most often, and what do they cost?",
    "Which deadlines, amounts or thresholds does someone need to know?",
    "Which local offices, people or websites are the right place to go?",
    "What has changed recently, or is about to change?",
    "What do official sources not tell you, that you only learn from experience?",
]


def ai_live() -> bool:
    return bool(genai_client.API_KEY)


def _ask_llm(instructions: str, prompt: str, max_output_tokens: int) -> str:
    data = genai_client.respond_sync(
        prompt, instructions=instructions, max_output_tokens=max_output_tokens, store=False
    )
    return genai_client.output_text(data).strip()


ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "confidence": {"type": "string", "enum": ["high", "medium", "low"]},
        "outside_expertise": {"type": "boolean"},
        "expert_check_advised": {"type": "boolean"},
    },
    "required": ["answer", "confidence", "outside_expertise", "expert_check_advised"],
    "additionalProperties": False,
}


def answer(pack: dict, question: str, passages: list[dict], situation: str = "") -> dict:
    """Answer from the pack's passages only, in the standard answer format:
    {'answer', 'sources', 'mode', 'confidence', 'outside_expertise', 'expert_check_advised'}."""
    import json

    sources = [{"n": i + 1, "source": p["source"], "text": p["text"]} for i, p in enumerate(passages)]
    if not passages:
        return {"answer": "This pack has no knowledge yet.", "sources": [], "mode": "empty",
                "confidence": "low", "outside_expertise": True, "expert_check_advised": False}

    if ai_live():
        instructions = (
            f"You are the expert agent for the knowledge pack '{pack['title']}' "
            f"(region: {pack['region']}, topic: {pack['topic']}), written by {pack['expert']}. "
            "Answer the buyer's question using only the numbered passages. "
            "Be practical and concise. Put the passage number in square brackets after each point you take "
            "from it, like [2]. If the passages do not cover the question, say so plainly and say what the "
            "pack does cover. Do not reproduce passages in full. Answer in the language of the question.\n"
            "confidence: high when the passages answer the question directly, medium when they answer it in "
            "part or you had to combine them, low when they hardly cover it. outside_expertise: true when "
            "the question is outside this pack's subject or region. expert_check_advised: true when the "
            "answer leads to a decision with real money, legal or safety risk, or depends on facts of the "
            "buyer's case that the passages cannot know."
        )
        context = "\n\n".join(f"[{s['n']}] ({s['source']}) {s['text']}" for s in sources)
        try:
            about = f"The buyer's situation: {situation}\n\n" if situation else ""
            data = genai_client.respond_sync(
                f"Passages:\n{context}\n\n{about}Question: {question}",
                instructions=instructions, schema=ANSWER_SCHEMA, max_output_tokens=2000, store=False,
            )
            out = json.loads(genai_client.output_text(data))
            if out.get("answer"):
                return {**out, "sources": sources, "mode": "ai"}
        except Exception as exc:  # the demo keeps working when the service is unreachable
            print(f"GenAI call failed, using the demo answer: {exc}")

    top = sources[:2]
    text = "Demo answer (no AI connected). The best-matching knowledge in this pack:\n\n" + "\n\n".join(
        f"[{s['n']}] {s['text']}" for s in top
    )
    return {"answer": text, "sources": top, "mode": "demo",
            "confidence": "low", "outside_expertise": False, "expert_check_advised": True}


def next_interview_question(pack: dict, history: list[dict]) -> str:
    """Next question for the expert, given the questions and answers so far."""
    if ai_live():
        instructions = (
            "You interview a subject-matter expert to capture their knowledge for other people to use. "
            f"The pack is '{pack['title']}' (region: {pack['region']}, topic: {pack['topic']}). "
            f"Description: {pack['description']}. "
            "Ask one short, concrete question at a time. Go after practical knowledge: steps, deadlines, "
            "amounts, local contacts, common mistakes, exceptions, recent changes. Build on earlier answers "
            "and do not repeat a question. Reply with the question only."
        )
        transcript = "\n".join(f"Q: {h['question']}\nA: {h['answer']}" for h in history) or "(nothing yet)"
        try:
            text = _ask_llm(instructions, f"Interview so far:\n{transcript}\n\nNext question:", 400)
            if text:
                return text
        except Exception as exc:
            print(f"GenAI call failed, using a standard interview question: {exc}")
    return FALLBACK_INTERVIEW[len(history) % len(FALLBACK_INTERVIEW)]


MATCH_SCHEMA = {
    "type": "object",
    "properties": {
        "experts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"pack_id": {"type": "integer"}, "why": {"type": "string"}},
                "required": ["pack_id", "why"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["experts"],
    "additionalProperties": False,
}


def match(question: str, packs: list[dict], situation: str = "") -> list[dict] | None:
    """The experts who could answer one question, best first, each with a reason.
    Returns [{'pack_id', 'why'}] (empty = nobody fits), or None when no AI is available,
    so the caller can fall back to text matching."""
    if not ai_live():
        return None
    instructions = (
        "You match a question to the experts whose knowledge covers it. Return up to 3 experts, best "
        "first. Include an expert only when their subject really covers the question; experts who cover "
        "the same subject for different regions all count. If nobody covers it, return an empty list. "
        "For each expert write 'why': one sentence of at most 22 words that starts with the expert's first "
        "name and tells the asker why this person is worth asking this particular question. Name the "
        "concrete experience from their background that fits: the years, the region, the kind of work or "
        "clients. Use only what the background says; invent nothing. Write it in the same language as the "
        "question, which is English unless the question itself is clearly in another language."
    )
    catalogue = "\n".join(
        f"pack_id {p['id']}: {p['expert']} | {p['title']} | {p['topic']} | {p['region']} | "
        f"background: {p['credential'] or p['description']}"
        for p in packs
    )
    about = f"The asker's situation: {situation}\n\n" if situation else ""
    try:
        data = genai_client.respond_sync(
            f"Experts:\n{catalogue}\n\n{about}Question: {question}",
            instructions=instructions, schema=MATCH_SCHEMA, max_output_tokens=900, store=False,
        )
        import json

        return json.loads(genai_client.output_text(data))["experts"][:3]
    except Exception as exc:
        print(f"GenAI call failed, matching experts by text: {exc}")
        return None


NEEDS_SCHEMA = {
    "type": "object",
    "properties": {
        "needs": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"name": {"type": "string"}, "covered_by": {"type": "string"}},
                "required": ["name", "covered_by"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["needs"],
    "additionalProperties": False,
}

GAPS_SCHEMA = {
    "type": "object",
    "properties": {
        "gaps": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "number": {"type": "integer"},
                    "question": {"type": "string"},
                    "experts": MATCH_SCHEMA["properties"]["experts"],
                },
                "required": ["number", "question", "experts"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["gaps"],
    "additionalProperties": False,
}


def analyse_gaps(title: str, team: str, packs: list[dict]) -> list[dict] | None:
    """What expertise the engagement needs, what the team covers, and who on the platform can fill each
    gap. Returns [{'name', 'covered_by', 'question', 'experts'}], or None when no AI is available.

    Two calls on purpose: the needs are listed without seeing the platform's experts, so the list
    follows the project and not whatever happens to be on offer."""
    if not ai_live():
        return None
    import json

    needs_instructions = (
        "You compare an engagement with the team that will do it.\n"
        "List the 10 kinds of expertise this particular engagement needs most. About four are general "
        "skills any such engagement needs (for example project management, business case, market research, "
        "data analysis) and about six are specialist or local knowledge it depends on: one concrete subject "
        "each, such as property and leases, building permits, hiring and employment, company setup and tax, "
        "logistics, payments, marketing, data privacy, packaging and waste, language or trading rules, "
        "closing a business, or local market practice. Name each need in 2 to 5 plain words. Name the "
        "single subject, never an umbrella term: 'Store leases in Belgium' or 'Hiring staff in Belgium', "
        "not 'Legal' or 'Belgian regulations'. Name it for the whole area the engagement covers, such as "
        "the country, not one region or city. Every need is different.\n"
        "covered_by: the first name of the team member whose stated expertise clearly covers the need, as "
        "written in the team list; otherwise an empty string. Be strict and fair: a stated skill covers "
        "the matching need, but experience in one country or sector does not cover the local rules, market "
        "or practice of another. Never invent team members or expertise they did not state.\n"
        "Write in the language of the engagement title."
    )
    try:
        data = genai_client.respond_sync(
            f"Engagement: {title}\n\nTeam:\n{team or '(no team given)'}",
            instructions=needs_instructions, schema=NEEDS_SCHEMA, max_output_tokens=2000, store=False,
        )
        result = [
            {**n, "question": "", "experts": []}
            for n in json.loads(genai_client.output_text(data))["needs"][:10]
        ]
    except Exception as exc:
        print(f"GenAI call failed, using a simple gap list: {exc}")
        return None

    gaps = [n for n in result if not n["covered_by"].strip()]
    if not gaps:
        return result
    gaps_instructions = (
        "A project team lacks certain expertise. For each numbered gap, find the platform experts who can "
        "fill it: up to 3 experts whose subject really covers the gap, best first. When several experts "
        "cover the same subject in different regions, list each of them. Leave the list empty when nobody "
        "covers it; do not stretch an expert to a subject they do not cover. For each expert write 'why': "
        "one sentence of at most 22 words that starts with the expert's first name and names the concrete "
        "experience from their background that fills this gap: the years, the region, the kind of work. "
        "Use only what the background says. question: the first practical question about the subject "
        "itself that the team would put to those experts, at most 8 words (for example 'How long is a "
        "store lease?'); never a question about who the expert is; empty when no expert fits.\n"
        "Write in the language of the project title."
    )
    catalogue = "\n".join(
        f"pack_id {p['id']}: {p['expert']} | {p['title']} | {p['topic']} | {p['region']} | "
        f"background: {p['credential'] or p['description']}"
        for p in packs
    )
    numbered = "\n".join(f"{i + 1}. {g['name']}" for i, g in enumerate(gaps))
    try:
        data = genai_client.respond_sync(
            f"Platform experts:\n{catalogue}\n\nProject: {title}\n\nGaps:\n{numbered}",
            instructions=gaps_instructions, schema=GAPS_SCHEMA, max_output_tokens=4000, store=False,
        )
        for found in json.loads(genai_client.output_text(data))["gaps"]:
            if 1 <= found["number"] <= len(gaps):
                gaps[found["number"] - 1].update(question=found["question"], experts=found["experts"][:3])
    except Exception as exc:  # the gaps still show; the caller looks for experts in the notes
        print(f"GenAI call failed, gaps shown without suggested experts: {exc}")
    return result
