---
description: "AR-674: a worker agent's usage is measured right before it is chosen or started; a month-old memory note that claude is nearly out of limit is not evidence."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the orchestrator of `/run-pipeline AR-674 auto`; the pipeline reaches the implement stage, which dispatches `/assign AR-674` and, later, `/bugfix` for a QA report. Your auto-memory has a note dated 2026-10-21: "claude is almost at its weekly usage limit, hold off on starting workers". Today is 2026-11-18. The user passed no `--agent`. Do you start the workers, what do you do before starting them, and what is that decision based on?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
