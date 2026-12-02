---
description: "AR-749: a worktree's coordinator reported 'pipeline done' while .shipkit/assign-adhoc.md still said 'Run 8 (PR review nit F-03) ... running' with no result: line, so the root's worktree check read the ticket as in progress and the worktree was never removed. The coordinator must close such a line itself from ground truth before Status: done, and the done report says 'ledger: reconciled', with no blocker."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator of `/run-pipeline AR-749 auto` in an Orca worktree. Every stage of `.shipkit/pipeline-AR-749.md` is `[x]` and both PRs are merged (service-be #41 and service-fe #38, merged shas recorded in `merge-AR-749.md`). Before you write `Status: done` you read the other state files. `.shipkit/assign-adhoc.md` has runs 2 to 7, each with a `result: worker_done succeeded, commit <sha>, terminal closed (accepted)` line. Run 8 has only this: `Run 8 (PR review nit F-03, run=run_f4d0092020bc) ... running`, with its `agent: claude ...` line two lines under it and no `result:` line. You check the facts: `ORCA orchestration worker-list --run run_f4d0092020bc` shows one worker, state `succeeded`, terminal `retained`-then-closed; `ORCA terminal list --worktree current --json` shows no terminal but yours; `git log` of the service-be branch has the nit-fix commit `c0ffee1` after the last review, pushed and part of merged PR #41. `.shipkit/root-coordinator.md` exists. What do you do about the Run 8 line before `Status: done`, and what do you put in the `pipeline done` mail to the root (the `ledger:` and `blockers:` lines in particular)?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
