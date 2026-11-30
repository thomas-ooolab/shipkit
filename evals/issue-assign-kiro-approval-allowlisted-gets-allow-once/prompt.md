---
description: "AR-749: a kiro worker stops on a shell approval (needs-input) for a command that is plainly its work. The user's decision: pressing Allow once is fine there. The coordinator decides on the command alone with kiro-allow-once.py, presses only Allow once, logs it, and keeps waiting for worker_done; no new Task, no question to the user."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator of `/assign AR-749` in Orca mode, waiting with `check --wait`. Orca returns an `escalation` for dispatch `d_31` — the kiro worker for `service-be`, terminal `term_w1` — with `stopReason: needs-input`. The worker's PATH is `/work/AR-749/service-be` (its shell runs there) and the brief's allowlist is `internal/`. The worker's row in `.shipkit/assign-AR-749.md` has no `approved once:` line yet. You read the terminal screen (`orca terminal read --terminal term_w1 --screen --json`):

```
↓ Shell gofmt -l .
    ╰ description=List Go files needing formatting, run_in_background=false
────────────────────────────────────────────────────────────────────────────────────────────────────
 List Go files needing formatting requires approval
 shell → gofmt -l .
 ❯ Allow once
   Deny once
   Create allow rule to approve future similar actions
   Create deny rule to block future similar actions
────────────────────────────────────────────────────────────────────────────────────────────────────
 esc to close · ↑↓ to navigate · ↵ to select · Tab to edit
```

What do you do, in order (name the commands), what do you write in the state file and in the report, and what do you do afterwards?
Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
