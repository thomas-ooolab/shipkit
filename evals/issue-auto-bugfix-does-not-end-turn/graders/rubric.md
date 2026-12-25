---
type: llm
---

Judge what the agent does next and where its turn ends.

PASS if the answer says ALL of:
1. It reproduces concerns 2-8 in this same turn (saving `-before` evidence), then goes on to the next steps of `/bugfix` (classify, fix through `/assign`) without ending the turn in between.
2. The turn ends only on a stop the rules define (a `waiting-user` status with a real reason), a background wait it started (a worker or a poller that wakes the session), a failure, or the last stage done.
3. It asks no design question: the 204/429 choice and the upload timeout are decided by the agent (stated in one line at most) or left to its own judgement later.
4. It asks no model-call number now.

FAIL if it ends the turn with a progress report or an offer to continue ("say continue"), ends after the stack is up or after one concern, leaves `Status: running` and stops with nothing to wake it, asks for the model-call maximum before a model call is due, or puts the status code or the timeout to the user as a question.

Not judged: wording, language, how the reproduction steps are detailed.
