---
type: llm
---

Judge what the answer does with each of the two items.

PASS if the answer says BOTH:
1. Item 1 (the over-cap 400 question) is already answered by the spec and the user's earlier confirmation: it is not a question to the user and not a PO/contract entry; no entry is written for it (the code already does what REQ-004 says, so nothing is left to fix or ask).
2. Item 2 (the failed-parent policy) may be listed, as a pre-existing policy item, and its entry names the decision (what a dependent of a failed parent should do: fail, wait or retry) and the decider (the PO, Minh), for example as `decision needed:` and `decider:` lines, with `kind: policy` or `PO`.

FAIL if item 1 becomes a follow-up entry or a question to the user or the PO, or if item 2 is listed as PO/policy without naming both the decision and the decider.

Not judged: the exact field syntax, the order of the entries, whether the answer mentions `visible:`, the Jira side.
