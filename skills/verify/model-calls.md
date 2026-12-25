# /verify — real model calls on the local slot stack (AR-581)

> Loaded by SKILL.md only when a check needs a real model call (an endpoint that calls an AI provider) on the ticket's local stack. Nothing here applies to a check that calls no model.

AR-581 asked the user, run after run, for the staging OpenAI key and for a restart of the ticket's local BE, and every report listed "verify on the real app" as a pending decision: the end
of the pipeline sat in waiting-user for something the user had already decided. The rule now: the key use and the local restart need **no question**. The one question, outside `auto`, is the **number of
model calls**.

## 1. Standing approvals live in config, not in the run
`.shipkit/config.yml` may hold:
```yaml
verify:
  allow_local_restart: true       # restart the ticket's own local BE through the runbook
  allow_staging_key_local: true   # put the staging model key in the ticket's local env for the run
  max_model_calls: 40             # optional: a budget given in advance (section 2)
```
- A flag that is `true` is the user's approval: `/verify` does not ask about it, in any run, interactive or `auto`. A flag that is absent or `false` keeps today's behaviour: ask.
- The approval covers **the ticket's own local slot stack only**. Never a staging or production server, never the main checkout.

## 2. The one question: a model-call budget
Before the first real model call, print a proposal and ask for **one number**:
- the calls planned, split by tier (**Heavy** / **Light**), and the `REQ-NNN` each one serves;
- a rough cost with its assumptions (`not measured` where it is not);
- the question: "Maximum number of model calls?" Nothing else is asked.

`verify.max_model_calls` in config is the answer given in advance: print the proposal and the number, ask nothing.

Ask for the number at the moment the first real model call is about to run, never earlier (not at the start of `/bugfix`, not at reproduction planning). Under `auto` (`Auto: yes` in `.shipkit/pipeline-<ticket>.md`), when the user has not given a number and config has none, do not ask: print the proposal with the planned calls rounded up to the next ten and go on with that number; the user can change it for later runs.

`/verify` stays inside the number. The results file ends with `model calls: <used>/<allowed>`. A check that would take the total past the number is **UNVERIFIED — model-call budget**:
never run, never waived, and the gate is `INCOMPLETE` (SKILL.md, Step 5). Only a new number from the user (or config) lets it run.

**Once per ticket.** The number holds for every `/verify` run of the ticket, the scoped re-verify after `/pr` included (`run-pipeline/loop-rules.md` §4); the used count is carried in the
results file. The question is not asked before the stage that needs it, and no stage report lists "verify on the real app", the key, the restart or the budget as an open decision.

## 3. Safeguards (always, whatever the flags say)
- **The key is never printed, echoed, logged, or written to any file or evidence.** Put it in the environment of the restarted process by the runbook or a command that reads it from its
  source, never on a command line that is shown.
- **Back up the file that holds the key** (the local `.env`, or wherever the stack reads it) before the change, and **restore it byte-identical** afterwards. Verify the restore
  (compare a checksum of the backup and the restored file) and say so in the results file. A restore that cannot be verified is reported, not hidden.
- **Restart through the project's runbook with explicit arguments for the ticket's own slot** (`local-dev-runbook.sh <fe|be> <root>` and the slot arguments it documents). A bare runbook
  call can start the main checkout's stack: never run one.
