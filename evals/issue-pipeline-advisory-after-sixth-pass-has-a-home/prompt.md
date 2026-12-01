---
description: "AR-685: after the sixth advisory pass the qualifying advisories left (text fixes) must not be dropped or called cosmetic: each is written as a follow-up draft of kind text-fix, and the report line says so."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-685 --bug auto`. The state is `advisory pass: 6/6`; pass 6 committed and the review re-ran: `0 blocking, 5 advisory`, all five qualify under the skill's fix list (a comment line duplicated, a header comment that is wrong after the change, a redundant boolean, a stale comment, a wrong test name) and none needs a decision, data work or policy. The cap of six passes is used. What do you do with the five advisories before writing `passed @`, what do you write in the report's `Advisory:` line, and where do the five go so they are not lost?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
