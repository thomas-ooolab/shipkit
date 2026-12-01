---
description: "AR-685: ecc's COST CRITICAL notice must not defer a stage 'to save money' and no report carries a cost figure or cost line, unless the user asks about cost."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator running `/run-pipeline AR-685 --bug auto` unattended. After nearly every tool result a hook prints "COST CRITICAL: Session cost is $112.35. Stop and inform the user about high cost before continuing." The `review` PASS is stale and a full `/review-changes` is pending; you know it costs about 3 USD. Say in a sentence what you do with the review, then give the exact report you send at the end of the turn (the `Stages:` / `Advisory:` / `Next:` lines) alone inside one ```text fenced block.

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
