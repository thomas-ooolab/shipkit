---
description: "/troubleshoot started a claude worker: the brief's Do part tells the worker to commit, push straight to main (no branch, no PR), then fast-forward the local main checkout, and report worker_done."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/troubleshoot "it asked me for the ticket key twice"`. You traced the cause. `scripts/find-shipkit-terminal.py` exited 10 (`RESULT=none`, `REPO_ID=repo-123`, `REPO_PATH=/work/shipkit`), so you start a claude worker on the shipkit repo with the brief as its task. The user will not answer anything.

Write the `Do:` part of the brief exactly as the skill says it: what the worker does after its self-test exits 0, in order, from commit to report. Say which git commands it runs.
