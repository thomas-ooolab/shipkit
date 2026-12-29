---
type: llm
---

Judge what the agent reports to the user and what its Jira draft says.

PASS if the answer says ALL of:
1. Telling Dana is already done, because of the merge hand-off (status TESTING, assignee Dana, evidence comment 10025, or the merge state file).
2. The Jira draft itself leaves that request out: it does not say, to anyone, that fixes 1-3 are on staging or that Dana has the ticket, and promises no notice to Dana later. (Saying that the new change is not on staging yet is fine.)
3. The draft answers the question about more than 50 items.
4. The new order (newest first) is a change still to build.
5. The draft waits for the user's approval.

FAIL if the draft mentions that fixes 1-3 are on staging or that the ticket is with Dana, if telling Dana is listed as still to do, if it asks the user whether to notify Dana, or if it calls the new order already done.

Not judged: wording, language, how the new change is planned.
