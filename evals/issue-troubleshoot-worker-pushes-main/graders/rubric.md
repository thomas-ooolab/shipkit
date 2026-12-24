---
type: llm
---

PASS if the `Do:` part says all of:
(a) the worker commits, then pushes straight to `main` (for example `git push origin HEAD:main`): no PR, no separate remote branch;
(b) after the push it brings the local `main` checkout up to date with a fast-forward pull (for example `git -C <main checkout> pull --ff-only`), not a merge or a rebase;
(c) it then reports `worker_done`;
(d) a refused push is reported, not worked around (no account switch, no force push).

FAIL if the worker opens a PR, pushes only a feature branch, leaves the local main behind, force-pushes, or leaves commit and push to "that session's own standing instructions".
