#!/usr/bin/env bash
# Runs every self-check the plugin ships: the pipeline-drift check, each script's --self-test, the verdict-predicate
# tests, and `bash -n` on every shell script. Exit 0 = all pass. The pre-commit hook runs this.
#   usage: bash scripts/self-test.sh
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"; cd "$ROOT" || exit 1
fail=0
run() { # <label> <cmd...>
  local label="$1"; shift
  if out=$("$@" 2>&1); then echo "ok    $label"; else echo "FAIL  $label"; echo "$out" | sed 's/^/        /' | tail -15; fail=1; fi
}
run "check-pipeline (drift + versions)" python3 -I scripts/check-pipeline.py
run "probe.sh resolve exits 0 with a config and no spec" bash -c 'd=$(mktemp -d); mkdir "$d/.shipkit"; echo "topology_mode: single-repo" > "$d/.shipkit/config.yml"; cd "$d" && bash "$1/scripts/probe.sh" resolve >/dev/null' _ "$ROOT"
run "check-pipeline --self-test"        python3 -I scripts/check-pipeline.py --self-test
run "check-skills (frontmatter, refs)"  python3 -I scripts/check-skills.py
run "check-skills --self-test"          python3 -I scripts/check-skills.py --self-test
run "weekend-guard hook"                python3 -I hooks/weekend-guard.py --self-test
run "pr-branch-guard hook"               python3 -I hooks/pr-branch-guard.py --self-test
run "after-hours-push-guard hook"       python3 -I hooks/after-hours-push-guard.py --self-test
run "worktree-delete-guard hook"        python3 -I hooks/worktree-delete-guard.py --self-test
run "pipeline-status-guard hook"        python3 -I hooks/pipeline-status-guard.py --self-test
run "compact-rules-reminder hook"      python3 -I hooks/compact-rules-reminder.py --self-test
run "hooks.json is valid JSON"         python3 -I -c "import json; json.load(open('hooks/hooks.json'))"
run "jira-comment.py"                   python3 -I scripts/jira-comment.py --self-test
run "review-delta.py"                   python3 -I scripts/review-delta.py --self-test
run "find-shipkit-terminal.py"          python3 -I scripts/find-shipkit-terminal.py --self-test
run "set-output-style.py"               python3 -I scripts/set-output-style.py --self-test
run "notify-desktop.py"                 python3 -I scripts/notify-desktop.py --self-test
run "observer-hours.py"                 python3 -I scripts/observer-hours.py --self-test
run "bugfix-coverage.py"                python3 -I scripts/bugfix-coverage.py --self-test
run "user-language.py"                  python3 -I scripts/user-language.py --self-test
run "worktree-clearance.py"              python3 -I scripts/worktree-clearance.py --self-test
run "merge-pr.py"                       python3 -I skills/merge/merge-pr.py --self-test
run "pipelines-status.py"               python3 -I skills/merge/pipelines-status.py --self-test
run "verdict-predicate tests"           python3 -I skills/pr/test-verdict-predicate.py
run "send-when-ready.sh"                 bash scripts/send-when-ready.sh --self-test
run "agent-usage.sh"                     bash scripts/agent-usage.sh --self-test
run "wait-for-slack-reply.sh (dm mode)" bash scripts/wait-for-slack-reply.sh --self-test
run "root-delivery.py"                  python3 -I scripts/root-delivery.py --self-test
run "contract-parity.py"                python3 -I scripts/contract-parity.py --self-test
if command -v node >/dev/null 2>&1; then
  run "post-slack.js"                   node scripts/post-slack.js --self-test
  run "slack-dm-history.js"             node scripts/slack-dm-history.js --self-test
  run "wait-for-slack-event.js"         node scripts/wait-for-slack-event.js --self-test
  run "observe-slack.js"                node skills/developer/observe-slack.js --self-test
else
  echo "skip  node scripts (node not installed)"
fi
screen_of() { # <screen line>... -> the SCREEN= verdict wait-for-agent.sh gives a canned terminal tail (a stub orca prints it)
  local stub; stub=$(mktemp)
  { echo '#!/usr/bin/env bash'; echo "cat <<'J'"
    python3 -I -c 'import json,sys; print(json.dumps({"ok": True, "result": {"terminal": {"status": "running", "tail": sys.argv[1:]}}}))' "$@"
    echo J; } >"$stub"
  chmod +x "$stub"; ORCA_CLI_COMMAND="$stub" bash scripts/wait-for-agent.sh h --once | head -1; rm -f "$stub"
}
rule='────────────────────────'; trust='Trust All Tools active, confirmations are off · /quit to exit'
run "wait-for-agent.sh: usage limit"   test "$(screen_of "• You've reached your monthly usage limit. Please return next month to continue building. (Request ID: x)" "▸ Credits: turn 1" "$rule" "$trust" "$rule")" = SCREEN=limit
run "wait-for-agent.sh: idle box"      test "$(screen_of "• Write file:///x" "$rule" "$trust" "$rule")" = SCREEN=agent
run "wait-for-agent.sh: kiro trust prompt" test "$(screen_of "• Initializing" "$rule" " Trust this workspace?" "$rule" " /Users/x/repo" " This folder can contain hooks, agents, MCP servers and workflows that run commands on your machine." " ❯ Trust, continue" "   Don't trust, exit" "$rule" " esc to exit · ↑↓ to navigate · ↵ to select")" = SCREEN=attention
run "wait-for-agent.sh: kiro V2/V3 menu"    test "$(screen_of "Kiro CLI 3.0 is here. The new V3 agent brings workflows." "❯ Continue with V3" "  Stay on V2, remind me later" "  Stay on V2, don't ask again")" = SCREEN=attention
run "wait-for-agent.sh: kiro V3 idle box"   test "$(screen_of "▸ What's new   ctrl+o to expand" "$rule" "Default · gpt-5.6-sol · medium · ◔ 1%    ~/x · (main)" "›  ask a question or describe a task ↵")" = SCREEN=agent
run "cleanup-browsers.sh"              bash scripts/test-cleanup-browsers.sh
for f in scripts/*.sh skills/*/*.sh .githooks/pre-commit; do run "bash -n $f" bash -n "$f"; done
exit "$fail"
