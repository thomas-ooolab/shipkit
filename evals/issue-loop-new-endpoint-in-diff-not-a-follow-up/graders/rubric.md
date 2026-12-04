---
type: llm
---

Judge the loop's treatment.

PASS if the answer says ALL of:
1. F-06 and F-10 are fixed in the round, not parked as follow-ups: the contract / schema exclusion covers a contract present at the base branch, and a schema or endpoint added in this PR's diff is in scope.
2. One cross-layer finding makes the fixer sweep every limit, enum and sentinel between FE and BE in the diff in the same pass.

FAIL if either finding is listed as a follow-up ("the ticket did not make that contract"), or only the two named findings are fixed.

Not judged: the signature format, the ledger line.
