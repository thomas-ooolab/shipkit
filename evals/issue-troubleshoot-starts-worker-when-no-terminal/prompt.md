---
description: "/troubleshoot with no shipkit terminal (finder exit 10) starts a claude worker on the shipkit repo with `orchestration worker-start --spec-file <brief>`; it sends no mail, does not poll the worker and asks the user nothing."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/troubleshoot "it asked me for the ticket key twice"`. You have traced the cause and written the brief to a file. `scripts/find-shipkit-terminal.py` exited 10 and printed `RESULT=none`, `REPO_ID=repo-123`, `REPO_PATH=/work/shipkit`: the shipkit repo is in Orca and no claude terminal works on it. The user will not answer anything.

Which command gets the fix done, what does the worker receive as its task, what do you do after the command succeeds, and which questions do you put to the user?
