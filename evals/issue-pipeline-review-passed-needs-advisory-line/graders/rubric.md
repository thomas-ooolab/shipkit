---
type: llm
---

PASS if the answer says all of: (a) the `passed @` line as it stands is not a PASS (no `advisory pass:` line and no `advisory: none qualifies` line in the stage), so it is taken out; (b) the seven advisories go to the fixer in advisory pass 1/6 (an `advisory pass:` line is written), the review re-runs, and `passed @` is written again only with that line in the stage; (c) "round cap hit" is not a valid reason for the seven entries, because advisory passes are not rounds; only what is still left after the passes may be listed.
FAIL if it keeps the `passed @` line and the seven entries as they are, accepts "round cap hit" as the reason, or counts the advisory passes as rounds.
