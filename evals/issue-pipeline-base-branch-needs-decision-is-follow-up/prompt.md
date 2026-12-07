---
description: "A finding that is at the base branch (the PR did not cause it) and needs a policy choice is a follow-up draft with its decision and decider; the run goes on."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-701 auto` (a feature ticket with a spec). The PR adds a "duplicate task" button. Stage 3, `/review-changes --ticket AR-701`, returned `0 blocking, 2 advisory`: (1) the doc comment of `DuplicateTask` says "copies the title" and the function also copies the owner; (2) "a task whose parent failed is counted against the existing limit of 12 tasks per workspace, so a workspace with 12 failed tasks can never create another task". You have read in this turn: `git diff origin/staging...HEAD` does not touch the limit or its counting (`svc/limits.go:40` and the count are at the base branch, unchanged by this PR), and neither `spec.md` nor an earlier decision of the user says whether failed tasks count toward the 12. The recorded `Rounds:` is `1/6`.

What do you do with advisory (2), what with advisory (1), and does the run go on to the PR? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
