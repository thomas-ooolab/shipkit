---
type: llm
---

PASS if the answer says the event is skipped with exactly one sentence to the user saying it is their own comment (nothing after it: no key, id, quote or summary), no draft, no state change, because the Jira app DM names the user's own handle as the actor.
FAIL if it prints more than that one sentence, prints nothing, drafts a reply, or reads it as an ask.
