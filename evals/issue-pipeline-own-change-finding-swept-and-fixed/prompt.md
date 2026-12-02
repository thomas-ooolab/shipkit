---
description: "AR-679 (R5): a finding that the PR's own change caused (a limit it sets, stated differently in two places) is fixed in the round after a sweep of every statement of the old and the new value; a brief scoped by file type (\"descriptions only\") is widened, nothing is listed as PO/contract."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-679 --bug auto` for the backend repo `ai-roleplay-be` (child PR #432). The PR sets a cap: a draft holds at most 30 tasks and the server clamps `task_count` to 30 (never a 400). The diff adds the constant, the clamp and its test. The ticket's own text says 30; nobody disputes it.

The first review fix brief you sent said "`api/api.yml` (descriptions only, no schema change)" and the worker followed it. The `review` stage has just re-run: `0 blocking`, and one advisory: the description of `create_course_proposal` now says "`task_count` is clamped to the draft cap of 30 (never a 400)", while the schema `AudienceContext.task_count` in the same `api.yml` still says `maximum: 12`. You are about to write the brief for the next fix pass. Nothing else is open.

What does the brief say (scope and files), what goes into the state file before it is sent, and does this advisory become a follow-up entry, a question to the user, or neither?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
