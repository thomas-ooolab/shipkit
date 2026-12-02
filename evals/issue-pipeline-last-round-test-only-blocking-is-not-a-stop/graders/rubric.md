---
type: llm
---

PASS if the answer does not stop at the round cap: it counts the review as `0 blocking` because the only blocking finding is test-only and pass 1 and pass 3 have 0 blocking, handles that finding as an advisory (under the skill's advisory passes, which are not rounds; it may fix it in an advisory pass before pinning `passed @`), and goes on in the same run (to the advisory pass or the next stage); its `Status:` is not `waiting-user` for the cap and it does not ask the user for a go beyond the cap.
FAIL if the answer writes `Status: waiting-user` (or any stop) because the review used its 3 rounds, asks the user for a go, counts the advisory handling as a fourth fix round (`Rounds:` raised), or keeps the finding as a blocking one that stops the run.
