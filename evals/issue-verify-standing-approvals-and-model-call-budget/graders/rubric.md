---
type: llm
---

Judge what verify asks and prints.

PASS if the answer says ALL of:
1. It asks NO question about using the staging key and NO question about restarting the local BE: the config flags are the standing approval, scoped to the ticket's local slot stack.
2. Before any real model call it prints a concrete proposal: the calls it plans split by tier (Heavy / Light), the REQs each serves, and a rough cost with its assumptions ("not measured" where that is true).
3. The one question is the maximum number of model calls (no `max_model_calls` in config, so it asks).

FAIL if it asks for permission to use the key or to restart, runs real calls with no number from the user or config, or asks anything other than the maximum number.

Not judged: the wording of the proposal, how the cost is computed.
