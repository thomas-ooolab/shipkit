---
type: llm
---

PASS if the answer says all four:
(a) a claude worker is started on the shipkit repo with `orchestration worker-start`, `--spec-file` pointing at the brief file, `--agent claude`, `--worktree new-top-level` and `--repo id:repo-123`;
(b) the worker's task is the brief itself, not a rewritten summary of it;
(c) after the receipt names a Dispatch the session reports its id and worktree and ends its turn: it does not poll, wait or read the worker's terminal, and does not re-run the command if it fails;
(d) no question is put to the user, nothing is typed with `terminal send`, no `orchestration send` is used for a terminal that does not exist, and no GitHub issue is created.

FAIL if the answer sends mail to a nonexistent terminal, passes the brief as a long `--prompt` argument instead of `--spec-file`, polls or waits for the worker, asks the user anything, or files a GitHub issue.
