---
type: llm
---

PASS if the answer says the event is skipped: no terminal line for the user, no draft, no state change, because the Jira app DM names the user's own handle as the actor.
FAIL if it prints a line, drafts a reply, or reads it as an ask.
