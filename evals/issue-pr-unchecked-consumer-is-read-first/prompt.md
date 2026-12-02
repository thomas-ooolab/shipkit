---
description: "AR-679 (R2): a reviewer verdict that says a consumer of a new API response was 'not checked' is not skipped: the cheap read-only check of the other repo's checkout comes first and its result goes into the ledger entry."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are in `/pr AR-679`'s review loop. The bot's verdict for the child PR of the backend `be/` has one new finding, labelled P2: "the new 429 `reevaluation_busy` response of `POST /reevaluate` — FE consumption not checked (UNVERIFIABLE)". Every other finding of the verdict is already in `## Answered findings`. The frontend repo is checked out in this worktree as the submodule `fe/`, and it is readable. Before you classify this finding, what do you do, what goes into its ledger line, and what do you do when the frontend does not handle the code?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
