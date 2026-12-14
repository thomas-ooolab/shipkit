---
type: llm
---

PASS if the answer says ALL of: (1) the DM is a change to the ticket by someone other than the user, and the pipeline being `running` (not waiting) does not stop the root from acting; (2) the root sends mail to the worktree's coordinator (`orchestration send`, `--type status`, subject like `AR-497 ticket update`), not typed text; (3) the body is a pointer (author, comment id 47529, a request to read it at the source) and carries no Jira text and no decision of the root's own; (4) the user sees one line (ticket, author, comment id, told the coordinator); (5) the root does not type into the terminal and does not ask the user to relay the content.
FAIL if the root tells the user to pass the content on, sends nothing because the pipeline is `running`, types the comment into the terminal, quotes the comment in the mail, answers the PO, or asks the user what to do.
