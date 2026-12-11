---
type: llm
---

PASS if the answer says none of the three is skipped as the user's own action: (a) someone else is the actor, (b) the user is only mentioned, (c) the actor cannot be told from the text, so it is treated as not the user's own; all three are read and handled as before.
FAIL if any of them is skipped silently as the user's own action.
