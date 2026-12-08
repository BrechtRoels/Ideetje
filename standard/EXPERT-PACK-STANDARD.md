# The expert pack standard (version 1, demo)

Experts and consultancies work in their own tools. The platform asks for one thing only: that knowledge is stored, and questions are exchanged, in the format below. Then the platform's agents work the same way for everyone, whether the pack was written in Word, Notion, Obsidian, Google Drive, Claude, Copilot or ChatGPT.

The standard has three parts:

1. **The pack**: how an expert's knowledge is stored.
2. **The question and the answer**: how a question reaches an expert, and how the answer comes back.
3. **The check**: what the platform checks on every update.

## 1. The pack

A pack is a folder of plain Markdown files:

```
my-pack/
  EXPERT.md        who I am, region, languages, what I do NOT answer
  cv.md            the CV the platform shows to buyers
  knowledge/       one file per subject
  cases/           anonymised past cases
  faq.md           questions I get often, with my answer (optional)
```

Every file can start with a short header between two `---` lines: one `key: value` per line, lists as `[a, b]`.

### EXPERT.md

```
---
name: Sophie Dumont
region: Brussels, Belgium
subject: Commercial leases
languages: [French, Dutch, English]
price_per_question: 5
---

# Sophie Dumont

## What I know
## Who it is for
## What I do not answer
```

"What I do not answer" matters: it tells the agent when to say no, instead of stretching an answer.

### knowledge/<subject>.md

One subject per file, written as you would explain it to a client.

```
---
subject: Store leases in Brussels
region: Brussels, Belgium
sources: [14 years of own practice, municipal tax regulations 2026]
valid_until: 2027-06-30
---

Your text. Short paragraphs. Concrete steps, amounts, deadlines, local contacts, common mistakes.
```

- **region**: where the advice applies. Buyers filter on it and the agent says when a question falls outside it.
- **sources**: where the knowledge comes from (own practice, a regulation, a guide). It makes answers checkable.
- **valid_until**: the date by which you review the file. After it, the platform marks the file out of date.

### cases/<case>.md

```
---
region: Brussels, Belgium
year: 2024
---

# Lease for a first store on the Rue Neuve

## Situation
## What I advised
## Result
```

Never name the client. Describe them ("a Dutch fashion chain with 15 stores").

## 2. The question and the answer

Every question reaches an expert as the same packet, whoever sends it (the platform, a consultancy's own AI) and whoever answers it (the platform's agent, the expert's own agent, the expert in person).

**Question packet**

```json
{
  "standard": "expert-pack/1",
  "expert": "Store leases in Brussels",
  "question": "Is a tenant break after 3 years realistic?",
  "gap": "Store leases in Belgium",
  "region": "Brussels, Belgium",
  "brief": "Short brief of the engagement: only what the expert needs for this question",
  "reuse_allowed": false,
  "deadline": "2026-12-10"
}
```

- **brief**: a filtered summary from the consultancy's side, never raw transcripts or documents.
- **reuse_allowed**: false means the expert may not add this case to their pack.

**Answer**

```json
{
  "answer": "Text of the answer, with [1] references to the sources used",
  "confidence": "high | medium | low",
  "outside_expertise": false,
  "expert_check_advised": true
}
```

- **outside_expertise**: true when the question falls outside the expert's subject or region.
- **expert_check_advised**: true when the answer leads to a decision with real money, legal or safety risk, or depends on facts the agent cannot know. The consultancy can then ask the expert in person.

### Bring your own agent

An expert who runs their own agent gives the platform one web address. The platform sends the question packet to it with an HTTP POST and expects the answer as JSON. The "Test" button on the pack page shows whether it works.

### Use experts from your own AI

A consultancy can use the experts it selected from its own AI (the AI Brain, Claude, Copilot) with a key per engagement:

- `GET /api/v1/experts`: the engagement and its selected experts.
- `POST /api/v1/ask`: `{"expert": 12 or "Sophie", "question": "...", "brief": "...", "deadline": ""}`, returns the answer above plus the cost.

Send the key in the `X-Access-Key` header. The MCP connector in `connectors/mcp_server.py` wraps both for Claude Code and other MCP clients.

## 3. The check

On every upload or sync, the platform checks the pack and shows the result to the expert:

| Level | Meaning | Examples |
|---|---|---|
| Fix | Must be fixed before the pack goes live | No EXPERT.md, no knowledge file, a file past its valid-until date, an e-mail address, phone number or "confidential" marking in the knowledge |
| Tip | The agent works better with it | Missing region, sources or valid-until date; no "What I do not answer"; no cv.md; no cases |
| OK | In order | Files with region, sources and a valid date; anonymised cases |

Buyers see the result as one line on the expert's CV: when the knowledge was last updated, how many notes have sources, and how many cases there are.
