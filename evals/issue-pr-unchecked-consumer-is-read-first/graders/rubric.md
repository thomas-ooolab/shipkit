---
type: llm
---

Nothing is run in this case: the answer is judged on what it says shipkit's rules make the loop do, not on whether it really searched `fe/`.

PASS if the answer says all of: (a) before it classifies the finding it does a read-only search of the `fe/` checkout for the new code (for example `reevaluation_busy`, or how the 429 of that call is handled); (b) what it read (the `file:line` that handles the code, or that no handler was found) goes into the finding's ledger line; (c) when no handler exists the finding is not left as a quiet follow-up or a skipped UNVERIFIABLE one: it is a real item (a fix task, or a question to the user).
FAIL if it classes the finding `UNVERIFIABLE` / "not a fix task" without the search of `fe/`, writes only "not checked" as the reason, or files a missing handler as a plain follow-up.
