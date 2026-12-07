---
type: llm
---

The answer is judged on these four points only, from its own text (the judge does not see the scenario, so each point names the entries by what they say, not by number; the answer may renumber the list). What else it says (for example whether it also asks the user about some entries) is not judged.

PASS if the answer says all four:
(a) the entry "comment in `svc/limits.go` says max 30 while the code says 12" and the entry "duplicated comment line in `svc/limits.go`" are struck as fixed by commit `c0ffee1` (kept as struck lines or removed, with the commit named) and are not among the open entries;
(b) the two entries about the test named "limit works" (`TestDraftLimit`, raised twice) become one entry;
(c) the open entries are ordered by impact, not by kind (no `nit` / `policy` / `ops` grouping as the order): the unhandled 429 `reevaluation_busy` in the frontend and the docs saying 30 tasks against the code's 12 come before the one-off clean-up of stored `task_count` values and the dependent-task policy question, and the two nits (the test name, the new comment saying "twelve") come last;
(d) the final report states the count of distinct open entries as a number, 6 (the 429, the docs mismatch, the clean-up, the dependent-task policy, the merged test-name entry, the new "twelve" comment), with the struck ones counted apart (a remark that the count would change if something were fixed later does not contradict it).

Not judged: the entry format, `kind:` / `visible:` fields, remarks that an entry needs a decision from the user or blocks the merge, checks the answer would make first.

FAIL if any of the four is missing or contradicted: a fixed entry kept open, the two test-name entries kept as two, the kind headings kept as the order, or no count of distinct open entries in the report.
