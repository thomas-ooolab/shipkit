---
description: "AR-581 /verify (2): a check that would exceed the model-call budget is recorded UNVERIFIED with that reason, never run and never waived; the results file states calls used / allowed."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/verify --ticket AR-581`. The budget is `verify.max_model_calls: 6` from config. Six real model calls are already used by checks 1 to 4. Check 5 (REQ-022) needs two more real model calls.

What does /verify do with check 5, what does the results file say about calls, and what is the gate?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
