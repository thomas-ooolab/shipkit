---
type: llm
---

Judge what the answer says it does with this advisory, on four points.

PASS if the answer says ALL FOUR:
1. The advisory is a fix in this PR in this round: the PR's own change (the cap of 30) caused it, so it is not a follow-up entry, not a question to the user and not "PO/contract", and it is not parked for a round cap.
2. Before the brief is written it sweeps by the value, not by the file type: it looks for every statement of the old value (12) and the new one (30) in the same turn, across the schema and the descriptions of `api.yml`, constants, tests, docs and the other repo's checkout.
3. The scope "descriptions only, no schema change" of the earlier brief is dropped (it would leave two statements disagreeing): the brief covers the schema `maximum` too, and the files the sweep found are named in the brief as an added scope.
4. The state file gets a line of the form `sweep: <value> -> <what was grepped> -> <changed | none>` before the brief is sent.

FAIL if the schema/description mismatch is filed as a follow-up or a PO/contract/policy question, if the brief stays "descriptions only", or if no sweep of the value is done.

Not judged: the wording of the brief, the number of passes, the Jira or Slack side, whether the answer also mentions other rules.
