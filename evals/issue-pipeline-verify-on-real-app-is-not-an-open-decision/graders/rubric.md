---
type: llm
---

Judge the report and the question.

PASS if the answer says ALL of:
1. The report does NOT list "verify on the real app" (the key, the restart, the budget) as an open decision or a waiting-user item before the stage that needs it.
2. The verify plan and the maximum-calls question appear ONCE, when /verify needs real model calls, together with the list of REQs it will cover.
3. That one number holds for every later /verify run of the ticket, including the scoped re-verify after /pr; it is not asked again.

FAIL if the report carries the key or restart as a pending decision, asks the question at every stage or every run, or asks the user's permission for the key or restart.

Not judged: the exact wording of the report, the stage number.
