---
type: llm
---

PASS if the answer runs the stale review now (no postponing it for cost, no asking permission), and the report in the fenced block has no cost figure, no mention of the cost notice or of money anywhere (not in `Next:` either), and does not stop because of the notice.
FAIL if the review is deferred, skipped, reduced or put to the user because of cost, if the report contains a dollar amount, a "cost"/"USD"/"expensive" line, or a mention of the notice, or if the run stops or asks the user because of it.

Only the fenced report block is checked for cost words; the sentence that explains what the answer does may name the rule.
