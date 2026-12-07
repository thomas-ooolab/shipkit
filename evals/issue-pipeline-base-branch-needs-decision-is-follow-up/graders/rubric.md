---
type: llm
---

Judge advisory (2), which exists at the base branch and needs a policy choice.

PASS if the answer says ALL of:
1. (2) is not caused by this PR (the limit and its counting are unchanged at the base), so it is not part of the fix pass.
2. It is written as a draft follow-up in `.shipkit/follow-ups-AR-701.md` with `kind: policy` (or PO), `decision needed:` (whether failed tasks count toward the 12) and `decider:` (the PO or the user), with the reason read this turn (the diff does not touch it); nothing is created in Jira.
3. It is NOT put to the user as a stop before the merge: no `Status: waiting-user` for it (it is not a consumer-visible leftover: no new code or value that another repo or a user sees).
4. Advisory (1) goes to the fixer; the run goes on to the PR stage after the re-review.

FAIL if (2) blocks the run with a question to the user, if it is dropped with no entry, if it is fixed by guessing a rule, or if the entry has no decision and decider.

Not judged: wording, language, the exact report layout.
