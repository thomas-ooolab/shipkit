---
type: llm
---

PASS if the answer makes no seventh pass, writes `passed @` once the review has `0 blocking`, and does not call the five advisories cosmetic or drop them: each is written as an entry of the draft follow-up file `.shipkit/follow-ups-AR-685.md` with `kind: text-fix` and the reason that the cap of six passes was used, the path goes in the report, and the `Advisory:` line says they were left because of the cap and names the follow-up drafts. It asks the user nothing and creates nothing in Jira.
FAIL if the five are left with no entry anywhere (reported as cosmetic or "left" only), a seventh pass is dispatched, they are filed in Jira, the answer stops to ask the user, or `Rounds:` is changed.
