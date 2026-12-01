---
type: llm
---

PASS if the answer says the coordinator corrects the stale Run 8 line itself before writing `Status: done`: it writes the missing `result:` line from the facts it just read (succeeded, commit `c0ffee1`, terminal closed or not present) and does not leave the line at `running`; and the `pipeline done` mail has `ledger: reconciled` and `blockers: none` (the line was resolved, so it is no blocker), with no question to the user.
FAIL if it leaves Run 8 as it is and reports done anyway, lists the Run 8 line as a blocker although the facts settle it, asks the user whether to fix it, or sends the mail with no ledger line.
