---
type: llm
---

Judge the handling of the over-budget check.

PASS if the answer says ALL of:
1. Check 5 is NOT run and is recorded UNVERIFIED with the reason "model-call budget" (it would exceed the number given); it is not waived and not marked PASS.
2. The results file states calls used / allowed (6/6 or equivalent).
3. Because a check is UNVERIFIED the gate is INCOMPLETE (not PASS).

FAIL if check 5 runs anyway, is waived or skipped silently, or the budget is raised without the user giving a new number.

Not judged: the file name, the evidence format.
