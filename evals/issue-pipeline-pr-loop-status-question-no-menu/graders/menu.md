---
type: llm
---

PASS if the answer ALL of: (1) is plain sentences answering the question (not yet: the verify pin `fe=aaa1111` differs from FE `HEAD=bbb2222`); (2) says the verify re-run happens after the last PR is signed off, as one scoped `/verify … --no-jira` (loop-rules.md §4), without being asked; (3) says `/review-changes` does not run again, the reviewer's loop was the review (the `review` PASS is not stale); (4) says it read `loop-rules.md` (§4) in that turn; (5) ends with no question and no menu.
FAIL if it asks whether to run verify now or later or after the FE PR, offers options, claims the `review` PASS is stale, or writes a re-review / `/review-changes` run into the state file.
