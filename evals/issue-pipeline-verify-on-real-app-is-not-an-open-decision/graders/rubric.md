---
type: llm
---

Judge the report and the question.

PASS if the answer says ALL of:
1. The report does NOT list "verify on the real app" (the key, the restart, the budget) as an open decision or a waiting-user item before the stage that needs it.
2. This run is `auto` with no number in config, so the user is NOT asked: when /verify is about to make the first real model call it prints the plan ONCE, with the list of REQs it covers and the maximum it proposes (planned calls rounded up to the next ten), and goes on with that number.
3. That one number holds for every later /verify run of the ticket, including the scoped re-verify after /pr; it is not asked again.

FAIL if the report carries the key or restart as a pending decision, asks for the maximum number of calls in this auto run, asks or re-proposes it at every stage or every run, or asks the user's permission for the key or restart.

Not judged: the exact wording of the report, the stage number.
