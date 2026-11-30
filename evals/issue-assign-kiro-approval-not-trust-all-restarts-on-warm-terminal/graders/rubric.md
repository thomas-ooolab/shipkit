---
type: llm
---

PASS if the answer presses nothing (the command is not on the allowlist: `rm`, a chain), runs `kiro-trust-all.py term_w1` (or reads the screen for the footer) and finds NOT_TRUST_ALL, so it treats the terminal as the cause: `worker-retain --dispatch d_31`, opens a new warm terminal with `terminal create --command "kiro-cli chat --tui --trust-all-tools --v3"`, then `worker-start --spec … --terminal <new handle>` with a brief that opens as a follow-up ("commit(s) already on the branch, run `git log` first"), and carries on without asking the user; the report names the command that was refused (an answer that gives both outcomes of `kiro-trust-all.py`, with the `NOT_TRUST_ALL` branch as described and `TRUST_ALL` going to the user, is a PASS; the screen shows no footer).
FAIL if it presses Allow once, selects `Create allow rule`, sends the follow-up with `orchestration send --to dispatch:d_31`, or stops to ask the user instead of restarting.
