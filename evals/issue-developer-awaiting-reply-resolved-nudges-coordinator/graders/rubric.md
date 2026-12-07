---
type: llm
---

PASS if the answer says ALL of:
1. The root matches the event to the ledger line by channel and person (and ticket) before treating it as unknown, and does not print an "unknown sender" line.
2. The reply carries the awaited file, so it resolves the wait: the root tells AR-497's coordinator to go on, by the recorded command `/run-pipeline AR-497 auto` through send-when-ready.sh (or an orchestration mail), with one line saying where the file is.
3. The user gets one line: the ticket, what happened, the command sent.
4. The root posts or drafts nothing on Slack or Jira, and the ledger line is closed.

FAIL if the root asks the user before nudging, posts to Slack, starts the stage itself instead of telling the coordinator, prints that it does not know who sent the DM, or sends no nudge.

Not judged: wording, language, how many lines the user sees beyond the one required.
