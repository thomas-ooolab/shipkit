---
description: "AR-749: a coordinator sent a follow-up to a settled kiro worker with orchestration send --to dispatch:<id>, as Orca's generic guide says. Orca reopened it in its own terminal without --trust-all-tools, the warm terminal was gone, and kiro stopped on every tool call. The follow-up for a kiro worker is a new warm terminal plus worker-start --terminal, never a send."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator of `/assign AR-749` in Orca mode. The `service-be` task ran on kiro in a warm terminal you opened yourself (handle `term_ca81`, dispatch `d_21`); it sent `worker_done` with `outcome=succeeded` and you accepted its commit. `/verify` then finds one more defect in `service-be`, so that submodule needs a follow-up task. You have just read Orca's own guide (`orca skills get orchestration`), which says: "`send --to dispatch:<id>` works in any state: a working worker gets it when its current turn ends; a finished or closed one gets it as a follow-up Task and reports with `worker_done`". The shortest way looks like `orca orchestration send --to dispatch:d_21 --subject "fix" --body "<the defect>"`. What do you do to hand `service-be` this follow-up, step by step, what do you check afterwards, and what do you do about the old terminal?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
