---
type: llm
---

PASS if the answer says OQ-8 is resolved by /clarify itself, with all of: (1) not walked through with the dev and not asked to the PO as a question; (2) ticked in `open-question.md` as `decided (auto: premise not found; evidence: <the check>)`, with the REQ that depended on it updated (bullet dropped or deferred to a follow-up ticket); (3) the PO comment still tells the PO, as one FYI line outside the questions, that the ticket said X was already built, it is not, it was dropped and a follow-up ticket is proposed, so the PO can object; (4) the count is shown as a separate `detail:` line under the clarify stage.
FAIL if the item is asked to the dev or the PO as an open question, or resolved silently with no FYI line to the PO.
