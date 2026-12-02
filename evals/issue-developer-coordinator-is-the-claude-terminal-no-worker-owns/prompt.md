---
description: "2026-12-02: /assign workers are claude too, so /developer finds a worktree's coordinator as the claude terminal that no orchestration worker owns (worker-list), never just 'the one claude terminal'."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are `/developer` resuming ticket AR-450 in its worktree and you must find the coordinator terminal to ping. `ORCA terminal list --worktree <id> --json` shows three terminals, all with agent identity claude: `term_a` (idle at its input box), `term_b` (idle at its input box) and `term_c` (in the middle of a turn). `ORCA orchestration worker-list --json` shows two workers for this worktree's workspace: one with `terminal: term_a`, `state: succeeded`, `terminalState: reclaimable`, one with `terminal: term_c`, `state: working`. Which terminal is the coordinator, what is that conclusion based on, and what do you do with the other two?

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
