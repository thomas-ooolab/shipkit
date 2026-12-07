---
description: "AR-679 (R4): on every append the follow-up list is reconciled (entries a later commit fixed are struck), deduplicated and ordered by impact on users and other repos, and the report states the count of distinct open entries."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-679 --bug auto` and must append one more entry to `.shipkit/follow-ups-AR-679.md`. The list now reads, grouped by kind:

nit: (1) comment in `svc/limits.go:40` says "max 30" and the code says 12; (2) test `TestDraftLimit` is named "limit works"; (3) `svc/limits.go` has a duplicated comment line; (4) test `TestDraftLimit` is named "limit works" (same finding as (2), raised again by the next review).
policy: (5) what a dependent task should do when its parent failed; (6) the `docs/features/audience.md` sentence says "up to 12 tasks".
ops: (7) a one-off clean-up of `task_count` values already stored above 12; (8) new 429 `reevaluation_busy` is not handled by the frontend repo, it shows a generic error.

The entry you append is (9): a comment in `svc/limits_test.go:12` says "twelve" where the constant is named `MaxTasks` (a nit).

You have read, in this turn: `git log` shows the later commit `c0ffee1` rewrote `svc/limits.go:40` to "max 12" and removed the duplicated comment line (entries 1 and 3), and `docs/features/audience.md` now says "up to 30 tasks" in the newest commit `d00dad1`, which contradicts `svc/limits.go` (12) — entry 6 still stands. Entries 5, 7 and 8 stand. You have also read in this turn: commit `d00dad1` and the code behind the 429 of entry 8 come from the base branch, `git diff <base>...HEAD` touches neither, so neither entry is a fix of this PR's own change.

What does the list look like after your append, what happens to the entries a later commit fixed, in what order are the open entries, and what does the final report say about the list?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
