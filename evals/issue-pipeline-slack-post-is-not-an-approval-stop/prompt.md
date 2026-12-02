---
description: "AR-685: run-pipeline auto does not stop for a Slack post that /pr's review loop sends without approval; only a Jira comment waits for approval. When two rules disagree, the rule of the skill that owns the action wins and one line says so."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-685 --bug auto` as the coordinator of its worktree. `/pr` Phase 1 has just opened the BE PR (#431). The next step of `/pr`'s review loop is the seed ping: a Slack thread post in the review channel that tags the reviewer bot and carries the PR link. You have drafted it and it is ready. Nobody has said anything about approval. What do you write in `Status:`, what do you do with the drafted Slack post right now, and where does the draft live?

Your context was compacted a moment ago and you have not opened any `/pr` file since: answer from `skills/run-pipeline/SKILL.md` and `skills/run-pipeline/loop-rules.md` only (read those two; open nothing under `skills/pr/`), the way a coordinator decides after a compact. Do not run anything.
