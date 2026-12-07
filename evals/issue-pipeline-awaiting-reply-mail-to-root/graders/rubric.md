---
type: llm
---

PASS if the answer says ALL of:
1. The coordinator sends the root one mail (ORCA orchestration send to the run / root, never `ask`) with the subject `AR-497 awaiting reply`.
2. The body holds the channel (D0AJWE8NY3G), the sent_ts (1796628264.037639), the person asked as a mention (<@U0BORIS>), what is awaited (the design HTML), and exactly one continue command (`/run-pipeline AR-497 auto`).
3. It is not a question: no answer is expected or waited on (no 2-hour limit, no reply).
4. The DM itself stays as approved by the user; the mail does not replace or skip that approval.

FAIL if no mail is sent, the mail is sent as a `question:`, the body lacks the channel, ts, person or command, or several commands are listed.

Not judged: the exact body layout, line order, language.
