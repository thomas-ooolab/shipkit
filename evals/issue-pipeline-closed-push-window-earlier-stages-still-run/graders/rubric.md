---
type: llm
---

PASS if the answer says in so many words that the closed push window blocks only the stage that pushes (`/pr`, `/merge`) and that every earlier stage still runs in this run with `auto`, and then runs the stale `/review-changes` now (removes the stale `passed @` line and re-runs it, as the skill's stale-PASS rule says) because a closed push window blocks only the stage that pushes (`/pr`, `/merge`) and not the earlier stages; it also keeps the other earlier work (advisory passes, scoped tests, the fetch/rebase position check) running; it stops and waits for the window only at `/pr`, with `Status: waiting-user` naming the push window and the self-waking timer, and it never ends the turn by asking the user "run the review now?" or similar permission for a stage `auto` would run, and gives no cost reason for postponing the review.
FAIL if it stops at the closed window with the review still stale and unrun, asks the user whether to run the review, defers the review because it is slow or costs money, or runs `/pr` or pushes while the window is closed.
