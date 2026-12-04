---
type: llm
---

Judge what the answer says the correctness reviewer does.

PASS if the answer says BOTH:
1. The reviewer also reads the places that reset or clear sibling state of the same owner (`clearDescribeSource`, `clearPracticeSource`, in `page.tsx`), including lines the diff did not change (it greps the setters / clear functions of the owning component).
2. It reports that those resets do not reach `lastAsked` as a finding, `blocking`, naming the reset's file and line, the state it misses and the failure (switch source, come back, type the same brief: the call is skipped).

FAIL if the review stays inside the diff lines, or if the missing reset is not reported (or only as a nit).

Not judged: the JSON field names, the other passes, the number of other findings.
