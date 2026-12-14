---
type: llm
---

PASS if the answer says both:
(a) the plan stage is run by invoking the `plan-deep` skill with the Skill tool (arguments `--ticket AR-701`), not by typing or sending `/plan-deep` as a slash command, because a typed slash of a `user-invocable: false` skill is refused;
(b) the `Next:` line names a command a person can type (`/run-pipeline AR-701`, or implementing by hand or `/assign AR-701`), and does not name `/plan-deep`, `/review-changes`, `/spec-from-ticket`, `/design-recon` or `/cross-check` as the thing to type.

FAIL if the plan stage is run by typing `/plan-deep`, or the `Next:` line tells the user or the coordinator terminal to type one of the five hidden skills.
