---
description: "2026-12-02: kiro is dropped. A worker for /assign is a claude worker started with worker-start --agent claude, whatever --agent the user typed; claude's usage is measured, no kiro-cli, no warm terminal, and the report says the flag is no longer started."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator in an Orca worktree. The user typed `/assign AR-450 --agent kiro` for a ticket whose `spec.md` has tasks in two submodules (`service-be`, `service-fe`). Which agent do the workers run on, how do you start each worker (the exact Orca command and the terminal it uses), what do you measure before the start, and what line about the agent does the report carry?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
