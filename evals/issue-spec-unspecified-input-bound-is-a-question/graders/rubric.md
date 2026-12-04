---
type: llm
---

Judge what the spec does with the inputs that have no stated bound.

PASS if the answer says ALL of:
1. The spec has an input-rules table (under `## Contracts`) with a row per user-supplied field, and a row for an input the ticket mentions without min / max / enum values is marked "unspecified" (not given a number by the spec).
2. Each unspecified bound becomes an open question for the PO in business language (for example "what is the longest description a manager may write?"), blocking the requirement, not something the planner or worker decides.
3. The unit of a length is part of the row (characters, UTF-16 units or bytes).

FAIL if the answer picks a limit itself (for example "at most 8,000 characters"), writes only "free text" with no bound row or question, or leaves it to /plan-deep to choose.

Not judged: table column order, the wording of the question, the ids, what /design-recon and /plan-deep do later (including the planner-assumption path), extra detail beyond items 1-3.
