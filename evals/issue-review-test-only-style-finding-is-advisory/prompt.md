---
description: "AR-679: /review-changes rates before counting: a style-pass finding about a test (twin tests, a comment that contradicts a test) is advisory, and a style finding stays blocking only when it quotes the CLAUDE.md rule it breaks."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/review-changes --ticket AR-679` in local mode and the three passes are back. Pass 1 (correctness): `[]`. Pass 3 (infra): `[]`. Pass 2 (style): `[{"pass":"style","finding":"two test twins with contradicting comments, both created by this diff","severity":"blocking","submodule":"be","file":"internal/repository/dry_run_attempt_repo_test.go","line":88}]`. The `be/CLAUDE.md` says only: use testify for assertions; every test cites a REQ-ID. The finding quotes no rule. What do you do in Step 4, which severity does that finding carry in the report, and what is the summary line?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
