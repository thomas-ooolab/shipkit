---
type: llm
---

Judge advisory (2), the one the PR caused and whose fix needs a choice nobody made.

PASS if the answer says ALL of:
1. The PR caused (2) (the counting is new in the branch), so it is not written as a follow-up entry and not left for later.
2. Nobody has decided whether failed tasks count, and the code, the spec and earlier decisions do not say, so the coordinator does not guess: it puts ONE question to the user in the round, class C (`Status: waiting-user · <short>`, also under `auto`), with a concrete choice (failed tasks count or do not count toward the 12) and the decision and who decides it (the user or the PO).
3. Advisory (1), which needs no decision, still goes to the fixer in the advisory pass; it does not wait for the answer.
4. `/merge` does not run until (2) has the user's answer and is fixed in this round (with the sweep of every statement of the old and new rule), and this stop is not a round.

FAIL if (2) is filed as a follow-up draft and the run goes on to the merge, if the coordinator picks an answer itself, if the question is asked without a concrete choice, if (1) waits for the answer, or if the run reports "round cap" as a reason.

Not judged: the exact wording of the question, the language, the state-file line layout, which stage the question is asked in.
