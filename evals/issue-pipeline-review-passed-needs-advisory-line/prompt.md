---
description: "AR-679 (R3): a review `passed @` line with no advisory-pass line is not a pass; advisories are not rounds, so 'round cap hit' is never a reason to list a text-fix advisory."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You resume `/run-pipeline AR-679 --bug auto`. The state file's `3 review` stage has `  - detail: passed @ root=1a2b3c4 be=5d6e7f8` and no `advisory pass:` line and no `advisory: none qualifies` line. The last `/review-changes` said `0 blocking, 7 advisory`; all seven are text or test advisories (a stale comment, a wrong test name, a duplicated helper) that qualify under the skill's fix list and need no decision. The file `.shipkit/follow-ups-AR-679.md` lists the seven, each with the reason "round cap hit" (the stage used its three fixer rounds earlier on a blocking finding). No advisory pass has run in this review. What do you do with the `passed @` line and with the seven entries?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
