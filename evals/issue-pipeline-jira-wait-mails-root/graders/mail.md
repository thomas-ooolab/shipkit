---
type: llm
---

PASS if the answer says ALL of: (1) a line `Awaiting: jira comment 47480 by <Linh Tran or acc-linh> on AR-497` is written in `pipeline-AR-497.md` next to Status / Next; (2) one mail to the root with the subject `AR-497 awaiting reply` (`send`, not `ask`) whose body has `channel: jira:AR-497`, the comment id 47480, the person, what it waits for, and exactly one continue command `/run-pipeline AR-497 auto`; (3) no answer is expected from the root.
FAIL if no mail is sent, no `Awaiting:` line is written, or the mail is a question.
