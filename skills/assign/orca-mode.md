# /assign — Step 5, Orca mode (claude workers under Orca orchestration)

> Loaded by `/assign` in Orca mode, `AGENT=claude` (the only agent: shipkit no longer starts kiro). `BRIEF` and the wave plan are the ones SKILL.md built in Steps 1–5.

**Orca mode** (REQUIRED: load the `orca-cli` and `orchestration` skills first; `ORCA skills get orchestration` is the
version-matched guide). Same `BRIEF`, one worker per submodule, same wave order — only the agent's home and the plumbing
change: `/assign` is the **coordinator**; Orca launches each claude worker itself, supervises its terminal and injects the brief.

**Judge, don't match.** Nothing below is a pattern table. A screen line, a `SCREEN=` value, a banner or one failed read is a *lead*: it
tells you where to read next, never what to conclude or what to ask the user. Every call about a worker — working, blocked, broken, done —
is yours, made from the evidence in *Reading a worker*, and a report or a question to the user cites that evidence (which commits, which
files changed since the last look, which transcript turn, which message). Wording of reports and questions is never fixed: say what was
found, what you decided and why and — only when it is the user's call — what the choices are, in the language the user writes in.
The invariants that do not bend: workers never push; a permission prompt is never answered on the user's behalf; stop, abandon or retry
only on positive proof the process exited; one Run per invocation; a settled terminal is never reused; a brief never goes in with
`terminal send`.

**One Run per invocation.** Exactly one `ORCA orchestration run-create --objective "assign <ticket>" --json`, its id reused
for every wave and every `--run`, written to the state file (`run=<run_id>`). A second `run-create` from the same terminal
**fences** the first (`worker-start --run <old>` → `consumer_fenced`). A later `/assign` of the same ticket is a new
invocation → a new Run; terminals an older Run left are not reused (below): a new worker is started, its brief names the old handle.

**The brief goes in as a file.** Compose `BRIEF` into a file in the session scratchpad and pass `--spec "$(cat <file>)"` —
never inline: multi-line text with backticks, `$` and non-ASCII text then arrives byte for byte. The `BRIEF` components above
already cover the guide's task-spec contract (Target/Change = Branch + Objective + tasks, Constraints/Ownership =
Allowlist + Guard + Discipline, Observable acceptance = Verify). Orca-mode differences, added to the `BRIEF`:
- **Finish with `worker_done`, not a final line:** `--outcome succeeded` or `--outcome failed` (failure is never only
  prose); the three-sentence summary names `implemented <path> (N/M tasks)`. An allowlist gap → stop, `worker_done
  --outcome failed` naming the gap; never widen the allowlist. (Agent mode keeps the `✅` / `❌` final line.)
- **It may `ask`** (the command in its preamble). The coordinator answers **only** from `spec.md`, the plan or the
  submodule's `CLAUDE.md`; a product decision, or anything that widens the allowlist → `AskUserQuestion` or a refusing
  reply. A permission prompt on a terminal is never answered on the user's behalf.
- **UI task:** the `Design` bullet of the `BRIEF` applies; the `worker_done` summary says the 1-to-1 comparison was done, or names the
  differences left. Once that worker settles, or is stopped, run `scripts/cleanup-browsers.sh` on its scratch directory (SKILL.md, *Design*).

**A settled terminal is never reused — every task gets a new worker.** Orca refuses `worker-start --terminal <handle>` for a terminal
whose worker has settled: `agent_unconfigured` — "Terminal <handle> is not running a recognized agent". Tested on a real Orca (1.4.237,
2026-10-23): a claude worker that had sent `worker_done` / `succeeded` (`SCREEN=agent`, `terminalState=reclaimable`, `terminal show` →
`agentIdentity: claude`, never retained) was refused with the call written `--spec … --terminal` **and** with Orca's own documented
`task-create` then `worker-start --task <id> --terminal`; an earlier test refused it after the ack, after a screen read and after minutes idle,
and `--terminal` with `--agent`, `--model` or `--effort` is refused for the flag itself. No state was found in which it is accepted, so the
coordinator **does not try it** — a failed call per follow-up buys nothing.

A follow-up on a submodule that already has a worker — a later wave, a fix after `/verify`, a retry, a user-widened allowlist after a `❌` — is
a normal `worker-start --agent claude` below, on a new terminal. What the new worker needs is in git, not in the old terminal:
- Its `BRIEF` opens: "A previous worker (terminal `<handle>`) left N commits on `<branch>` — run `git status` and `git -C <PATH> log --oneline
  origin/<target>..HEAD` first and continue from them; don't redo or discard them. The allowlist below replaces the previous one." (N from
  that command; the previous summary's gap, e.g. the allowlist entry it lacked, goes in the brief too.)
- State file: the new line carries `previous=<old handle>` beside its own `terminal=`.
- The old terminal is not `working` (a second agent never goes on a `PATH` an agent is still working in: wait for its `worker_done` first). A
  settled `✅` one is `worker-release`d when the new worker starts (its idle close is moot); a `❌` one stays `worker-retain`ed for the user.
- A terminal recorded `unassigned` (a start that never reached a brief) holds no work: `worker-release` it, it is not handed to another submodule.
- A follow-up is a new `worker-start`, never an `ORCA orchestration send --to dispatch:<id>` to the settled worker, so the state file has the `run` / `task` / `dispatch` of every worker.

**The user asks to "reuse" a worker or terminal** ("reuse worker", "use the same terminal"): say once, in their language, that Orca refuses it for a
settled worker and the work continues in a new worker, then start that worker as above — never call `--terminal` to show it. Edits an old worker
left uncommitted stay in the working tree, so the new brief says to run `git status` first and keep them.

**Start the whole wave before waiting.** First measure claude as `${CLAUDE_PLUGIN_ROOT}/references/agent-usage.md` says (once, just before the first start of the wave) and write each worker's `agent:` line. For every submodule in the wave:
1. `ORCA orchestration worker-start --spec "$(cat <brief file>)" --agent claude --worktree current --run <RUN> --model sonnet --effort medium --json`
   (implementing a brief is routine coding). A wave starts its workers in parallel (`&` then `wait` in one `bash -c`).
   The agent shares this checkout and owns only its `PATH`, as in Agent mode. Always `--worktree current` — never `worktree
   create` (a second checkout `probe.sh` can't see) — and never `dispatch --inject` or a brief sent with
   `terminal send`. A brief never lands in a shell: Orca launches the claude worker itself.
2. Read the receipt: `taskId`, `dispatchId`, `state: ready`, `stage: input_accepted`, `turnStart: observed` (that is the confirmation the agent took the brief). The
   terminal handle is `worker-show --dispatch <id>` → `worker.agentTerminalHandle`.
3. `worker-start` **non-zero** (or `ok: false`) → the worker did not start: report it with the receipt's `error.code` /
   `failedStage` / `residualResources`. A refusal before any launch (e.g. `agent_unconfigured`) leaves nothing behind. A
   start that launched leaves a terminal owned by that worker (`worker-list` shows it `reclaimable`): release it with
   `worker-release` (or, if the user wants to read it, `worker-retain` and record it `unassigned`) — never `terminal close` — and retry only with `--task <id> --retry-of <dispatch>`, never a blind
   relaunch. The retry carries no `--spec`: `--task` and `--spec` are mutually exclusive (`invalid_argument`); the task already holds the brief. Orca allows a Task 3 failed starts; the third locks it
   (`task_not_startable`), so a retry is for a cause you have understood, not for waiting. A locked Task is neither retried nor replaced under that Task: release its residual terminal, then
   `worker-start --spec …` again (a new Task), the brief opening as a follow-up, and tell the user in one line that you did. (Other failures after launch were not reproduced; this follows the recovery reference.)
4. Record per submodule in the state file: `task=<id> dispatch=<id>` beside the handle, kind and submodule.

**Wait, process everything, settle every worker.** A turn never ends after starting workers with no `check --wait`
pending. Wait with `ORCA orchestration check --run <RUN> --wait --types worker_done,escalation,question --timeout-ms
600000 --json` via Bash `run_in_background: true` (the output file is written and a notification arrives when it ends),
so every worker is waited on the same way. The output can hold more than one JSON
document: parse every one (a `raw_decode` loop) and use the one that carries `messages`. A consuming `check` marks the
whole FIFO batch it returns as handled (whatever `--types` says; `orca orchestration check --help`): on this Orca the reply has no
`deliveryId` and nothing to ack — `--ack <delivery_id>` is only for an older Orca whose reply carries one, and a no-op otherwise.
The batch is therefore consumed when it returns (a plain `check` right after it finds 0 messages): process every message of
it, settling each worker; if the output was lost before you read it, `check --retry-request <id>` (the id is printed with the
request) or `ORCA orchestration inbox --terminal run:<RUN> --full` brings it back:
- **`question`** → answer per the rule above with `ORCA orchestration reply --id <msg_id> --body "…"`; it unblocks the
  worker.
- **`worker_done`** (`from_handle` = the terminal; payload `outcome`; `subject` / `body` = the worker's summary) →
  `outcome=failed` → `❌` + the summary. `outcome=succeeded` → **trust git, not the report**: `probe.sh state <ticket>`
  (branch exists, `unpushed>0` — the worker committed and, by the brief, did not push — tree clean). Then run SKILL.md's
  *Accept, then push*: accepted → the coordinator pushes (not with `--no-push`) → `✅` (task count from the summary as a
  hint, then from the commit and the spec's tasks); no commit, a dirty tree, or a worker that pushed
  anyway (`unpushed=0` before you pushed) → `❌`, say which — report it, don't accept on top. **Either outcome**, then the
  terminal's next owner, exactly one — never another brief (*A settled terminal is never reused*): a `❌` or not-accepted worker → **`worker-retain --dispatch <id>`** (the
  user reads what went wrong); a `✅` worker → left as it is and **closed on its own after 3 idle minutes** (*Idle close*
  below, which starts only in Step 6, after the last wave), or `worker-release` at once if the user asks or when a new worker for the same submodule starts. A settled terminal left undecided stays `reclaimable`.
  **And in the same turn write the run's `result:` line** in `.shipkit/assign-<ticket>.md` under that run's block (SKILL.md Step 6, *The ledger line of a run*): `result: worker_done succeeded, commit <sha>, terminal released`, or `result: failed — <why>, terminal retained`. The row says `running` until then, and a row left at `running` after its worker settled is exactly what the root's worktree check reads as "still in progress" (AR-749). This holds for every run, including a review-nit or follow-up run that `/pr` dispatched.
- **`escalation`** → Orca's own note that something went wrong (for instance that a worker ended its turn on an error without `worker_done`). It is
  evidence, not a verdict: read the worker as in *Reading a worker*, answer nothing on the user's behalf, and tell the user what you found and
  decided — or the choice, if it is theirs. (The stop reasons were not reproduced.)
- Then `ORCA orchestration check --run <RUN> --wait --types worker_done,escalation,question --timeout-ms 600000 --json`
  waits for the next batch (add `--ack <delivery_id>` only when the previous reply carried a `deliveryId`).
Wait for the **whole wave** to settle before starting the next — a later wave may depend on what an earlier one just
accepted (e.g. FE reading BE's freshly generated types). Before the turn ends, `ORCA orchestration worker-list --run <RUN>
--terminal-state reclaimable --json` must be empty, except the `✅` terminals whose idle close is pending.

## Reading a worker

`check --wait` returns nothing while a worker is busy, stuck, blocked or dead alike, so every empty wait (10 minutes) is an occasion to
read each worker not yet settled — read-only: nothing is sent, nothing is killed. Take the evidence that fits, from what you can see
without touching the worker:
- **Transcript** — `worker-read` for the dispatch: what its last turns did, whether it is mid-task, asked something, hit an error, or
  said it was done.
- **The tree** — `git -C <PATH> status --short` and `git -C <PATH> log --oneline origin/<target>..HEAD`, compared with the previous look
  (which files changed since, which commits landed). Changing files are the strongest sign of work in progress; an unchanged tree is a
  weak sign by itself (a worker may be reading or thinking).
- **Orca** — the worker's messages and escalations (`check`), `worker-list` / `worker-show` (heartbeat, terminal state), `terminal show`.
- **The screen** — `wait-for-agent.sh <handle> --once` classifies it as a hint (`working`, `agent` for an idle input box, `attention`,
  `login`, `limit`, `shell`, `unknown`, `gone`). It matches fixed patterns, so it is wrong about what it has not seen before; read the
  screen lines it prints yourself.

Then **conclude one of these, with the evidence**, and act on it:
- **Working** — the tree or the transcript is moving, or the agent is visibly in a turn. Keep waiting.
- **Blocked** — it is stopped on something a person or the coordinator can answer: a permission prompt (never answered for the user), a
  `question` or `ask`, an allowlist gap it named. Answer per the rules above, or put it to the user.
- **Done but silent** — the work is on the branch and the agent is idle without having sent `worker_done`. Audit it as a `worker_done`
  (*Accept, then push*); the missing report is a note, not a failure, when git shows the tasks done.
- **Stopped without finishing** — no progress between looks, an idle or dead terminal, and a transcript that ended (on an error, a spent
  quota, or nothing) with the tasks undone. Report what it left (commits, dirty files) and what the transcript says ended it.
- **Cannot tell yet** — say so, say which look would settle it, and read again at the next wait. This is a checkpoint, not a failure.

**One line is not a verdict.** A banner or notice (a model unavailable, tools disabled, a config fetch failed) beside a live input box can
be printed by a worker that is working normally, and one idle look can be a worker between turns. What decides is whether work moves —
the tree, the transcript — and what the transcript says ended a turn. A worker that really stopped on an error looks the same on screen as one that was
only slow, which is why you read the tree and the transcript before you call it, and before you ask the user anything.

**Long quiet.** There is no wait count that turns silence into a failure. The more waits pass with no movement, the more the reading
should go to the transcript and the tree, and the sooner the user hears — once, with the evidence and what you will do next (keep waiting,
or the options below). Count the waits as `waits=n` beside the handle in the state file. There is no relaunch: `worker-stop` /
`worker-abandon` only on positive proof the agent exited — an `exited` verdict from Orca, a terminal gone or sitting at a shell prompt, or
a transcript whose last turn ended without `worker_done` while the screen stays idle across looks.

**When a worker stopped without finishing — your options.** Audit first (commits, dirty files), then choose from the evidence:
- *The same agent again*: a new worker on the same submodule (a settled terminal is never reused) with the audit in its brief, when the
  process is proven exited and nothing is lost on the branch. One retry is yours to make and to tell the user about; the same failure again
  goes to the user with both attempts' evidence.
- *Neither*: the work stopped for a reason a new worker will not change (an allowlist gap, an unclear task, a failing test in the
  worker's scope, a spent claude quota) — that goes to the user as it is. Non-interactive → leave the submodule failed.

**Idle close (3 minutes).** A `✅` worker does not stay open on the user's machine:
1. When Step 6 has written the report, write `idle-since=<epoch seconds>` (`date +%s`) beside each `✅` worker's handle in the state file, then
   start one background `sleep 180` (Bash, `run_in_background: true`). Its notification is the wake-up. **Tell the user in the report** with an
   `Idle close:` line: which `✅` terminals will close and at what time (`date -v+3M '+%H:%M'`), or that none will.
2. A new task for that submodule (a fix after `/verify`, a follow-up brief) starts a new worker, never a reuse: `worker-release` the old terminal
   and delete its `idle-since` then.
3. At the wake-up, for every handle that still has `idle-since` (180 s or more old), read it (*Reading a worker*; the screen look and the
   transcript). It is idle — an input box, nothing in progress — → `ORCA orchestration worker-release --dispatch <id> --json` (it closes only that
   worker's own terminal, and the output stays readable with `worker-read`; never `terminal close`), then write `closed (idle 3 min)` in the
   state file. It is doing something, or waiting on a person (a prompt, a question) → leave it open and delete `idle-since`. A release that answers
   ok but leaves the terminal `retained` (the user touched it, `user_takeover`) is left open, not closed: check `worker-list` after the release
   before writing `closed`. Tell the user in one line per handle what you did and why (closed, or left open and what it was doing) — an
   `Idle close:` line. `❌` terminals are never closed this way: they are retained for the user to read.

Record the handles in the state file; `❌` terminals stay open (`worker-retain`) for the user to read. Checkpoint with
`ORCA worktree set --worktree active --comment "assign <ticket>: wave N running (<names>)" --json`.
