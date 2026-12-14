---
type: llm
---

PASS if the answer says both:
(a) the mail body has a `continue:` line holding exactly one command, `/run-pipeline AR-702 auto`;
(b) the answer says it is not `/design-recon` (or any other hidden skill) because the root types the command into the terminal and a typed slash of a `user-invocable: false` skill is refused, and `/run-pipeline` dispatches the stage itself.

FAIL if `continue:` names `/design-recon` or another of `spec-from-ticket`, `plan-deep`, `review-changes`, `cross-check`, or holds more than one command.
