---
name: troubleshoot
description: "Use when a shipkit skill fell short in this session (asked the user something it could have read, stopped where it should have gone on, routed to the wrong skill, dispatched a stage wrong, drew a wrong conclusion, contradicted one of its own rules) and the plugin itself must be fixed, not just this run. Reads the session, traces the cause in the plugin's files and mails a fix brief to the Orca terminal that works on the shipkit repo. Trigger: /troubleshoot [<what went wrong>]"
argument-hint: "[<what went wrong, in your words>]"
---

# shipkit · troubleshoot

<!-- report-style:v2 -->
> **Report style.** While this skill runs, the words sent to the user are only: (a) the result, in this skill's own report template; (b) anything done differently from the skill, one line `- <item>: <what was done>`, for example `- service-fe #377: rebased` — a departure that left what was built unchanged is that line and nothing after it; one that changed what was built or what the user must do continues with that change; (c) what is blocked, or a decision only the user can make; (d) what the skill cannot know — an error, a measurement, a risk. Do not list the steps you are about to do that the skill already defines, do not repeat the skill's gates or rules — a gate that passed is silent (no "sign-off confirmed", "no conflict", "all checks passed" line), only a gate that failed is reported — do not summarise what you just said. A background wait is one line. No closing menu of "you decide" unless there is a real decision. The skill's report template is the whole report: no extra "Next" or "what's next" paragraph the template does not have.

The user calls this right after shipkit did something wrong, **and will not answer another question**. This skill finds why in the plugin's own files, writes one brief that a session in the shipkit repo can act on without seeing this one, and mails it to that session's Orca terminal. No GitHub issue: the receiving session makes the fix. `ORCA` below is `$ORCA_CLI_COMMAND` when set, else `orca`. This skill reads no `.shipkit/config.yml`, so it needs no `/bootstrap` first and runs in any project.

## Hard rules

1. **Never ask the user.** Missing fact → read it (this session, the transcript, `.shipkit/` state files, the plugin's files). Still ambiguous → take the likeliest reading and say so in the brief.
2. **The plugin is on this machine: read it.** Never write "not checked" about a plugin file; `references/answer-with-evidence.md` governs the report.
3. **Read-only here.** This session edits no plugin file and no project file and posts nothing to Jira or Slack. Its only writes are the brief (one temp file in the session scratchpad) and the one mail or worker start of Step 4.
4. **Mail, never type.** The terminal gets the brief with `ORCA orchestration send`; never `terminal send`, never a poll or wait for the fix (Orca wakes the receiver, and wakes this session when a worker it started reports).
5. **The brief holds structure, not secrets.** No token, cookie, password or personal data; examples use placeholders (`service-be`, `<ticket>`), as the plugin's own rules require.

## Step 1 — What happened

Sources in order: the user's words (`$ARGUMENTS`), this session (the request, the shipkit skills loaded, the commands run, each question the agent put to the user), and when the session was compacted or is short, the newest `.jsonl` under `${CLAUDE_CONFIG_DIR:-$HOME/.claude}/projects/<this project>/`. Write down: the original request verbatim; what the user expected shipkit to do unasked; what it did, with every question it sent back; the one-sentence gap between the two. Classify the symptom (several may apply): (a) asked what a read could answer; (b) wrong skill, or the needed skill not loaded; (c) stopped at a gate it should have passed, or passed one it should have stopped at; (d) wrong conclusion from state it misread; (e) two rules contradict; (f) hook or script error; (g) a stage dispatched or a `Next:` line wrong; (h) other.

## Step 2 — Find the shipkit terminal

`python3 -I "${CLAUDE_PLUGIN_ROOT}/scripts/find-shipkit-terminal.py"` prints `RESULT=…` and exits:

| Exit | Meaning | What this skill does |
|---|---|---|
| 0 `found` | `HANDLE`, `WORKTREE`, `STATE`, `REPO_PATH` | Step 3, then mail to `HANDLE` |
| 10 `none` | the repo is in Orca, no claude terminal on it | Step 3, then start a claude worker on the repo with the brief as its task (Step 4b) |
| 12 `self` | this session is the shipkit terminal | Step 3, then no send: the fix is this session's own work, report the brief's path |
| 11 `no-repo` / 14 unreachable | Orca cannot place the work | Step 3, no send; report the exact `WHY=` or that the repo is not in Orca (`ORCA repo add --path <shipkit checkout>`) |

## Step 3 — Trace the cause

Read in the **source repo** (`REPO_PATH`, or the plugin's `${CLAUDE_PLUGIN_ROOT}` when there is none): the skill that ran and the one that should have, every `<topic>.md` next to it and every `references/` file it points at; the `description` of every skill (routing); `hooks/hooks.json` and the scripts it calls; the nearest `evals/*/` case and what it demands. Compare `.claude-plugin/plugin.json` `version` of the installed plugin (`${CLAUDE_PLUGIN_ROOT}`) with the source repo's: when the source is newer, check whether the cause is already fixed there and say so. For each question the agent put to the user, find the line of the plugin that made it ask, or show that no rule covers the situation. Result: the chain from the user's request to the symptom, each link with `file:line` and the quoted text; the **root cause** apart from the **symptom**; one root cause per fix.

## Step 4 — Brief and send

Write the brief to a temp file (the Write tool, the session scratchpad) with these parts, in order, nothing else:

1. `Task:` one line, `fix shipkit: <symptom>`.
2. `Versions:` installed vX, source vY (HEAD sha).
3. `What happened:` the request, what shipkit did, the questions it asked (Step 1).
4. `Expected:` what it should have done unasked.
5. `Cause:` the chain of Step 3 with `file:line` and quotes.
6. `Fix:` per file, what to change, with the text to paste, in the voice of the file. Nothing project-, person- or language-specific.
7. `Eval:` the case to add (`evals/<name>/`: a prompt as a user would write it, the rubric with PASS and FAIL conditions), as the repo's `CLAUDE.md` asks.
8. `Do:` load `superpowers:writing-skills` with the Skill tool before editing any skill, agent or reference file (it is a plugin update), apply the fix and the case in the working tree, bump the version in both `plugin.json` files, run `bash scripts/self-test.sh` until it exits 0, then report to the user of that session. Commit, push and eval runs follow that session's own standing instructions. When you were started as a worker (Step 4b) the brief's `Do:` ends instead: commit, `git push origin HEAD:main` (no branch, no PR), then `git -C <the main checkout, first entry of git worktree list> pull --ff-only`, then report as `worker_done`. A refused push is reported in `worker_done`, never worked around (no account switch, no force).

**a. Mail (exit 0).** `ORCA orchestration send --to <HANDLE> --type dispatch --subject "troubleshoot: <symptom, short>" --body-file <brief> --json`. A `recipient_delivery_held` warning is expected while the terminal is working: the mail waits and Orca delivers it. A refusal: do what it prints, send nothing by another route.

**b. Start a worker (exit 10).** `ORCA orchestration worker-start --environment local --spec-file <brief> --worktree new-top-level --repo id:<REPO_ID> --name fix-<slug> --agent claude --task-title "troubleshoot: <symptom, short>" --json`. The brief is the worker's whole task; Orca makes the worktree, starts claude in it and wakes this session with `worker_done` when it ends. Done when the receipt names a Dispatch: report its id and worktree, then end the turn. A failure: do only what the CLI prints (`failedStage`), never re-run it or start a second worker.

## Step 5 — Report

Result first: where the brief went (handle and worktree, or the worker's Dispatch id and worktree, or the file path when nothing was sent and why), the root cause in one sentence, the fix in one sentence, the brief's path. No question, no offer. `references/answer-with-evidence.md` applies to every claim.
