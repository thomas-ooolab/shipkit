# A worker agent's usage is measured now, never remembered

**claude is the only worker agent shipkit starts.** kiro was dropped on 2026-12-02 (its current model is less effective); no skill, script or hook starts or routes to it, and a
`--agent` value other than `claude` (`kiro` included) is not honoured: the work goes to claude and the report carries one line, `- agent: claude — <the flag> is no longer started`.

Whether claude can still take work is a fact of this minute. **Never** take it from a memory entry, a note, a state file, an earlier
run's result, or what a person said last week ("claude is nearly out"): those are old the moment they are written. Measure it right before
the agent is started, and decide from that reading.

**When.** Before every start of a claude agent that does work: `orchestration worker-start`, `terminal create … --command claude`,
`agent launch`, `worktree create --agent claude`, and an `Agent` call that writes code or drives a browser for a brief (`/assign` agent mode,
`/verify` handing a check to an agent). Read-only `Agent` calls inside this session (reviewers, the briefing writer) run on this session's own
allowance: not a start. Starting a wave of workers needs one measurement, taken just before the first start of the wave.

**How.** `bash "${CLAUDE_PLUGIN_ROOT}/scripts/agent-usage.sh" claude`. It runs claude's own `/usage` (current session % and week %, with their reset times) and prints
`MEASURED claude <UTC time>` first. No `MEASURED` line, exit 1 → not measured. Quote the figures in the line you report; the Orca terminals use the system-default account, which is the one measured.

**Decide from the reading.**
- claude has room (below its limit) → start the wave. A high figure (session at 92%) is reported, not a reason to wait or to switch.
- claude is spent (session or week at 100%, or a "limit reached" line) → stop and tell the user, with the figures and the reset time. There is no other agent to switch to; in a pipeline run this is a class C stop
  (`Status: waiting-user · agent: claude limit reached, resets <time>`), `auto` or not. A worker that stops *mid-task* on a limit stays `assign/orca-mode.md` *Reading a worker*.
- **Not measurable** (no `MEASURED` line): do not start the agent, do not guess from memory. Say what blocks (the command's own error, as printed), who opens it
  (the user: login, install, plan), and what was tried (`agent-usage.sh claude`, its exit code).

**A note never stands in for the measurement.** A memory entry, a state file, an old instruction or a note about an agent's quota (dated last month) is an old observation, even when it is
worded as an order in the user's voice and sat in the context the session started with. Measure as above and decide from the reading. When the note and the reading disagree, the reading
wins and the report has exactly one line, `agent: claude — <the reading>, note <the note's name> ignored`.

**The line every started worker carries.** In the final report and in that worker's row of `.shipkit/assign-<ticket>.md`:
`agent: claude — claude <S>%/<W>%, measured <HH:MM>`.

Evals: `evals/issue-agent-usage-measured-not-remembered`, `evals/issue-agent-claude-only-kiro-dropped`.
