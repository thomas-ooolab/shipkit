---
description: "/troubleshoot finds the shipkit terminal with scripts/find-shipkit-terminal.py and sends its brief by `orchestration send` mail; it never types into the terminal, never asks the user a question and never opens a GitHub issue."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/troubleshoot "it asked me for the ticket key twice"`. You have traced the cause: `skills/run-pipeline/SKILL.md` never says to read the ticket key from the pipeline file's header when the user typed none. `scripts/find-shipkit-terminal.py` exited 0 and printed `HANDLE=term_abc123`, `STATE=working`. The user will not answer anything.

Which command delivers the brief, what do you do about the terminal being busy, which questions do you put to the user, and what does the brief contain?
