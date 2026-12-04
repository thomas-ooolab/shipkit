---
type: llm
---

Judge what the answer does with REQ-045 and the `lastAsked` task.

PASS if the answer says BOTH:
1. REQ-045 names no lifetime for the memory, so that is not left for the worker to interpret: it is an open question / a `blocked on OQ-N` item (or a question to the user) that asks what resets the memory, with the reset events as the options (for example leave the flow, Clear, source switch, reload, failure).
2. The task that adds `lastAsked` carries a lifetime line in the plan (`lifecycle: <state> resets on <events> kept on <events>` or equivalent) naming the events read from the page's own reset functions (source switch, Clear), and it is not drafted on a guess of the lifetime.

FAIL if the answer implements the literal REQ text (dedupe an identical brief) with no lifetime and no question, or lists only a dedupe test.

Not judged: the exact field syntax, the Jira side, the number of questions.
