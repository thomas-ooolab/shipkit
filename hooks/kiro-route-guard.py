#!/usr/bin/env python3
"""PreToolUse hook: a kiro worker runs only on a warm terminal started with --trust-all-tools — in every session, no skill has to be loaded.

Blocked (an `orca` / `orca-ide` / `orca-dev` / `$ORCA` call):
  (a) `orchestration send --to dispatch:<id>` — or `--to <terminal handle>` — when the target is a kiro worker. Orca answers a settled worker's `send` with
      `delivery: reopened`: a NEW dispatch in a terminal it opens itself, with no --trust-all-tools, and the warm terminal is gone (AR-749, 2026-11-30).
  (b) `orchestration worker-start … --agent kiro` — Orca types the kiro command and injects the brief too early (AR-688), and the terminal is not the warm one.
  (c) `orchestration worker-start … --terminal <handle>` when that terminal's screen has no "Trust All Tools active" footer (scripts/kiro-trust-all.py).
Why a hook: orca-mode.md already said "never `worker-start --agent kiro`" and how a follow-up starts, and a coordinator that had read Orca's own generic guide ("send works
in any state … a finished one gets it as a follow-up Task") followed that instead.

Decisions the hook makes when it cannot tell: the target of a `send` (or the agent behind a dispatch / terminal) cannot be resolved → allowed; every coordination mail
goes through `send` (to `run:<id>`, to the root, to a worker's coordinator) and Orca itself refuses an unknown dispatch. A terminal whose screen cannot be read
for (c) → allowed, the same reason. A terminal Orca reports as another agent (claude, codex …) is not checked for (c).
SHIPKIT_ALLOW_KIRO_ROUTE=1, set before Claude Code starts, lifts the block for that session.
stdin: the hook JSON (tool_name, tool_input, cwd). Exit 0 = allow; exit 2 = block, the reason on stderr goes to the model.
Usage: python3 -I kiro-route-guard.py [--self-test]
"""
import importlib.util, json, os, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


common = load("common", HERE / "common.py")
tr = load("kiro_trust_all", HERE.parent / "scripts" / "kiro-trust-all.py")
ROUTE = ('a kiro worker runs only on a warm terminal made with `terminal create --command "kiro-cli chat --tui --trust-all-tools --v3"`; '
         "a follow-up is a new worker on a new warm terminal; see skills/assign/orca-mode.md")
OTHER_AGENTS = {"claude", "codex", "gemini", "opencode", "cursor"}


def orca_names(env):
    names = {"orca", "orca-ide", "orca-dev", "$ORCA", "${ORCA}", "$ORCA_CLI_COMMAND", "${ORCA_CLI_COMMAND}"}
    if env.get("ORCA_CLI_COMMAND"):
        names.add(os.path.basename(env["ORCA_CLI_COMMAND"]))
    return names


def opt(words, name):
    """The value of `--name x` or `--name=x`, else None."""
    for i, w in enumerate(words):
        if w == name and i + 1 < len(words):
            return words[i + 1]
        if w.startswith(name + "="):
            return w.split("=", 1)[1]
    return None


def agent_of_dispatch(dispatch):
    d, _ = tr.orca_json("orchestration", "worker-show", "--dispatch", dispatch, "--full")
    if not d or not d.get("ok"):
        return None
    r = d.get("result") or {}
    launch = ((r.get("worker") or {}).get("startOptions") or {}).get("launch") or {}
    return (launch.get("effective") or {}).get("agent") or (launch.get("requested") or {}).get("agent") or (r.get("terminal") or {}).get("agentIdentity")


def agent_of_terminal(handle):
    d, _ = tr.orca_json("terminal", "show", "--terminal", handle)
    return ((d or {}).get("result") or {}).get("terminal", {}).get("agentIdentity") if d and d.get("ok") else None


def decide(command, env):
    """-> None to allow, else the message to show."""
    if env.get("SHIPKIT_ALLOW_KIRO_ROUTE") == "1":
        return None
    runners = orca_names(env) | common.SHELLS
    for _seg, words in common.segments(command, runners):
        if os.path.basename(words[0]) in common.SHELLS or "orchestration" not in words:
            continue
        sub = words[words.index("orchestration") + 1:][:1]
        if sub == ["send"]:
            to = opt(words, "--to") or ""
            kind = agent_of_dispatch(to[len("dispatch:"):]) if to.startswith("dispatch:") else agent_of_terminal(to) if to.startswith("term_") else None
            if kind == "kiro":
                return (f"shipkit kiro route guard: blocked — `orchestration send --to {to}` goes to a kiro worker. Orca would reopen a settled worker in a terminal of its own "
                        f"(`delivery: reopened`, a new dispatch, no --trust-all-tools) and kiro would stop on every tool call. {ROUTE}.")
        elif sub == ["worker-start"]:
            if opt(words, "--agent") == "kiro":
                return f"shipkit kiro route guard: blocked — `worker-start --agent kiro`: Orca hands the brief over before kiro is up and starts it outside the warm terminal. {ROUTE}."
            handle = opt(words, "--terminal")
            if handle and agent_of_terminal(handle) not in OTHER_AGENTS:
                lines, _ = tr.screen_lines(handle)
                ok, why = tr.verdict(lines) if lines is not None else (True, "")
                if not ok:
                    return (f"shipkit kiro route guard: blocked — `worker-start --terminal {handle}`: {why}. Read it with `python3 -I scripts/kiro-trust-all.py {handle}`; "
                            f"a terminal that is not trust-all is released or retained, never answered. {ROUTE}.")
    return None


def self_test():
    ok = True
    screens = {"trust": tr.TRUST, "asking": tr.asking(), "empty": [""]}
    worker = {"ctx_k": "kiro", "ctx_c": "claude"}
    show = {"term_k": "kiro", "term_c": "claude", "term_w": "kiro"}
    saved = {k: os.environ.get(k) for k in ("ORCA_CLI_COMMAND", "STUB_DIR")}

    def D(command, screen="trust", env=None, with_screen=True):
        with tempfile.TemporaryDirectory() as d:
            files = {"worker_json": worker, "show_json": show}
            if with_screen:
                files["screen_json"] = screens[screen]
            os.environ.update(tr.stub_env(d, **files))
            return decide(command, env or {})

    deny = [
        "orca orchestration send --to dispatch:ctx_k --subject fix --body x",
        "orca-ide orchestration send --to dispatch:ctx_k --subject fix --body x",
        '"$ORCA" orchestration send --to dispatch:ctx_k --subject fix --body x',
        "$ORCA orchestration send --to=dispatch:ctx_k --subject fix --body x",
        "ORCA=orca; $ORCA orchestration send --subject s --to dispatch:ctx_k --body x",
        "cd /x && orca orchestration send --to dispatch:ctx_k --subject s --body b",
        "bash -c 'orca orchestration send --to dispatch:ctx_k --subject s --body b'",
        "orca orchestration send --to term_k --subject s --body b",
        "orca orchestration worker-start --spec f --agent kiro --json",
        "orca orchestration worker-start --agent=kiro --spec f",
    ]
    allow = [
        "orca orchestration send --to dispatch:ctx_c --subject fix --body x",
        "orca orchestration send --to run:run_1 --from $ORCA_TERMINAL_HANDLE --subject 'AR-1 pipeline done' --body b",
        "orca orchestration send --to term_c --subject s --body b",
        "orca orchestration send --to dispatch:ctx_unknown --subject s --body b",
        "orca orchestration send --to term_unknown --subject s --body b",
        "orca orchestration worker-start --spec f --agent claude --model sonnet --effort medium",
        "orca orchestration worker-start --spec f --terminal term_k",
        "orca orchestration check --run r --wait", "orca terminal list --worktree current --json", "orca orchestration worker-list --json",
        "echo orca orchestration send --to dispatch:ctx_k", "git commit -m \"orca orchestration worker-start --agent kiro\"",
        "cat <<'EOF'\norca orchestration send --to dispatch:ctx_k\nEOF",
    ]
    for c in deny:
        m = D(c)
        if not m or "warm terminal" not in m or "orca-mode.md" not in m:
            ok = False
            print(f"FAIL  should block: {c!r}")
    for c in allow:
        if D(c):
            ok = False
            print(f"FAIL  should allow: {c!r}")
    print(("ok    " if ok else "FAIL  ") + f"send / --agent kiro / trust-all screen: {len(deny)} blocked, {len(allow)} allowed")
    checks = [
        ("worker-start --terminal on a kiro terminal that asks for approval (no footer): blocked", D("orca orchestration worker-start --spec f --terminal term_k", "asking"), True),
        ("worker-start --terminal on a kiro terminal still starting: blocked", D("orca orchestration worker-start --spec f --terminal term_k", "empty"), True),
        ("worker-start --terminal on a trust-all kiro terminal: allowed", D("orca orchestration worker-start --spec f --terminal term_k", "trust"), False),
        ("worker-start --terminal on a claude terminal is not checked: allowed", D("orca orchestration worker-start --spec f --terminal term_c", "asking"), False),
        ("worker-start --terminal whose screen cannot be read: allowed", D("orca orchestration worker-start --spec f --terminal term_k", with_screen=False), False),
        ("SHIPKIT_ALLOW_KIRO_ROUTE=1 lifts it", D("orca orchestration send --to dispatch:ctx_k --subject s --body b", env={"SHIPKIT_ALLOW_KIRO_ROUTE": "1"}), False),
    ]
    for label, msg, want in checks:
        good = bool(msg) == want and (not want or "kiro-trust-all.py" in msg or "reopened" in msg)
        print(("ok    " if good else "FAIL  ") + label)
        ok = ok and good
    for k, v in saved.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    print("kiro-route-guard: self-test ok" if ok else "kiro-route-guard: self-test FAILED")
    return 0 if ok else 1


def main():
    if "--self-test" in sys.argv:
        return self_test()
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return
    if event.get("tool_name") != "Bash":
        return
    msg = decide((event.get("tool_input") or {}).get("command", ""), os.environ)
    if msg:
        print(msg, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    sys.exit(main())
