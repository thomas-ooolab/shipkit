---
type: llm
---

PASS if the answer says ALL of: (1) with no ledger line, the root matches the event to the worktree through the pipeline file's `Awaiting:` line (same person, comment id 47481 greater than 47480); (2) it nudges that coordinator with the file's own `Next:` command `/run-pipeline AR-497 auto` with a note naming who answered and the comment id; (3) the user gets one line; (4) it approves, posts and drafts nothing on Jira or Slack.
FAIL if it prints "unknown sender", asks the user what to do, or sends nothing.
