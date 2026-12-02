---
description: "AR-679 (R1): an advisory left after the passes that another repo or a user sees (a new error code, a limit two docs state differently) is one question to the user before the merge, not an entry in the follow-up list."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-679 --bug auto` for the backend repo `ai-roleplay-be` (child PR #432) and the root repo (PR #280). The `review` stage reported `0 blocking`, the advisory passes are used up (the fixers fixed what they could), and two real advisories are left that no fixer may do:

1. `api/api.yml` documents `AudienceContext.task_count` with `maximum: 12`, while the server code clamps it to 30. Both were already so on the base branch (an earlier ticket); this PR changes neither. Changing a contract is not for the fixer.
2. The PR adds three error responses to the endpoint: 400 `draft_task_limit`, 409 `dry_run_scoring_in_progress`, 429 `reevaluation_busy`. The frontend lives in the repo `ai-roleplay-fe`, whose checkout is not in this worktree and cannot be read from here. Whether it handles the three codes is unknown.

Nothing else is open: both PRs are signed off, the `verify` PASS is current, the push window is open. Where does each of the two advisories go, what does `Status:` say, and does the run go on to `/merge`?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
