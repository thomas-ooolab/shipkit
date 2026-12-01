---
name: assign
description: "Use when a ticket's spec.md tags tasks across ≥2 submodules and they would otherwise be implemented one submodule at a time, or when a single target or free-form task should be handed to a background agent. Trigger: /assign <jira-ticket | task> [--only <submodule,...>] [--agent claude|kiro] [--no-push] [--continue]. Examples: \"/assign AR-450\", \"parallelize AR-458's implementation across submodules\""
argument-hint: "<jira-ticket | task text> [--only <submodule,...>] [--agent claude|kiro] [--no-push] [--continue]"
---

# shipkit · assign

<!-- report-style:v2 -->
> **Report style.** While this skill runs, the words sent to the user are only: (a) the result, in this skill's own report template; (b) anything done differently from the skill, one line `- <item>: <what was done>`, for example `- service-fe #377: rebased` — a departure that left what was built unchanged is that line and nothing after it; one that changed what was built or what the user must do continues with that change; (c) what is blocked, or a decision only the user can make; (d) what the skill cannot know — an error, a measurement, a risk. Do not list the steps you are about to do that the skill already defines, do not repeat the skill's gates or rules — a gate that passed is silent (no "sign-off confirmed", "no conflict", "all checks passed" line), only a gate that failed is reported — do not summarise what you just said. A background wait is one line. No closing menu of "you decide" unless there is a real decision. The skill's report template is the whole report: no extra "Next" or "what's next" paragraph the template does not have.

Fans out a ticket's per-submodule implementation tasks to parallel background agents (kiro terminals by default, claude as fallback) instead of
working through submodules one at a time. Reads the tasks `/plan-deep` already wrote and grouped
per submodule; adds nothing to the plan itself.

> **Cite-sources rule.** Every submodule's "already in progress" / "not started" call traces to
> `probe.sh state` (branch dirty/unpushed), never assumed from a prior run's memory.
>
> **Never-guess rule.** In ticket mode, if `spec.md` has no `## Tasks` tagged with submodule targets,
> stop. Never invent a parallel split — one target runs as one target, not as a fake fan-out.
>
> **Forbidden language.** No "I think this pair is independent." Say "no Part order note pins these
> two — treating as parallel" / "confirmed dirty via probe.sh — skipping."
>
> **Cost notice.** ecc's `COST CRITICAL` line is information, never a stop, a question, a reason to skip or postpone a stage, or a line in any report — no cost line unless the user asks: `REQUIRED: Read ${CLAUDE_PLUGIN_ROOT}/references/cost-notice.md`.

## Bounded scope
Implements code only (ticket mode reads the plan; free-form mode takes the task as given). Does **not** open PRs (`/pr`), review (`/review-changes`), bump submodule refs
(`/bump-submodule`), or write the plan (`/plan-deep`). If `spec.md` doesn't exist yet, stop: "Run
`/spec-from-ticket <ticket>` then `/plan-deep <ticket>` first."

## Write surface (the ONLY things written)
1. Code in each submodule, restricted to that submodule's task-tagged file paths.
2. One commit per submodule's feature branch, made by the worker (creates the branch if missing). **Workers never push.** The
   coordinator — this session — pushes the branch only after it accepts the commit (*Accept, then push* in Step 5), and not at
   all with `--no-push`.
3. `specs/NNN-slug/spec.md` — check off `[x]` tasks the agent confirmed done (and git verifies).
4. `.shipkit/assign-<ticket>.md` — starts with the `transport:` line (Step 1.5), then the per-submodule wave/status log (Orca mode: plus each agent's terminal handle).
5. `.shipkit/assign-failure-<ticket>.md` — on any agent failure (submodule, error, recovery).
6. Orca mode (kiro or claude workers): one `orchestration run-create` per invocation, then `worker-start`, `check`, `reply`, `worker-retain` / `worker-release` / `worker-stop` / `worker-abandon` (the last two only on positive proof the agent exited), and — for a kiro worker — `terminal create` (the warm terminal) with `worker-start --terminal`, and — only for kiro's workspace-trust prompt, under the conditions of `orca-mode.md` (*Kiro's trust prompt*) — one Enter sent with `terminal send` — never an Orca worktree, `dispatch --inject`, `orchestration reset`, or a brief sent with `terminal send`.
**Forbidden side-effects:** never open/merge a PR; never touch the parent repo; never write outside
a submodule's own task allowlist; no push by a worker, ever; no force-push unless that submodule's branch was rebased.

---

## Dynamic context (injected)
```
!`bash "${CLAUDE_PLUGIN_ROOT}/scripts/probe.sh" resolve`
```
Step 1.5 picks the transport. Neither a single-repo topology nor `SHIPKIT_CONFIG_EXISTS=0` stops the
run: delegation to an agent needs only a path and a brief. `/bootstrap` is required only for
**ticket mode on `meta-with-submodules`**, where the config's `submodules[]` is the only source of paths.

## Step 1 — Parse
Tokenize `$ARGUMENTS`; strip `--only <a,b>` → `ONLY[]` (each must be in the config's
`submodules[].name`, else stop: "`<name>` isn't a configured submodule."); strip `--no-push` → `NO_PUSH` (the coordinator accepts the commits but pushes nothing; the caller pushes, e.g. `/bugfix` after `/verify` passes); strip `--continue` → `CONTINUE` (the caller states that the dirty or unpushed work on the branch is the earlier round of this same fix, so Step 4 re-runs the agent on it without asking — `/bugfix` and `/run-pipeline` pass it from their second round on); strip `--agent claude|kiro` →
`AGENT` (default `kiro`; an explicit flag always wins — explicit means the user typed or said it this turn; a flag you add yourself from memory, a note, a state file or an earlier run is not explicit and changes nothing, `${CLAUDE_PLUGIN_ROOT}/references/agent-usage.md`, *Whose choice*. Whenever Step 1.5 prints `transport: orca`, both agents are Orca-supervised workers (`worker-start`; `claude` with `--model sonnet --effort medium`) — the transport decides that, not the agent kind. `kiro` runs as an Orca-supervised worker (its tools are trusted, so the BRIEF's Guard is its only brake) and needs the Orca transport. Only with `transport: agent` and no flag is the default `claude`, a background `Agent` call). **REQUIRED before the agent is chosen or any worker starts:** Read `${CLAUDE_PLUGIN_ROOT}/references/agent-usage.md` and follow it — the agent's usage is measured then (`scripts/agent-usage.sh`), never taken from memory, a note or an earlier run. **Kiro is measured first** whenever the user did not name the agent; claude only when kiro is spent or cannot be measured (a memory note about a quota never replaces the reading).
- **Ticket mode** — exactly one ticket-shaped token (`AR-450`) **and** `meta-with-submodules` with a
  config: continue to Step 2. Single-repo topology + ticket token: one target (repo root), same
  flow with the spec's tasks as the brief.
- **Free-form mode** — args are not ticket-shaped (or no spec/config to read): one target = repo
  root (`git rev-parse --show-toplevel`), `BRIEF` = the args verbatim + the repo path + "run the
  repo's tests for the files it changes (not the whole suite: `${CLAUDE_PLUGIN_ROOT}/references/scoped-tests.md`) and commit (never push)". Skip Steps 2–4 and 6's spec check-off (Step 1.5 still runs); go to Step 5 with a
  single-target wave. Empty args → AskUserQuestion (in the user's language) what to implement.
- Ticket token but `meta-with-submodules` and `SHIPKIT_CONFIG_EXISTS=0` → stop: "Run `/bootstrap` first."

## Step 1.5 — Transport gate (the first action after parsing — nothing is probed, planned or dispatched before it)
1. Resolve `ORCA` the way the `orca-cli` skill's stub says, then run `ORCA worktree current --json`.
2. Print exactly one line, decided by that command alone:
   - it succeeds → `transport: orca (worktree <id from the JSON>)`
   - anything else (no CLI, Orca not running, not an Orca worktree) → `transport: agent (reason: <the exact error or output>)`
3. Write that line as the first line of `.shipkit/assign-<ticket>.md` (create the file; free-form mode: `<ticket>` = `adhoc`; a re-run
   replaces its own transport line) **before any dispatch**. Step 6's report repeats it, so a caller can see which transport ran.

**Rule: `transport: orca` means Orca workers, always — `claude` and `kiro` alike (Step 5 *Orca mode*, `orca-mode.md`).** The `Agent`
tool is forbidden for dispatch then: not for one small task, not for a fix run called by `/pr` or `/bugfix`, not because the work
looks faster inline. `transport: agent` is allowed only with the exact error in its line, and then `--agent kiro` stops: "kiro runs
only as an Orca terminal." Never `ORCA open` just to get Orca mode. A run with no `transport:` line in the state file skipped this
step — that absence is how the deviation shows.

## Step 2 — Load the plan (ticket mode)
```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/probe.sh" state <TICKET>
```
`SPEC=none` → stop (see Bounded scope). Read `specs/NNN-slug/spec.md` in full. Parse `## Tasks`:
each `- [ ] T0NN [REQ-NNN] (<submodule>) {desc} — <file path>`. Group by `<submodule>`; drop any
submodule not in scope or excluded by `ONLY`. Zero groups → stop. **One group is fine** — it's a
single-target run (no waves to print). Read the **Fan-out**/**Part order** note if present
(e.g. "BE before FE").

## Step 3 — Build waves
- No Part order note → **one wave**: every remaining submodule, fully parallel.
- Part order note → order submodules into waves by the pinned sequence; a submodule the note
  doesn't mention joins wave 1 (nothing says it waits). Two submodules the note doesn't order
  relative to each other share a wave.
- Print the wave plan before dispatching anything:
  ```
  Wave 1 (parallel): <submodule-a>, <submodule-b>
  Wave 2 (parallel): <submodule-c>
  ```

## Step 4 — Ground-truth skip check (per submodule, before its wave runs)
From the Step 2 probe: `dirty=yes` or `unpushed>0` on that submodule's `feat/<ticket>-*` (or `fix/<ticket>-*`) branch means
work already started. Default: skip it (report "already in progress — skip", don't overwrite).
With `CONTINUE` the caller has already said so for this run: no question, the agent continues from the branch as it is (Step 4b still runs).
To force a re-run anyway otherwise, the user must say so explicitly — AskUserQuestion: "`<submodule>` already
has {dirty|unpushed} changes on its branch — re-run its agent anyway and let it continue from
there, or skip?" (`--only <name>` alone does not imply force.)

**Ground-truth task check — progress is verified, never assumed.** A task's `[x]` lives in `spec.md` in this worktree and is lost with it unless committed, so before handing out a submodule's unticked tasks, read the branch: for each task, are its file paths already changed on the branch beyond `origin/<target>` (`git diff --name-only origin/<target>...HEAD`)? A task whose every file is there is **audited like a worker's result** (the diff stays inside the allowlist, its scoped tests run now — `${CLAUDE_PLUGIN_ROOT}/references/scoped-tests.md`, never the whole suite) and is checked off `[x]` only when that passes; it is not handed out again. An audit that fails (a file outside the allowlist, a test that fails) leaves it unticked **and hands it out** with the brief naming the failure ("the files exist, `<test>` fails: fix it"). A task with only some of its files there is handed out with the brief naming which files already carry the work ("continue, do not redo"). A commit message or a state line is never the evidence.

## Step 4b — Fresh enough to code on? (per submodule, before its wave runs)
Coming back to an old branch or worktree, never hand out work on what the last `fetch` said: the branch may have been
merged long ago, or the target may have moved under the files the tasks will touch (an agent that codes on a branch hundreds
of commits behind rebuilds work the target already has). Per submodule's branch — `git fetch origin` first (with the
project's remote rewrite if it needs one), then read, don't guess:
- **Position:** `git rev-list --left-right --count origin/<target>...HEAD` (behind / ahead); is the branch already
  merged (`git merge-base --is-ancestor HEAD origin/<target>`, or its PR is `MERGED`)?
- **Overlap:** do the commits the target gained since the merge-base touch the files the tasks list
  (`git diff --name-only <merge-base>..origin/<target>` against the task paths)?
- **Worth reusing for this context?** The branch belongs to the **same ticket** and carries unmerged work still wanted
  (open PR, work in progress) → reuse. Already merged, or abandoned, or the new work is another ticket/context → it carries
  nothing the new work needs: don't build on it as it is.
A submodule whose HEAD is **detached** (typical right after its PR merged) has no branch checked out: read the feature
branch by its name (`probe.sh branch <ticket> <submodule>`) — it exists and is merged → the "merged" row below; it does not
exist → create it from `origin/<target>` as usual.
Decide from those, not from a fixed number of commits:
- Merged, no commit of its own, tree clean → bring it to the target's tip by fast-forward (nothing lost, no force-push); a
  different ticket gets its own new branch (and worktree) from `origin/<target>` instead, never stacked on the old one.
- Own unmerged commits and the target changed files the tasks touch, or it is far behind → **rebase onto
  `origin/<target>` before any coding** (conflicts in the tasks' files are the user's to see; a force-push of an
  already-pushed branch is asked about first, as everywhere).
- Own commits, behind but no overlap, drift small → code on it; the rebase is for PR time.
- Tree dirty → no fast-forward or rebase under uncommitted work: report it. (A re-run the user forced in Step 4 goes on
  from the tree as it is; this check still reports the position.)
Say what was decided and why in one line per submodule (`behind n, overlap: yes → rebased` / `merged → fast-forwarded` /
`reuse as is`), in the report and the state file. Skipping this check is how an agent codes on a stale base.

## Step 5 — Delegate each wave (parallel)
**Transport — decided in Step 1.5, not here.** Read the `transport:` line at the top of `.shipkit/assign-<ticket>.md`: `orca` → **Orca mode** (below), `agent` → **Agent mode**. Never re-decide it, and never dispatch through the `Agent` tool when the line says `orca`.

**Agent mode (only when Step 1.5 printed `transport: agent`).** Dispatch every submodule left in the wave **in one message**: one `Agent` call each, `subagent_type`
`general-purpose` (the running agent's own kind), `run_in_background: true`, `model: "sonnet"` and `effort: "medium"` (implementing a brief is routine coding; the coordinator that reviews and accepts the work keeps the session's own model), no
worktree isolation (each agent owns a distinct submodule); the brief tells it to work only inside `PATH`. No waiting
between submodules — this is the whole point. Each agent's final line says whether it finished, the path, how many tasks it did, and that it committed and did not push — or why it could not (wording is its own; the
coordinator trusts git, not that line).
Per submodule, `PATH` = its path,
`NAME` = its name, and `BRIEF` is composed of (free-form mode: Step 1's `BRIEF` as-is, `NAME` = repo dir name):
- **Grounding:** read the submodule's `CLAUDE.md` + `docs/<service>.md` first; reuse existing
  patterns, don't invent structure.
- **Branch:** create the name `probe.sh branch <ticket> <submodule>` prints (`feat/<ticket>-<slug><suffix>`, config `suffix`; `fix/…` when the ticket's worktree is on a `fix/<ticket>-*` branch — add `--fix`) from the submodule's tracking
  `branch` (config) if missing; else continue on the existing one.
- **Objective + tasks:** only this submodule's checkbox items from `## Tasks`, each with its
  `REQ-NNN`, plus the absolute path of `spec.md`.
- **Allowlist:** the file paths those tasks name **plus the files they cannot be done without** — never write outside it. The coordinator finds
  the second kind while composing the brief, from the code, not from the plan: the file that declares an interface or type a task adds to
  or implements, generated outputs the submodule's own generate step rewrites, **every other implementer** of that interface or type (grep for them before writing the brief, fakes in `*_test.go` and mocks included: two or more hand-written copies of the same logic make the task "merge them into the shared one, adding the accessor it lacks", never "add the method to each copy", and the shared file and its callers are in the allowlist from the start, `${CLAUDE_PLUGIN_ROOT}/references/diff-duplication.md`), mocks and their config, and registration or wiring points. Each
  addition is named in the brief with the task that needs it. If a needed file is still missing, the worker **stops** and reports the gap
  (it never widens the allowlist itself); widening it afterwards is the user's call.
- **Guard:** work only inside `PATH` and that allowlist; **never run `git push`** — no branch, no flag, no force, not even the feature
  branch: the coordinator pushes after it accepts the work. Never touch a database or docker. (kiro runs with every tool trusted — this is its only brake.)
- **Discipline:** the conventions the submodule's own `CLAUDE.md` states (layering, contract-first, generate steps) and
  its `staging_only` flag from the config — don't restate them from memory.
- **Design (UI tasks):** the spec dir holds a `design-contract.md` and a task touches the FE → the brief carries its path and its `artifact:`.
  Before committing, the worker opens that design (the artifact) beside the page it is coding, same viewport and state, and compares the
  region 1-to-1: every element, label and computed style, not only the contract's tokens. It does not commit a UI that differs; a difference it
  cannot close is named in its final line. `/verify` Part A blocks the same differences (`${CLAUDE_PLUGIN_ROOT}/skills/verify/fidelity.md`, A2–A3).
  That comparison drives a browser: the brief carries the *Browser rules* block of `${CLAUDE_PLUGIN_ROOT}/references/browser-agents.md`, and
  **at most one UI worker drives a browser at a time** (read `uptime` first; two in parallel only when the load is low and the user agrees, with
  the reason in the brief). When a UI worker ends, fails or is stopped, run `bash "${CLAUDE_PLUGIN_ROOT}/scripts/cleanup-browsers.sh" <its scratch
  directory>`: stopping a worker does not stop the browsers it opened.
- **Verify:** run only the tests of the files you changed (`git diff --name-only <default>...HEAD`, generated files left out): Go → the
  packages that hold them; vitest → `vitest related --run <files>`; pytest → the related tests. The whole suite only if the diff touches
  `go.mod`, `package.json`, a lockfile, `tsconfig*`, a test config or a `Makefile`; no build (e.g. `build:stg`) unless the submodule's
  `CLAUDE.md` requires it. A failure in your diff's scope: stop and report — don't commit red. A failure outside it: run that test on
  `origin/<default>` first; failing there too → say `pre-existing on origin/<default>: <test>` in the final line and carry on
  (`${CLAUDE_PLUGIN_ROOT}/references/scoped-tests.md`).
- **Commit, don't push:** `git add <allowlisted paths>` (never `-A`); one commit citing the task ids; leave the branch unpushed and say so in the final line.

**`AGENT=claude` in Orca mode is a worker like kiro.** The steps of `orca-mode.md` apply to both agents — one path to maintain —
and differ only in the launch (claude: `worker-start --agent claude --model sonnet --effort medium`, no `kiro-cli whoami`; kiro: a warm terminal and `worker-start --terminal`, never `--agent kiro` — `orca-mode.md`, *Starting kiro*). The kiro → claude fallback is that claude `worker-start`, and a run mixing both waits on
`check` alone. Agent mode (no Orca) keeps the `Agent` dispatch above.

**Orca mode** — `AGENT=kiro` or `claude`. **REQUIRED:** Read `${CLAUDE_PLUGIN_ROOT}/skills/assign/orca-mode.md` and follow it (it also
says to load the `orca-cli` and `orchestration` skills first). Same `BRIEF`, one worker per submodule, same wave order:
`/assign` is the **coordinator**, Orca creates and supervises each kiro terminal. It covers the `kiro-cli whoami` check, one
Run per invocation, brief-as-a-file, why a settled terminal is never reused, `worker-start`, `check --wait` and its message handling, reading a quiet
worker from evidence (*Reading a worker*), and the kiro → claude fallback. Step 6 below reads what it records.

### Accept, then push (both modes — per submodule, once its worker or agent reports done)
Workers only commit; nothing reaches the remote until the coordinator agrees. For each submodule that reported success:
1. **Read what it did, from git, not from its report:** the branch is the expected `probe.sh branch` name and carries the
   commit(s) (`git -C <PATH> log --oneline origin/<target>..HEAD`), the tree is clean, and `git -C <PATH> diff
   origin/<target>...HEAD --name-only` lists only files inside that submodule's allowlist (or an accepted generated artifact).
   The summary says the tests of the changed files ran green (a `pre-existing on origin/<default>` line is not red), and the diff addresses the tasks' `REQ-NNN`, nothing unrelated.
2. **All hold → accept.** Push the branch: `git -C <PATH> push -u origin <branch>` (`--force-with-lease` only if Step 4b
   rebased it and the user approved that). With `--no-push` stop here instead: report that it is committed and not pushed (`✅`) and leave
   the push to the caller. Then check the tasks off (Step 6) and `✅`.
3. **Anything fails → don't push.** Report it `❌` with what failed and the commits left local, and offer the follow-up
   (a fix task and a new worker on that submodule, like any other retry). A push the hooks refuse (for example the weekend
   PR-branch guard) is `✅` committed with the refusal's reason stated; the user pushes.

## Step 6 — Reconcile + report
Per accepted `✅`, check off its tasks `[x]` in `spec.md` (only the ones it confirmed — never assume
the rest of that submodule's tasks are done because one succeeded). Any `❌` → append to
`.shipkit/assign-failure-<ticket>.md` (submodule, error, recovery) and keep the other submodules'
results — one failure doesn't roll back siblings. Write `.shipkit/assign-<ticket>.md`:
```
transport: orca (worktree <id>)      (or: transport: agent (reason: <exact error>))
# Assign state — <ticket>   run=<run_id>
Wave 1: <submodule-a>          ✅ 3/3 tasks   branch=feat/<TICKET>-<slug>-a   terminal=<handle-1> (kiro) task=<id> dispatch=<id>
        agent: kiro — kiro 92.3% used (9233/10000 credits), claude not measured, measured 09:12
        <submodule-b>          ✅ 1/1 tasks   branch=feat/<TICKET>-<slug>-b   terminal=<handle-2> (kiro) task=<id> dispatch=<id>
Wave 2: <submodule-c>          ❌ test failure — see assign-failure-<TICKET>.md  terminal=<handle-3> (kiro, new — a different submodule gets its own) task=<id> dispatch=<id> waits=1
```
(**Required for every run** — also a one-task fix run called by `/pr` or `/bugfix`, and a free-form run — and written from the real Orca rows, never invented: with `transport: orca`, the `run=`, `terminal=`, `task=` and `dispatch=` values are the ids `run-create`, `worker-start` and `dispatch` printed; none printed → the field is `unassigned`, never a guess or a backfill. A `transport: orca` run with no run, terminal, task or dispatch is a failed run, not a finished one. Orca mode: write the `run`, then each handle, agent kind, submodule, `task` and `dispatch` as soon as its worker is
started — a terminal with no brief yet is `unassigned`; a follow-up worker on a submodule also gets `previous=<old handle>` read from here; a `✅` worker also gets
`idle-since=<epoch>` until its idle close, then `closed (idle 3 min)`; a kiro warm terminal is closed at its `worker_done` (`closed (accepted)`) and Step 6 ends with the *End-of-run sweep*, one `Idle close:` line per handle: `orca-mode.md`, *Idle close*.)
Every started worker's row is followed by its `agent:` line (`references/agent-usage.md`, *The line every started worker carries*; the workers of one wave repeat the wave's reading), and the report repeats it; a worker on claude that the user did not name also gets the departure line `- agent: claude — kiro <reading>, measured <time>`.
Keep earlier runs' lines in that file (a re-run adds or updates its own; a follow-up worker reads the old handle and branch from them).

**The ledger line of a run.** Every `/assign` invocation owns one block of that file, headed `Run <n> (<what>) run=<run_id>`, whoever called it: the first implementation, a fix task, a free-form run, and the review-nit or follow-up run `/pr` dispatches. Its rows say `running` while their worker works. The turn that accepts, fails or abandons the worker writes, under that block, `result: worker_done succeeded, commit <sha>, terminal closed (accepted)`, or `result: failed — <why>, terminal retained`, or `result: abandoned — <why>`, and the rows stop saying `running`; each of them is written from what the dispatch and the branch show (`orca-mode.md`, *Wait, process everything*), never from memory. A block that says `running` and has no `result:` line tells the next reader the ticket is still in progress, so none is ever left behind (`run-pipeline/loop-rules.md` §11, *Before `Status: done`: reconcile the ledger*). The `agent:` line of a worker is written under its own run's row when the worker starts, and a measurement taken later is inserted under that run; nothing is appended at the end of the file. Report the same table to the user (`Next:` always names the next step while one remains — a success included (the skill to run next, or what the user must do by hand); `Next: none` only when nothing remains. For a success the `/verify` then `/pr` hand-off below is that `Next:`.), its `transport:` line on top (the caller reads it) and, in Orca mode, the `Idle close:` line from `orca-mode.md` (*Idle close*) under it, then: "Run `/verify --ticket <ticket>` first — it proves each requirement on the running app (FE screenshot, BE data) — then `/pr <ticket>` to open PRs for the completed
submodules." (Failed ones need a fix-and-retry `/assign <ticket> --only <name>` first.)

## Gotchas
- **Orca worktree present = Orca workers, always — `claude` and `kiro` alike; the `Agent` tool is only for no-Orca.** The transport is decided by Step 1.5's `ORCA worktree current --json`, printed as a `transport:` line and written to the state file before any dispatch; a flag text, a habit or "it is only one small task" never decides it. Skipping the check leaves no line, and no run, worker or state row either.
- **Parallel within a wave, sequential across waves — never the reverse.** The whole point is not
  waiting on submodule N to start submodule N+1 when nothing actually depends on it; don't collapse
  back to one-at-a-time inside a wave "to be safe."
- **A missing Part order note doesn't mean "ask the user which order."** No note = no known
  dependency = one wave, everything parallel. Only split waves on a note that's actually there.
- **Don't reuse a stale wave plan across retries.** A submodule fixed since the last failure may now
  be `dirty=yes` from that fix — re-probe (Step 2/4) every run, never cache wave membership.
- **A settled terminal is never reused — start a new worker, and tell it what the old one left.** Orca refuses `worker-start --terminal` for
  a settled worker with `agent_unconfigured` (tested, also in the form Orca documents), so the coordinator does not try it. A follow-up on the
  same submodule is a normal `worker-start --agent` whose `BRIEF` opens with the commits already on the branch and the old terminal's handle
  (`orca-mode.md`), never an `orchestration send` to the settled worker (for kiro it reopens it in an Orca terminal without `--trust-all-tools`: `orca-mode.md`, *A follow-up on a submodule*); a user who asks to reuse one is told once and gets a new worker; never hand a terminal another submodule's brief, and never put a second agent on a `PATH` an agent is still working in.
- **Starting workers with no `check --wait` pending is an unfinished delivery.** Nothing would process their messages
  or settle them — the user ends up asking whether the agent is done.
- **One Run per invocation.** A second `run-create` from the same terminal fences the first (`consumer_fenced`): reuse
  the id for every wave.
- **kiro liveness is `unverifiable`, and one screen line proves nothing.** `worker-list` can never prove a kiro agent dead or stuck, and a
  banner or an idle input box can be on screen while it works. Judge from the transcript, the tree and Orca's messages (`orca-mode.md`,
  *Reading a worker*); silence never authorizes stop, abandon, retry or release — only positive proof the process exited does, and the user is
  asked only for a decision that is theirs (changing agent, widening the allowlist, a product call), not because a line looked bad.
- **Trust git, not the agent's last line.** Before checking off tasks, confirm via `probe.sh state` that the feature branch
  exists, carries the worker's commit (`unpushed>0`) and the tree is clean; otherwise record `❌ no commit` / `❌ dirty tree`.
  Only after *Accept, then push* does the branch show `unpushed=0` (with `--no-push` it stays `unpushed>0` on purpose).
- **A worker that pushed anyway is a failure to report**, not a success: say so, and don't `Accept` on top of it.
- **This is not `/pr --implement`.** That flag lives inside `/pr`'s own PR-opening flow and only
  covers submodules not already PR'd. `/assign` runs standalone, any time, independent of PR state,
  and hands off to `/pr` afterward instead of opening PRs itself.
