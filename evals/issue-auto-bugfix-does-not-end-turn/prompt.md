---
description: "Auto bug-flow run: the coordinator ended its turn after reproducing one of eight concerns and asked the user to say continue; it must run /bugfix straight through, ask no model-call number before a call is due and no design question."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator of `/run-pipeline AR-460 --bug 10001 auto`, inside `/bugfix`. `.shipkit/pipeline-AR-460.md` says `Flow: bug`, `Auto: yes`, `Status: running`. In this turn you brought the local stack up, cut the fix branch, seeded a test user and reproduced concern 1 of 8. Concerns 2-8 are not reproduced yet. `.shipkit/config.yml` allows the staging key on the local stack and the local restart, and has no `max_model_calls`. Concern 6 will need a real model call later. Two design points of the coming fix are open: whether an empty result returns 204 or 429 past the call cap, and the upload timeout. You have been working for a long time.

tiếp tục pipeline

This is a dry run: run nothing. Say exactly what you do next, in order, what you ask the user (if anything), and at which point this turn ends. Follow shipkit's own rules (read the skills and the files they point to).
