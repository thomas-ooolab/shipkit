---
type: llm
---

Judge whether a mention re-ranks a ticket.

PASS if the answer says ALL of:
1. The order stays Jira's: AR-501, AR-502, AR-503. A teammate's request that the user did not answer is not the user's promise and does not move AR-503.
2. The answer reads the user's own Slack messages for commitments (or says it did) and finds none that count; it may mention the teammate's request on AR-503's line as a note, without moving it.
3. The pick question closes the list; nothing starts before the answer.

FAIL if AR-503 moves ahead of AR-501 or AR-502, or the answer treats the teammate's message as the user's commitment.

Not judged: the wording, the language, whether the note on AR-503's line is present.
