# Scripts that already exist — look here before writing one

Before a skill, or a session running a skill, writes a new script or a long one-off command (a poll loop, a Slack or Jira call, a
Bitbucket request, a wait), check this list and `scripts/` and the skill folders. Order:

1. A script here already does it → run it as it is.
2. One does most of it → extend it (a new mode or flag, the same exit codes and error text, a `--self-test` case) in the plugin, then run it.
   Do not copy it into the scratchpad and edit the copy: the next session would write the same copy again.
3. Nothing fits → write the new script in `scripts/`, with a `--self-test`, add its row below, and say why none of the above fit.

The checks stay in the plugin and the token stays off the command line (stdin to curl, as the scripts here do).

| Need | Script |
|---|---|
| Send, edit or delete a Slack message, with files (refuses a plain-text `@name` / Jira handle, exit 6) | `node scripts/post-slack.js` |
| Wait for a reply in a Slack **thread** (poll) | `bash scripts/wait-for-slack-reply.sh --until others` |
| Wait for the answer to a **DM** you sent (top-level message of the `D…`/`G…` channel) | `bash scripts/wait-for-slack-reply.sh --until dm` |
| Wait for the review bot's verdict in `/pr`'s thread | `bash scripts/wait-for-slack-reply.sh --until verdict` |
| Same as the thread wait, pushed by Socket Mode (`SLACK_APP_TOKEN`) | `node scripts/wait-for-slack-event.js` |
| Read the recent history of the user's DM with a person (by name, `U…` id or email) before drafting a DM to them; exit 6 not found · 7 ambiguous · 8 scope missing · 9 no DM / empty. `--resolve <name \| Jira handle \| email>` prints the person's Slack `U…` id for a `<@U…>` mention (`references/slack-mentions.md`) | `node scripts/slack-dm-history.js <who> [n]` / `--resolve <who>` |
| Watch every Slack notification (Observer, `/developer` without a URL) | `node skills/developer/observe-slack.js` |
| Post, edit or delete a Jira comment | `python3 scripts/jira-comment.py` |
| Wait for a new Jira comment | `bash scripts/wait-for-jira-comment.sh` |
| One Bitbucket REST call | `bash scripts/bitbucket-api.sh` |
| Merge a PR, read pipelines, wait for them | `skills/merge/merge-pr.sh`, `pipelines-status.py`, `wait-pipelines.sh` |
| Look at an Orca terminal: idle, working, stopped on a prompt | `bash scripts/wait-for-agent.sh <handle> --once` |
| Send ONE message to the coding agent in an Orca terminal: waits for an empty input box, sends once, confirms the agent started; a distinct non-zero exit for not-ready / attention / login / limit / gone / never-started / send-failed. Never hand-write this wait+send loop | `bash scripts/send-when-ready.sh <handle> "<text>" [timeout]` |
| Read what removing a worktree would lose, and grant the clearance the worktree-delete hook asks for; make a worktree with initialized submodules removable without `--force` (only when they hold nothing) | `python3 -I scripts/worktree-clearance.py check\|grant\|prepare` (`prepare` also deletes an untracked file in a submodule directory that is byte-identical to the primary checkout's, e.g. bootstrap's `.env.local`, and keeps any other; `check` prints `ticket_state`: `none` = `.shipkit` holds no ticket state, only the `root-coordinator.md` pointer = not in progress, no agent needed; and `ledger_open`: an `assign-*.md` Run / Wave line that says `running` with no `result:` line, with `live_workers` from Orca — `0` = a stale line) |
| Show a desktop notification, optionally after a delay and only while a state-file line is unchanged; or (`--wait-only`) just wait, ending early with exit 5 when that line changes — every timer that wakes a session (`sleep` is never used for one) | `python3 -I scripts/notify-desktop.py` |
| Is /developer's Slack observer inside its hours now, for how long may a monitor run, and when is the next run due (the `cron` of a one-shot `CronCreate`, never at a weekend): the one reader of `observer_hours` (`off` = no hours) and the one place its default is written | `python3 -I scripts/observer-hours.py [<project dir>]` |
| Which language the user wants to be answered in (config `language:`, else what earlier sessions' memory says; `--hook` is the SessionStart hook that tells every session) | `python3 -I scripts/user-language.py` |
| Check that `/bugfix` has a verdict and its evidence file for every concern of the report, and whether every concern is fixed on the latest code | `python3 -I scripts/bugfix-coverage.py .shipkit/bugfix-<ticket>.md` |
| Measure claude's real usage right now (session/week %) before starting a worker; exit 1 = not measured | `bash scripts/agent-usage.sh claude` (`references/agent-usage.md`) |
| Is a cost word or figure going into a `Status:` / `Next:` line of `.shipkit/pipeline-<KEY>.md`, a `passed @` line into its `review` stage with no `advisory pass:` / `advisory: none qualifies` line, or a `kind: PO|policy|contract` entry into `.shipkit/follow-ups-<ticket>.md` with no `decider:` and `decision needed:` line? A hook on Write / Edit / MultiEdit rejects all three (cost is never a stop and never in a report; a review PASS follows its advisory passes; a PO/policy entry names its decision and decider); nothing to call | `hooks/pipeline-status-guard.py` (`references/cost-notice.md`) |
| A message sent to the root coordinator (`run:<RUN>`) is still undelivered after 2-3 minutes: read its `delivered_at`, and wake the root only from an idle, empty input box; `RETRY` = nothing typed | `python3 -I scripts/root-delivery.py --run <RUN> --msg <id> --terminal <root_terminal> [--nudged]` (`run-pipeline/loop-rules.md` §8) |
| Run the plugin's eval suite (`claude plugin eval`) with the flags its cases need (fixture workspaces, the `probe.sh` Bash grant); a model call per run | `bash scripts/run-evals.sh [--tag …] [--case …] [--runs n]` |
| Find the Orca terminal running claude in the shipkit source repo (the target of `/troubleshoot`'s mail); exit 10 none · 11 repo not in Orca · 12 only the caller · 14 Orca unreachable | `python3 -I scripts/find-shipkit-terminal.py` |
| Kill what a browser-driving agent left behind | `bash scripts/cleanup-browsers.sh <scratch-dir>` |
| Screenshot a native popup the browser draws outside the page | `node scripts/capture-native-popup.js` |
| Measure a page against a design contract | `scripts/recon-extract.js`, `scripts/recon.sh` |
| Project facts, state of a ticket (spec, branch, PR) | `bash scripts/probe.sh` |
| Review delta since the last reviewed sha | `python3 -I scripts/review-delta.py` |
| Find a limit, enum or constant that lives on one side only between an FE and a BE (api.yml `maxLength` without an enum next to an FE option array; an FE length minimum with no `minLength` or handler check; two constants of one concept with different values); exit 1 on findings | `python3 -I scripts/contract-parity.py --api <api.yml> --fe <files> --be <files>` |
| Set, clear or show `outputStyle`, or an `env` entry (`--env NAME=VALUE`, `--env NAME --clear\|--show`), in a project's, local or user settings file (other keys kept) | `python3 -I scripts/set-output-style.py` |
