#!/usr/bin/env python3
"""kiro-trust-all.py — does a kiro terminal run with --trust-all-tools?

  python3 -I scripts/kiro-trust-all.py <terminal-handle>
  python3 -I scripts/kiro-trust-all.py --self-test

A kiro worker must run in a warm terminal made with `terminal create --command "kiro-cli chat --tui --trust-all-tools --v3"` (skills/assign/orca-mode.md,
*Starting kiro*). Started any other way — `worker-start --agent kiro`, or Orca reopening a settled worker for an `orchestration send` — kiro runs without it
and stops on every tool call with an Allow once / Deny once prompt (AR-749, 2026-11-30). A kiro screen that runs with it carries the footer line
"Trust All Tools active, confirmations are off"; this reads the terminal screen once and looks for it.

stdout, one line:  TRUST_ALL | NOT_TRUST_ALL <reason> | ERROR <reason>
exit 0 TRUST_ALL · 1 NOT_TRUST_ALL · 4 ERROR (the screen could not be read) · 2 usage.
ORCA is resolved like wait-for-agent.sh (ORCA_CLI_COMMAND, ORCA_DEV_REPO_ROOT, Linux orca-ide, else orca).
The same functions serve hooks/kiro-route-guard.py and scripts/kiro-allow-once.py (loaded by file path).
"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

FOOTER = re.compile(r"Trust All Tools active")
LAST = 14  # the footer sits in the last lines of the screen; older lines may hold anything


def orca_cmd():
    if os.environ.get("ORCA_CLI_COMMAND"):
        return os.environ["ORCA_CLI_COMMAND"]
    if os.environ.get("ORCA_DEV_REPO_ROOT"):
        return "orca-dev"
    return "orca-ide" if sys.platform.startswith("linux") else "orca"


def orca_json(*args):
    """-> (parsed JSON or None, error text)."""
    try:
        p = subprocess.run([orca_cmd(), *args, "--json"], capture_output=True, text=True, timeout=30)
        return json.loads(p.stdout), ""
    except Exception as e:  # missing binary, timeout, output that is not JSON
        return None, f"{type(e).__name__}: {e}"[:120]


def screen_lines(handle):
    """-> (lines of the terminal's screen, error text); lines is None when it could not be read."""
    d, err = orca_json("terminal", "read", "--terminal", handle, "--screen")
    if not d or not d.get("ok"):
        return None, err or str((d or {}).get("error"))[:120]
    return [l.replace("\xa0", " ").rstrip() for l in d["result"]["terminal"].get("tail", [])], ""


def verdict(lines):
    """-> (True, '') when the screen shows the trust-all footer, else (False, reason)."""
    live = [l for l in lines if l.strip()]
    if any(FOOTER.search(l) for l in live[-LAST:]):
        return True, ""
    blob = "\n".join(live[-LAST:])
    if re.search(r"requires approval", blob):
        return False, "kiro is asking for approval of a tool call and the screen has no 'Trust All Tools active' footer"
    if re.search(r"Initializing", blob):
        return False, "kiro is still starting (no footer yet); read again once its input box is up"
    if not live:
        return False, "the screen is empty"
    return False, "no 'Trust All Tools active' footer in the last lines (not started with --trust-all-tools, or not a kiro screen)"


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if len(argv) != 1 or argv[0].startswith("-"):
        print("usage: kiro-trust-all.py <terminal-handle>", file=sys.stderr)
        return 2
    lines, err = screen_lines(argv[0])
    if lines is None:
        print(f"ERROR terminal {argv[0]} not readable: {err}")
        return 4
    ok, why = verdict(lines)
    print("TRUST_ALL" if ok else f"NOT_TRUST_ALL {why}")
    return 0 if ok else 1


# A stub `orca` for the self-tests of this script, kiro-allow-once.py and hooks/kiro-route-guard.py (they import it): files in $STUB_DIR hold the answers.
#   screen.json  list of lines (or a list of such lists, one per `terminal read`) · sent.txt  every `terminal send`, one JSON line per call
#   show.json    {"<handle>": "<agentIdentity>"} for `terminal show` · worker.json  {"<dispatch>": "<agent>"} for `orchestration worker-show --full`
STUB = r'''#!/usr/bin/env python3
import json, os, sys
a = sys.argv[1:]
d = os.environ["STUB_DIR"]
def load(n, default):
    p = d + "/" + n
    return json.load(open(p)) if os.path.exists(p) else default
if a[:2] == ["terminal", "read"]:
    screens = load("screen.json", None)
    if screens is None:
        print(json.dumps({"ok": False, "error": {"code": "terminal_not_found"}}))
        sys.exit(1)
    n = int(open(d + "/n").read()) if os.path.exists(d + "/n") else 0
    open(d + "/n", "w").write(str(n + 1))
    tail = screens[min(n, len(screens) - 1)] if screens and isinstance(screens[0], list) else screens
    print(json.dumps({"ok": True, "result": {"terminal": {"status": "running", "tail": tail}}}))
elif a[:2] == ["terminal", "send"]:
    open(d + "/sent.txt", "a").write(json.dumps(a) + "\n")
    print(json.dumps({"ok": True, "result": {}}))
elif a[:2] == ["terminal", "show"]:
    kind = load("show.json", {}).get(a[a.index("--terminal") + 1])
    print(json.dumps({"ok": True, "result": {"terminal": {"agentIdentity": kind}}}) if kind is not None else json.dumps({"ok": False, "error": {"code": "not_found"}}))
elif a[:2] == ["orchestration", "worker-show"]:
    kind = load("worker.json", {}).get(a[a.index("--dispatch") + 1])
    print(json.dumps({"ok": True, "result": {"worker": {"startOptions": {"launch": {"effective": {"agent": kind}}}}}}) if kind is not None else json.dumps({"ok": False, "error": {"code": "not_found"}}))
else:
    sys.exit(9)
'''
RULE = "─" * 40
TRUST = ["", "  Run the tests", RULE, "  ask a question or describe a task", RULE, " Trust All Tools active, confirmations are off · /quit to exit"]


def asking(command="gofmt -l .", title="List Go files needing formatting"):
    """A kiro tool-approval screen in the form captured from kiro 3.0 on 2026-11-30 (a non-trust-all terminal)."""
    return [f"↓ Shell {command}", f"    ╰ description={title}, run_in_background=false", RULE, f" {title} requires approval", f" shell → {command}",
            " ❯ Allow once", "   Deny once", "   Create allow rule to approve future similar actions", "   Create deny rule to block future similar actions",
            RULE, " esc to close · ↑↓ to navigate · ↵ to select · Tab to edit"]


def stub_env(d, **files):
    """Writes the stub into directory `d` plus the given files (`screen_json=…` -> screen.json); returns the environment to run with."""
    Path(d, "orca").write_text(STUB)
    os.chmod(Path(d, "orca"), 0o755)
    for name, data in files.items():
        Path(d, name.replace("_json", ".json")).write_text(json.dumps(data))
    return {**os.environ, "ORCA_CLI_COMMAND": str(Path(d, "orca")), "STUB_DIR": str(d)}


def self_test():
    ok = True

    def case(label, screen, want_line, want_code):
        nonlocal ok
        with tempfile.TemporaryDirectory() as d:
            env = stub_env(d, screen_json=screen) if screen is not None else stub_env(d)
            p = subprocess.run([sys.executable, "-I", __file__, "t1"], capture_output=True, text=True, env=env)
            good = p.stdout.startswith(want_line) and p.returncode == want_code
            print(("ok    " if good else "FAIL  ") + label + ("" if good else f"  got {p.stdout.strip()!r} exit {p.returncode} {p.stderr.strip()[:200]}"))
            ok = ok and good

    case("kiro idle box with the trust-all footer", TRUST, "TRUST_ALL", 0)
    case("kiro working with the footer", ["• Shell go test ./...", "    ╰ running", RULE, " Trust All Tools active, confirmations are off · /quit to exit"], "TRUST_ALL", 0)
    case("approval prompt, no footer (AR-749 worker 2)", asking(), "NOT_TRUST_ALL kiro is asking for approval", 1)
    case("a footer scrolled far above is not the footer", [" Trust All Tools active, confirmations are off"] + [f"line {i}" for i in range(30)], "NOT_TRUST_ALL no 'Trust All Tools active' footer", 1)
    case("kiro still starting", ["  Initializing…"], "NOT_TRUST_ALL kiro is still starting", 1)
    case("empty screen", [""], "NOT_TRUST_ALL the screen is empty", 1)
    case("a shell prompt", ["~/work main ", "$ "], "NOT_TRUST_ALL no 'Trust All Tools active' footer", 1)
    case("terminal not readable (orca answers an error)", None, "ERROR terminal t1 not readable", 4)
    p = subprocess.run([sys.executable, "-I", __file__], capture_output=True, text=True)
    good = p.returncode == 2
    print(("ok    " if good else "FAIL  ") + "no handle: usage, exit 2")
    ok = ok and good
    print("kiro-trust-all.py self-test:", "all ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
