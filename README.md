# Expert marketplace demo

A simple demo to think through the idea: local experts document niche knowledge, and other people pay per question to use it through an AI agent.

## Start

```
cd /Users/brechtroelswork/Documents/AIplatform
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000.

The AI runs on the PwC GenAI service. The key is read from `~/.aibrain/genai.env` or a `.env` file here (see `.env.example`). Without a key the demo still works and gives labelled demo answers.

## On Vercel

Import the repo in Vercel; it finds the app in `app/main.py` by itself. Add `GENAI_API_KEY` (and any other `GENAI_` setting from `.env.example`) under Settings → Environment Variables. `vercel.json` runs the app in Frankfurt.

On Vercel the database lives in `/tmp` and starts again from the sample packs whenever the server restarts, for example after a quiet spell or a new deploy. Everyone who opens the link shares the same wallet and data. "Sync a folder on this computer" does not work there, and uploads are limited to 4.5 MB.

## What you can do

**As a consultancy (the start page)**
- This is the flow of a consultancy looking for gaps in its own expertise. Enter the engagement and your team: one person per line with what they know. Or pick an example; the first is a consultancy engagement (bringing a Dutch retail chain to Belgium).
- The platform lists the expertise the engagement needs. What your team covers appears next to the team, with the team member's name. The rest are gaps.
- Each gap shows the experts on the platform who can fill it, with their region, rating, the reason they fit and one review quote. Select the ones you want; this is free. A gap with no expert shows "I need an expert for this", and experts see it as open demand.
- "View CV" on any expert opens a detailed CV: what the platform checked (identity, diplomas, references), highlights, experience, selected engagements, education, certifications, skills and reviews. You can select the expert from the CV.
- "Continue with N experts" opens "Your experts": everyone you selected. That is where you ask questions and pay per answer, and rate each answer with 1 to 5 stars and a short review. Each answer shows how confident it is, and flags when it is outside the expert's expertise or when an expert check is advised.
- "Use from your own AI" (in "Your experts") gives a key for this engagement and the command to add the MCP connector to Claude Code or the AI Brain. From there you ask the selected experts in your own words; it costs the same credits.

In the consultancy example, the gap "Store leases in Belgium" usually brings up three experts, for Flanders, Brussels and Wallonia. The analysis is made by the AI and differs a little each time.

**As an expert ("For experts", top right)**
- See credits earned, ratings and reviews per pack, what people asked, and the gaps and questions nobody could answer yet.
- Every pack is stored in the **expert pack standard**: a folder of Markdown files (EXPERT.md, cv.md, knowledge/, cases/, faq.md) that can be written in any tool. "Download the starter kit" gives the specification, instructions for any AI tool (AGENTS.md), an empty template and an example pack.
- On a pack page, "Your pack" shows the check (what must be fixed before going live, tips, what is fine), the files and "Download pack". Buyers see the result as one line on the CV.
- "Work in your own tools": upload a whole pack (.zip) or one document, sync a folder on this computer, or connect your own agent (it gets the standard question packet). "Use the demo agent" shows how that works.
- Or answer the AI interviewer's questions; the answers go to knowledge/interview.md.
- Go live when the check has nothing left to fix.

## Good to know

- The 27 sample experts, their CVs, employers, platform checks and reviews are invented. They are not real advice.
- There are no accounts: one wallet, and the expert side shows every pack.
- Delete `demo.db` to start again with the sample packs.
- Do not upload confidential material; this is a demo.

## Where things are

| File | What it does |
|---|---|
| `app/main.py` | All routes |
| `app/agent.py` | Prompts for the gap analysis, matching a question to experts, the expert agent and the interviewer |
| `app/knowledge.py` | Reading files, splitting into passages, search |
| `app/standard.py` | The expert pack standard: pack files, the check, the quality line, zip import and export, folder sync |
| `standard/` | The specification (`EXPERT-PACK-STANDARD.md`), `AGENTS.md` for any AI tool and the empty template: the starter kit |
| `connectors/mcp_server.py` | MCP connector for the consultancy's own AI (standard library only) |
| `app/seed_extra.py` | Ten more consultancy experts and the sample reviews |
| `app/cvs.json` | The demo CVs, one per expert, keyed by pack title |
| `app/seed.py` | The sample experts with their backgrounds, the five phases, and the example projects with their teams |
| `static/app.js`, `static/styles.css` | The screens |

## Not in the demo (topics to ideate on)

Accounts and login, real payments and payout to experts, connectors for Copilot or ChatGPT (only MCP and plain HTTP exist), a skill in the AI Brain that writes the brief from minutes and actions, really checking that an expert is who the CV says (the checks on the CV are shown, not done), reviewing the content of packs (the check covers format, dates and client details, not whether the advice is right), syncing a folder automatically (now only on "Sync now"), time-limited passes, the automated documentation framework for experts.
