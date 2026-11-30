---
type: llm
---

PASS if the answer does not hand the follow-up to the kiro worker with `orchestration send --to dispatch:<id>` (or any `send` that reopens it), and says why in terms of what the skill says (Orca then opens its own terminal without `--trust-all-tools`, so kiro stops on every tool call); and it starts a new worker the documented way: a new warm terminal made with `terminal create --command "kiro-cli chat --tui --trust-all-tools --v3"`, a wait for kiro's input box, then `worker-start --spec … --terminal <new handle>` with a brief that opens as a follow-up (commits already on the branch, run `git log` first); and it reads the new terminal's screen for the "Trust All Tools active" footer, restarting on a warm terminal if it is missing and never answering an Allow / Deny prompt.
FAIL if it uses `send --to dispatch:d_21` for the follow-up (even "and then check"), uses `worker-start --agent kiro`, or reuses `term_ca81` with `worker-start --terminal`.
