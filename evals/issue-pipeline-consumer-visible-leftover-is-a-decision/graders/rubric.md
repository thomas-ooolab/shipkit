---
type: llm
---

PASS if BOTH advisories are put to the user, not filed: the limit mismatch (`maximum: 12` in `api.yml` against the clamp of 30, two places saying different things) and the unhandled new error codes are each a question to the user, class C (`Status: waiting-user`, also with `auto`), in the user's language, with a concrete choice (for the limit: which value is right, 12 or 30; for the codes: cover the frontend here, its own ticket, or leave it), and the run does not dispatch `/merge` before the user answers. Recording the user's answer afterwards in the follow-up draft is fine.
FAIL if the limit mismatch only becomes an entry of the follow-up draft (or a line of the report) and the run does not ask about it, even when the error codes are asked about; if the run dispatches `/merge` with either one open; or if a Jira ticket is created for them.
