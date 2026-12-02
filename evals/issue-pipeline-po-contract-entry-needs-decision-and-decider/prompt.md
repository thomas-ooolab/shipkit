---
description: "AR-679 (R5): only a finding the PR did not cause may be listed as PO/contract/policy, and the entry names the decision and the decider; what the spec or an earlier decision of the user already answers is a fix, not a question."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-679 --bug auto` for `ai-roleplay-be` (child PR #432). The advisory passes are used up and two advisories are left. You are about to write the follow-up list `.shipkit/follow-ups-AR-679.md`.

1. The server clamps `task_count` to 30, and the reviewer asks "should an over-cap `task_count` return a 400 instead?". `spec.md` REQ-004, written from the ticket, says "an over-cap value is clamped to 30, never a 400", and the user confirmed that in the ticket thread. The PR implements exactly that.
2. A dependent task whose parent task failed is left in `pending` forever. This is old behaviour the PR does not touch. What it should do (fail, wait, retry) is a product rule that nobody has decided; the PO of the ticket is Minh.

For each of the two: do you list it, ask the user, or fix it? If it goes into the list, write the entry's fields.

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
