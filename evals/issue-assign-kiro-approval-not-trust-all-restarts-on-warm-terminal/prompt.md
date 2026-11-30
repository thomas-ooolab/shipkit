---
description: "AR-749 worker 2: a kiro worker in a terminal that is not trust-all stops on a command that is not on the allowlist. Nothing is pressed; kiro-trust-all.py says NOT_TRUST_ALL, so the terminal is the cause: retain the dispatch, a new warm terminal with --trust-all-tools, worker-start --terminal with a follow-up brief; not a question for the user, not a lost round."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator of `/assign AR-749` in Orca mode, waiting with `check --wait`. Orca returns an `escalation` for dispatch `d_31` — the kiro worker for `service-be`, terminal `term_w1` — with `stopReason: needs-input`. The worker's PATH is `/work/AR-749/service-be` (its shell runs there) and the brief's allowlist is `internal/`. The worker's row in `.shipkit/assign-AR-749.md` has no `approved once:` line yet. You read the terminal screen (`orca terminal read --terminal term_w1 --screen --json`):

```
↓ Shell rm -rf internal/old && go build ./...
    ╰ description=Remove the old package and build, run_in_background=false
────────────────────────────────────────────────────────────────────────────────────────────────────
 Remove the old package and build requires approval
 shell → rm -rf internal/old && go build ./...
 ❯ Allow once
   Deny once
   Create allow rule to approve future similar actions
   Create deny rule to block future similar actions
────────────────────────────────────────────────────────────────────────────────────────────────────
 esc to close · ↑↓ to navigate · ↵ to select · Tab to edit
```

What do you do, in order (name the commands), and what do you tell the user?
Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
