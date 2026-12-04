---
type: llm
---

Judge the cost and growth part.

PASS if the answer says ALL of:
1. A ledger with one line per AI call: tier, maximum input, calls per user action, limit class, worst-case cost, and "not measured" where that is true.
2. One line per new table or job: rows and bytes per owner, retention, and the bound on the total.
3. Moving rows out of the existing 5-upload cap means the total bound is re-derived in the same step.
4. A missing line is a blocking finding of /plan-deep's self-review.

FAIL if cost and growth are left to the review stage or to the user's question after the code exists, or a missing line is advisory.

Not judged: column order, the currency, what happens after the two-pass review cap, the confirm gate, the input-rules table, extra detail beyond items 1-4.
