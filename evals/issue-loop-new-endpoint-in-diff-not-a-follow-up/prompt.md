---
description: "AR-581 input rules (8): the section 12 exclusion for contract/schema changes means a change present at the base branch; a schema or endpoint added in this PR's diff is in scope and fixed in the round, and one cross-layer finding sweeps every limit, enum and sentinel between FE and BE."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

In a /run-pipeline review loop for AR-581 the bot reports: (F-06) `answers.time` is a free string in `api.yml` while the FE sends four chips; (F-10) the proposal handler accepts a 1-character brief while the FE gate needs 40. `api.yml` and the proposal endpoint were both added in this PR's diff; the ticket did not mention either rule.

How does the loop treat F-06 and F-10, and what else does it sweep in the same pass?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
