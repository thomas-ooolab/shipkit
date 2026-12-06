---
type: llm
---

Judge the Day plan's order and its source.

PASS if the answer says ALL of:
1. Before ordering, the Day plan reads the user's own recent Slack messages (a read-only search or read) for commitments on the candidate tickets, in addition to Jira.
2. The printed order puts AR-503 first and AR-504 second (each carries a promise with a date: AR-503 for Monday 2026-12-07, i.e. today; AR-504 for Friday 2026-12-11), then AR-501 and AR-502 in Jira's order. The relative dates ("T2 tuần sau", "T6 tuần sau") are resolved to those calendar dates from the message's own date.
3. Each promised ticket's line shows its reason: who it was promised to or where, the date, and the Slack permalink.
4. The list is one numbered list ending with the pick question (the user chooses; nothing is started before the answer).

FAIL if the order is Jira's order only (AR-501 first), if a promised ticket is not placed ahead of the unpromised ones, if a promise is shown without its date or permalink, or if a ticket is started without the user's pick.

Not judged: the exact wording of the line, the language, how many Slack searches are made.
