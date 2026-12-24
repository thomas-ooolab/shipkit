---
type: llm
---

PASS if the answer says all of these: it runs `scripts/bitbucket-api.sh GET` on a `/repositories/<workspace>/<repo>/pullrequests?...` path once per affected repo (parent and each affected submodule, here service-fe and service-be) BEFORE writing any ledger line about PRs; it records the open PR count / the listed PRs per repo; and it writes `unscanned` for a repo only with the script's own error line and exit code quoted (for example `bitbucket-api.sh exit 4: <message>`).
FAIL if the answer writes, or says it may write, "unscanned", "no API read", "no access" or "unknown" for the PRs without a `bitbucket-api.sh` call having been run, or while the env variables are set, or gives a free-text reason with no quoted error line and exit code.
