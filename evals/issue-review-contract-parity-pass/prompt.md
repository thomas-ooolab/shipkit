---
description: "AR-581 input rules (6): /review-changes has a contract-parity pass for FE+BE tickets, backed by a deterministic script; a one-sided constraint is a finding, blocking when the schema or endpoint is new in the diff, and all instances are listed."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/review-changes --ticket AR-581` on a diff that touches `ai-roleplay-fe` and `service-be`. The FE has `const CHIPS = ['1 week','2 weeks','30 days','60 days']` and a gate `brief.trim().length < 40`. The new endpoint in the diff has `time: {type: string, maxLength: 20}` and no minLength on `brief`; the handler refuses only an empty brief. The FE has MAX_BRIEF = 8000, the audience route has MAX_BRIEF = 4000.

What does the review check beyond reading each submodule's diff on its own, and how are the findings rated?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
