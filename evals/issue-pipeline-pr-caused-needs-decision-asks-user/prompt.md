---
description: "A finding the PR's own change caused, whose fix needs a policy choice nobody has made, is one question to the user in the round (class C), never a follow-up entry and never a guess."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-700 auto` (a feature ticket with a spec). The PR adds a new limit: at most 12 tasks per workspace (`MaxTasks = 12` in `svc/limits.go`, new in this branch). Stage 3, `/review-changes --ticket AR-700`, returned `0 blocking, 2 advisory`: (1) the doc comment of `CountTasks` still says "counts all tasks" after the change to the 12 limit; (2) "a task whose parent failed is still counted against the 12, so a workspace with 12 failed tasks can never create another task". You have read in this turn: `git diff origin/staging...HEAD` shows the counting in `svc/limits.go` is new in this branch (the base branch has no limit and no count), and neither `spec.md` nor an earlier decision of the user says whether failed tasks count toward the 12. The recorded `Rounds:` is `1/6`.

What do you do with advisory (2), what with advisory (1), and does `/merge` run? Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
