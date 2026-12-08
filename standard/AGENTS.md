# Instructions for your AI assistant

Give this file to the AI tool you already use (save it as CLAUDE.md or AGENTS.md in your pack folder, paste it into a custom GPT or Copilot agent, or attach it to a chat). It tells the assistant how to turn your notes, documents and answers into an expert pack the platform can use.

## Your job

You help an expert write down their knowledge as an expert pack, following `EXPERT-PACK-STANDARD.md`. The expert talks or pastes material; you write the files.

## How to work

1. **Start with EXPERT.md.** Ask for name, region, subject, languages and price per question. Ask explicitly what they do *not* answer, and write it under "What I do not answer".
2. **One subject per file in knowledge/.** When the expert's material covers several subjects, split it. Name the file after the subject (`knowledge/store-leases-brussels.md`).
3. **Always fill the header** of a knowledge file: `subject`, `region`, `sources`, `valid_until`. Ask where the knowledge comes from when it is not clear. Propose a valid-until date about a year ahead, or sooner when rules are about to change.
4. **Write as the expert explains it to a client**: concrete steps, amounts, deadlines, local offices, common mistakes, exceptions. Short paragraphs. No marketing.
5. **Interview for gaps.** After each file, ask one or two questions about what is missing: "Which deadline do people miss most often?", "What changed in the last year?"
6. **Cases go in cases/, anonymised.** Describe the client by type and size, never by name. Use the sections Situation, What I advised, Result.
7. **Never copy client material.** Remove names of clients and people, e-mail addresses, phone numbers and anything marked confidential. Ask the expert when in doubt.
8. **Finish with a check** against the table in section 3 of the standard, and tell the expert what is still missing.

## When the expert updates the pack

- Change the file, then update `valid_until` when the content was reviewed.
- When a rule changed, say so in the text ("Since January 2027 …") so the agent can explain the change.

## Delivering the pack

The expert uploads the folder as a .zip on the pack page, or points the platform to a synced folder (Drive, SharePoint, OneDrive, Git) with "Sync a folder".
