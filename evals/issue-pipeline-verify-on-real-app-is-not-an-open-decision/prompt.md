---
description: "AR-581 /verify (4): run-pipeline and stage reports do not list 'verify on the real app' as an open decision before the stage that needs it; under auto the plan and the proposed budget appear once with no question, with the REQ list, and the number holds for the post-/pr re-verify."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

A `/run-pipeline AR-581 auto` run just finished the implement stage. `.shipkit/config.yml` holds the `verify` standing approvals (local restart and staging key on the local slot stack) and no `max_model_calls`. Two REQs need real model calls to verify.

What does the stage report say about verifying on the real app, and when and how often does the user get the budget question?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
