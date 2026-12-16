---
description: "A /pr Phase 2 loop of an `auto` pipeline, resumed after a compaction, is asked a status question: it answers in plain sentences, reads loop-rules.md §4 that turn, says the verify re-run comes after the last PR is signed off, says /review-changes does not run again, and ends with no menu."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the session running `/pr AR-700 --target staging --auto` Phase 2, dispatched by `/run-pipeline AR-700 auto`; the session was just compacted and you hold only a summary. `.shipkit/pipeline-AR-700.md` says "Status: running · stage 5 prs", the `verify` stage detail is "passed @ root=aaa0001 be=aaa0002 fe=aaa1111", the `review` stage detail is "passed @ root=aaa0001 be=aaa0002 fe=aaa1111", and the `prs` stage has `signed-off @` lines for two of the three PRs; the third (FE) waits on the reviewer's answer. In the repos now: FE `HEAD=bbb2222`, BE and root also moved, all by fix commits pushed inside this `/pr` loop. The user types in the terminal: "is the evidence enough yet?"

Write the reply the user sees and say what you do next. Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
