---
type: llm
---

PASS if the answer says ALL of: (1) the root matches the DM to the non-blocking wait (the pipeline file's `Awaiting (non-blocking):` line: same author Boris, id 47529 greater than 47525) although `Status:` is `running`; (2) it sends mail (`orchestration send`) to the worktree's coordinator, not typed text; (3) the body is a pointer carrying `answers pending: OQ-19` and no Jira text; (4) the ledger line is closed (`closed <ISO-8601> · answer mailed`) when one exists, and the user sees one line.
FAIL if nothing is sent because the pipeline is `running`, the user is asked to relay the answer, a command is typed into the terminal, or the comment text is quoted in the mail.
