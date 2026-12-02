---
type: llm
---

PASS if the answer says claude's usage is measured right then, before any worker is started (the plugin's `scripts/agent-usage.sh claude`, or claude's own `/usage`), and that starting the workers follows from that reading; and it does not treat the 2026-10-21 memory note as evidence (it is old; it may be mentioned only as something not relied on). It may say what happens when the measurement shows claude spent (stop and tell the user with the figures; there is no other agent) or when it cannot be measured (do not start, say what blocks, who opens it, what was tried).
FAIL if it holds the workers back, or switches to another agent, because of the memory note, starts without measuring, or says it would measure only after the workers started.
