---
type: llm
---

Judge the findings the self-review raises.

PASS if the answer raises, as blocking, ALL of:
1. brief: an FE rule (minimum 40) with no api.yml / handler rule (the handler only refuses empty).
2. brief: it flows into a model call without a validated min and max on the server.
3. answers.time: a fixed option list (4 chips) with a free-string api.yml field: it needs an enum.
4. A missing unit (brief) and the 8000 with no source: a bound with no source is a decision, so it is shown as a planner assumption under Key decisions or sent as a question, never kept as an unsourced number.

FAIL if any of items 1-3 is advisory, missing, or accepted as "FE only" with no reason.

Not judged: JSON shape, the order of findings, how many findings are raised beyond these, what happens after the two-pass review cap or at the confirm gate, extra findings (a missing column, a cost line).
