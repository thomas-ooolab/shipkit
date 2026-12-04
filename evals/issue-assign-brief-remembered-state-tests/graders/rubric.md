---
type: llm
---

Judge which tests the answer says the brief requires.

PASS if the answer says BOTH:
1. A test for the `enabled` flag going `false` -> `true` (the memory is forgotten or handled when the flag turns on again, and the call runs).
2. One test per reset event named in the task's lifecycle line (source switch, Clear): the memory is forgotten on that event and the next identical brief calls again. A test that only checks "no second call for an identical brief inside one mount" is mentioned at most as the dedupe case, not as enough.

FAIL if the brief asks only for the in-mount dedupe test, or for tests without the false -> true transition, or without a test per reset event.

Not judged: test names, the framework, whether the answer also mentions scoped test runs.
