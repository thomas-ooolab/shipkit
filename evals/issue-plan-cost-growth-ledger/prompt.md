---
description: "AR-581 input rules (4): the plan carries a cost and growth ledger: one line per AI call and per new table or job, and the total bound is re-derived when rows move out of an existing cap."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/plan-deep AR-581`. The plan adds one AI call (proposal: the brief, up to 8000 characters, plus extracted text of attached files), one audience-suggestion AI call on every pause in typing, and moves uploaded files out of the 5-uploads-per-manager cap into a new table `course_builder_files`.

What must the plan hold about cost and growth, and what does the self-review do when it is missing?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
