---
description: "AR-581 input rules (5): the /assign brief is generated from the input-rules table: an api.yml enum per enum row, boundary tests per min/max row plus an API-only test, and validation before a model call proven by a test."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/assign AR-581` and writing the brief for the backend submodule. The task is T020 [REQ-020] (service-be) propose handler. Its input-rules table rows: brief: min 40 and max 8000 characters, flows into a model call; answers.time: enum [1 week, 2 weeks, 30 days, 60 days].

Which tests and contract changes does the brief require beyond the REQ wording?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
