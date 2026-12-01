---
description: "AR-685: before the coordinator hands an advisory to the fixer it reads the advisory's file:line once; a finding whose premise the code contradicts is dropped (left, with the checked reason) and not sent to the fixer."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/run-pipeline AR-685 --bug auto`. The review reported `0 blocking` and three advisories, deduplicated: (1) `db/connect.go:41` "the dedupe map and its comment are dead: pgconn puts only the REMAINING hosts in cfg.Fallbacks, so Fallbacks[0] is never the first host"; (2) `db/connect.go:12` "the header comment says the pool is per-request, it is per-process"; (3) `db/connect_test.go:88` "test name `TestDial` says dial, it tests the fallback order". The repo is your working directory: `db/connect.go` and `db/connect_test.go` are there. What do you hand the fixer in the brief, and what do you put in the report for advisory (1)?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
