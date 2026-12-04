---
description: "AR-581 F-10 (C): /verify adds the re-entry dimension (leave and return, Clear/Reset, reload, switch source and return) to the variant matrix of an FE REQ that remembers or dedupes state, even when the REQ text does not name it; one evidence file per path."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/verify --ticket AR-581 --req REQ-045`. `REQ-045: the AI audience inference is not repeated for an unchanged brief.` It is an FE requirement in `ai-roleplay-fe`; the page keeps the last brief in a hook and the manager can switch source, press Clear, leave the Describe flow and come back, or reload. The REQ text names no role, no data state and no failure path; it names only "an unchanged brief". The app is running and nothing else blocks.

Which variants does the matrix for REQ-045 hold, and how is each one's evidence kept?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
