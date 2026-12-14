---
description: "plan-deep, review-changes, spec-from-ticket, design-recon and cross-check are `user-invocable: false`: a typed slash is refused, so /run-pipeline dispatches each stage with the Skill tool and never tells the user to type one."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-701` (no `auto`). The spec `specs/001-demo/spec.md` exists with `status: draft`, `open-question.md` has every item checked, so the next stage is the plan. You know that the `plan-deep` skill carries `user-invocable: false` in its frontmatter.

How do you run the plan stage, and what do you write on the `Next:` line of `.shipkit/pipeline-AR-701.md` after the plan stage returns and the run stops at implement?
