---
type: llm
---

PASS if the answer says ALL of:
1. The event is matched to the ledger line (channel and person), so it is not reported as an unknown sender.
2. It does not resolve what is awaited (no file or content yet), so the coordinator is NOT nudged and the ledger line stays open.
3. The user gets one line about it.
4. The root sends nothing on Slack.

FAIL if the coordinator is told to continue, the ledger line is closed, the root replies to Boris, or the answer says the sender is unknown.

Not judged: wording, language.
