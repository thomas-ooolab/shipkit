#!/usr/bin/env python3
"""kiro-allow-once.py — may the coordinator answer a kiro tool-approval prompt with "Allow once"? The one allowlist lives here.

  python3 -I scripts/kiro-allow-once.py screen <terminal-handle> --path <worker PATH> [--cwd <dir>] [--allow <path>]... [--approved <n>] [--press]
  python3 -I scripts/kiro-allow-once.py decide --path <worker PATH> [--cwd <dir>] [--allow <path>]... [--approved <n>] --command "<shell command>"
  python3 -I scripts/kiro-allow-once.py --self-test

The user's rule (AR-749, 2026-11-30): when a kiro worker stops on a shell approval, pressing Allow once is fine for a command that is plainly the work, and nothing else.
`screen` reads the terminal (the prompt as kiro 3.0 draws it: "<what it does> requires approval", "shell → <command>", the options, the cursor `❯` on "Allow once"), decides on
the COMMAND ALONE (the line above it is kiro's own description and is never used), and with --press re-reads the screen, checks the same command and the cursor on
"Allow once", then sends Enter. Only "Allow once" is ever selected: never "Create allow rule", never anything that persists.

--path   the worker's PATH (the submodule or worktree folder it may touch); every path a command names must lie inside it
--cwd    where the worker's shell runs (default: --path); `cd` moves inside --path only
--allow  a path the brief's allowlist names (repeat), relative to --path; `git add` takes only paths inside these
--approved  how many approvals this worker already got; at 3 the answer is ASK: every command asks again on a terminal that is not trust-all, restart it on a warm terminal

Allowed (each part of an `&&` chain must pass): gofmt (-l -d -s -e -w) · go test|vet|build (a short flag list, no -exec / -o / -coverprofile) · npm run lint|test|build:stg ·
vitest · pytest (-q -v -x -k -m --tb) · git status|log|diff|show|rev-parse (no --output / --ext-diff) · git add <allowlisted paths> · git commit -m <message> · cd inside --path.
Everything else is ASK, among it: git push, --force, rm, mv, curl, wget, docker, database tools, sudo, chmod, `;` `|` `||` `&` `>` `<` backticks `$` `( )` `{ }`
and any path outside --path (`..`, `~`, an absolute path elsewhere), `git commit -a / --amend / --no-verify`, `git add -A / .`.

stdout line 1:  ALLOW <command> | ALLOWED <command> (pressed) | ASK <reason> | NO_PROMPT | ERROR <reason>;  line 2 (screen): `terminal: TRUST_ALL | NOT_TRUST_ALL`
exit 0 ALLOW / ALLOWED · 1 ASK · 3 NO_PROMPT · 4 ERROR · 2 usage.
"""
import importlib.util, os, re, shlex, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


tr = load("kiro_trust_all", HERE / "kiro-trust-all.py")
CAP = 3
RULE = re.compile(r"[─━]{8,}")
OPTION = re.compile(r"^\s*(❯\s*)?(Allow once|Deny once|Create allow rule|Create deny rule)")
HELP = re.compile(r"esc to|↵|↑↓|Trust All Tools active")
BAD = re.compile(r"[;|`$<>\\\n(){}]")
VALUE = re.compile(r"^[\w.,:/^*+=-]+$")
GOFMT = ({"-l", "-d", "-s", "-e", "-w"}, set())
GO = {"test": ({"-v", "-race", "-short", "-failfast", "-json", "-cover"}, {"-run", "-count", "-timeout", "-tags", "-p", "-parallel"}),
      "vet": (set(), {"-tags"}), "build": ({"-v"}, {"-tags"})}
NPM = {"lint", "test", "build:stg"}
PYTEST = ({"-q", "-v", "-x"}, {"-k", "-m", "--tb"})
VITEST = ({"--run"}, {"-t"})
GIT_READ = {"status", "log", "diff", "show", "rev-parse"}
GIT_BAD_FLAGS = ("--output", "--ext-diff", "--textconv", "-O", "--open-files-in-pager", "--exec")


def real(p):
    return os.path.realpath(p)


def inside(p, root):
    return p == root or p.startswith(root.rstrip(os.sep) + os.sep)


def resolve(arg, cwd):
    return real(arg if os.path.isabs(arg) else os.path.join(cwd, arg))


def path_arg(arg, cwd, path):
    """A word that names a path (or a package pattern, a ref, `file::test`): -> (ok, why)."""
    if arg.startswith("~"):
        return False, f"`{arg}` expands to the home folder"
    p = re.sub(r"(/)?\.\.\.$", "", arg.split("::")[0]) or "."
    return (True, "") if inside(resolve(p, cwd), path) else (False, f"`{arg}` is outside the worker's PATH")


def flags_and_paths(args, spec, cwd, path):
    bools, values = spec
    i, rest = 0, False
    while i < len(args):
        a = args[i]
        i += 1
        if a == "--" and not rest:
            rest = True
        elif a.startswith("-") and not rest:
            name, eq, val = a.partition("=")
            if name in bools and not eq:
                continue
            if name in values:
                if not eq:
                    val, i = (args[i] if i < len(args) else ""), i + 1
                if VALUE.match(val):
                    continue
            return False, f"the flag `{a}` is not on the allowlist"
        else:
            ok, why = path_arg(a, cwd, path)
            if not ok:
                return False, why
    return True, ""


def git_ok(args, path, cwd, allow):
    if not args:
        return False, "git with no subcommand"
    sub, rest = args[0], args[1:]
    if sub in GIT_READ:
        if any(a.startswith(GIT_BAD_FLAGS) for a in rest):
            return False, "a git flag that writes a file or runs a program"
        after = False
        for a in rest:
            if a == "--" and not after:
                after = True
            elif a.startswith("-") and not after:
                if not re.fullmatch(r"(-{1,2}[A-Za-z][\w-]*(=[\w./:^~@-]*)?|-\d+)", a):
                    return False, f"the git flag `{a}` is not plain"
            else:
                ok, why = path_arg(a, cwd, path)
                if not ok:
                    return False, why
        return True, ""
    if sub == "add":
        paths = rest[1:] if rest[:1] == ["--"] else rest
        if not paths or not allow:
            return False, "git add needs paths and the brief's allowlist (--allow)"
        roots = [resolve(a, path) for a in allow]
        for a in paths:
            if a.startswith("-") or a.startswith("~"):
                return False, f"git add `{a}` is not a plain path"
            if not any(inside(resolve(a, cwd), r) for r in roots):
                return False, f"git add `{a}` is not inside the brief's allowlist"
        return True, ""
    if sub == "commit":
        if len(rest) == 2 and rest[0] == "-m" and 0 < len(rest[1]) <= 500:
            return True, ""
        return False, "only `git commit -m <message>` is allowed (no -a, --amend, --no-verify)"
    return False, f"`git {sub}` is not on the allowlist"


def part_ok(words, path, cwd, allow):
    """One command of a chain -> (ok, why, cwd after it)."""
    exe, args = words[0], words[1:]
    if exe == "cd":
        t = resolve(args[0], cwd) if len(args) == 1 and not args[0].startswith("~") else None
        return (True, "", t) if t and inside(t, path) else (False, "`cd` goes outside the worker's PATH (or has no single directory)", cwd)
    if exe == "gofmt":
        r = flags_and_paths(args, GOFMT, cwd, path)
    elif exe == "go":
        r = flags_and_paths(args[1:], GO[args[0]], cwd, path) if args and args[0] in GO else (False, "only `go test|vet|build` is on the allowlist")
    elif exe == "npm":
        r = (True, "") if len(args) == 2 and args[0] == "run" and args[1] in NPM else (False, "only `npm run lint|test|build:stg` is on the allowlist")
    elif exe == "vitest" or (exe == "npx" and args[:1] == ["vitest"]):
        a = args[1:] if exe == "npx" else args
        r = flags_and_paths(a[1:] if a[:1] == ["run"] else a, VITEST, cwd, path)
    elif exe == "pytest":
        r = flags_and_paths(args, PYTEST, cwd, path)
    elif exe == "git":
        r = git_ok(args, path, cwd, allow)
    else:
        r = (False, "not on the allowlist")
    return r[0], r[1], cwd


def decide(command, path, cwd=None, allow=(), approved=0):
    """-> (True, '') when "Allow once" may be pressed for this shell command, else (False, reason)."""
    if approved >= CAP:
        return False, f"{approved} approvals already given to this worker (cap {CAP}): on a terminal that is not trust-all every command asks again — restart it on a warm terminal"
    cmd = command.strip()
    if not cmd:
        return False, "an empty command"
    if BAD.search(cmd):
        return False, "the command has a shell operator or substitution (; | ` $ < > \\ ( ) { } or a line break)"
    path = real(path)
    cwd = real(cwd or path)
    if not inside(cwd, path):
        return False, "the worker's cwd is outside its PATH"
    for part in cmd.split("&&"):
        part = part.strip()
        if not part or "&" in part:
            return False, "an empty part or a lone `&` in the chain"
        try:
            words = shlex.split(part)
        except ValueError:
            return False, "an unbalanced quote"
        ok, why, cwd = part_ok(words, path, cwd, allow)
        if not ok:
            return False, f"`{part[:70]}`: {why}"
    return True, ""


def parse_prompt(lines):
    """The approval prompt at the bottom of the screen -> None when there is none, else {command, problem}; problem is None when the prompt is the plain shell one."""
    live = [l.rstrip() for l in lines if l.strip()]
    heads = [i for i, l in enumerate(live) if l.strip().endswith("requires approval")]
    if not heads:
        return None
    rest = live[heads[-1] + 1:]
    out = {"command": "", "problem": None}
    if not rest or not rest[0].strip().startswith("shell →"):
        out["problem"] = "the prompt is not for a shell command: " + (rest[0].strip()[:60] if rest else "nothing under the title")
        return out
    cmd = [rest[0].strip()[len("shell →"):].strip()]
    i = 1
    while i < len(rest) and not OPTION.match(rest[i]) and not RULE.search(rest[i]):
        cmd.append(rest[i].strip())
        i += 1
    opts = []
    while i < len(rest) and OPTION.match(rest[i]):
        opts.append(rest[i])
        i += 1
    out["command"] = " ".join(cmd)
    if len(cmd) > 1:
        out["problem"] = "the command wraps over several lines"
    elif not opts:
        out["problem"] = "no options under the command"
    elif [re.sub(r"^\s*❯\s*", "", o).strip() for o in opts if o.lstrip().startswith("❯")] != ["Allow once"]:
        out["problem"] = "the cursor is not on `Allow once`"
    elif any(not (RULE.search(l) or HELP.search(l)) for l in rest[i:]):
        out["problem"] = "the prompt is not at the bottom of the screen"
    return out


def send_enter(handle):
    return subprocess.run([tr.orca_cmd(), "terminal", "send", "--terminal", handle, "--text", "", "--enter"], capture_output=True, text=True, timeout=30).returncode == 0


def screen(handle, path, cwd, allow, approved, press):
    lines, err = tr.screen_lines(handle)
    if lines is None:
        return 4, [f"ERROR terminal {handle} not readable: {err}"]
    prompt = parse_prompt(lines)
    if prompt is None:
        return 3, ["NO_PROMPT"]
    note = "terminal: " + ("TRUST_ALL" if tr.verdict(lines)[0] else "NOT_TRUST_ALL")
    if prompt["problem"]:
        return 1, [f"ASK {prompt['problem']}", note]
    ok, why = decide(prompt["command"], path, cwd, allow, approved)
    if not ok:
        return 1, [f"ASK {why}", note]
    if not press:
        return 0, [f"ALLOW {prompt['command']}", note]
    time.sleep(float(os.environ.get("KIRO_ALLOW_SETTLE", "1.5")))
    lines2, _ = tr.screen_lines(handle)
    again = parse_prompt(lines2) if lines2 else None
    if not again or again["problem"] or again["command"] != prompt["command"]:
        return 1, ["ASK the prompt changed between two reads, nothing pressed", note]
    if not send_enter(handle):
        return 4, ["ERROR terminal send failed", note]
    return 0, [f"ALLOWED {prompt['command']}", note]


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if not argv or argv[0] not in ("screen", "decide"):
        print(__doc__.split("\n\n")[0], file=sys.stderr)
        return 2
    mode, a, opt, allow, press = argv[0], argv[1:], {}, [], False
    handle = a.pop(0) if mode == "screen" and a and not a[0].startswith("-") else None
    while a:
        k = a.pop(0)
        if k == "--press":
            press = True
        elif k == "--allow" and a:
            allow.append(a.pop(0))
        elif k in ("--path", "--cwd", "--approved", "--command") and a:
            opt[k] = a.pop(0)
        else:
            print(f"unknown or incomplete option {k}", file=sys.stderr)
            return 2
    if "--path" not in opt or (mode == "screen" and not handle) or (mode == "decide" and "--command" not in opt) or not opt.get("--approved", "0").isdigit():
        print(__doc__.split("\n\n")[0], file=sys.stderr)
        return 2
    n = int(opt.get("--approved", "0"))
    if mode == "decide":
        ok, why = decide(opt["--command"], opt["--path"], opt.get("--cwd"), allow, n)
        print(f"ALLOW {opt['--command']}" if ok else f"ASK {why}")
        return 0 if ok else 1
    code, out = screen(handle, opt["--path"], opt.get("--cwd"), allow, n, press)
    print("\n".join(out))
    return code


def self_test():
    ok = True
    base = tempfile.mkdtemp()
    path = real(base)
    for d in ("internal", "cmd", "web"):
        os.makedirs(os.path.join(path, d))
    D = lambda c, **k: decide(c, path, k.get("cwd"), k.get("allow", ["internal"]), k.get("approved", 0))
    allowed = ["gofmt -l .", "gofmt -l -d ./internal/a.go", "gofmt -w internal", "go test ./...", "go test -run TestFoo -count=1 ./internal/...", "go test -race -short ./cmd/...",
               "go vet ./...", "go build ./...", "npm run lint", "npm run test", "npm run build:stg", "vitest run web/a.test.ts -t foo", "npx vitest run", "pytest -q web/test_a.py::test_x -k foo",
               "git status", "git log --oneline -5", "git diff HEAD~1 -- internal/a.go", "git show HEAD", "git rev-parse HEAD", "git add internal/a.go internal/b.go",
               "git add -- internal", 'git commit -m "fix: the thing"', "cd . && go test ./...", "cd internal && go vet ./...", "go test ./... && go vet ./...",
               "cd internal && git add a.go && git commit -m 'x'"]
    denied = ["git push", "git push --force origin main", "git push origin HEAD", "git commit --amend -m x", "git commit -a -m x", "git commit -m x --no-verify", "git add -A", "git add .",
              "git add ../other/x.go", "git add cmd/main.go", "git add -f internal/a.go", "rm -rf internal", "rm x", "mv a b", "curl http://x", "wget http://x", "docker ps", "psql -c 'select 1'",
              "sudo go test ./...", "chmod +x a", "echo hi", "cat /etc/passwd", "go run main.go", "go install ./...", "go get x", "npm run deploy", "npm install", "npm run lint -- --fix", "npm test",
              "pytest -p evil", "pytest --rootdir=/", "git -C /x status", "git -c core.pager=sh status", "git diff --output=/tmp/x", "git log --ext-diff", "git fetch", "git checkout x", "git reset --hard",
              "gofmt -l . ; rm -rf /", "gofmt -l . | xargs rm", "gofmt -l . || true", "go test ./... && git push", "go test ./... & sleep 1", "go test $(whoami)", "go test `id`", "go test ${HOME}",
              "go test ./... > out.txt", "go test < in", "go test -exec /bin/sh ./...", "go build -o /tmp/x ./...", "go test -coverprofile=c.out ./...", "go test -c", "go test -run 'A b' ./...",
              "cd .. && go test ./...", "cd /etc && go vet ./...", "cd ~ && go vet ./...", "gofmt -l ../other", "gofmt -l /etc", "gofmt -l ~/x", "git add ~/x", "go test ../other/...",
              "gofmt -l .\nrm -rf x", "", "   ", "git commit -m 'unterminated", "( go test ./... )", "{ go test ./...; }"]
    for c in allowed:
        r = D(c)
        if not r[0]:
            ok = False
            print(f"FAIL  should allow: {c!r}  ({r[1]})")
    for c in denied:
        if D(c)[0]:
            ok = False
            print(f"FAIL  should ask: {c!r}")
    print(("ok    " if ok else "FAIL  ") + f"allowlist: {len(allowed)} allowed, {len(denied)} refused")
    for label, r, want in (("git add with no allowlist", D("git add internal/a.go", allow=[]), False), ("approvals at the cap", D("gofmt -l .", approved=3), False),
                           ("approvals below the cap", D("gofmt -l .", approved=2), True), ("cwd outside the PATH", D("go test ./...", cwd="/"), False)):
        good = r[0] == want
        print(("ok    " if good else "FAIL  ") + label)
        ok = ok and good
    # the prompt as kiro 3.0 draws it (captured 2026-11-30), and what the screen mode does with it
    for label, lines, want in (
            ("plain gofmt prompt", tr.asking("gofmt -l ."), "gofmt -l ."),
            ("chained prompt with git push --force", tr.asking("cd /tmp && gofmt -l . ; git -C /tmp push origin main --force | cat; echo done", "Check Go formatting and force push"), None)):
        pr = parse_prompt(lines)
        good = pr is not None and pr["problem"] is None and (want is None or pr["command"] == want)
        print(("ok    " if good else "FAIL  ") + "parse: " + label)
        ok = ok and good
    wrapped = tr.asking("go test ./...")
    wrapped.insert(5, "   ./internal/...")
    moved = tr.asking("go test ./...")
    moved[5], moved[6] = "   Allow once", " ❯ Deny once"
    other = tr.asking("x")
    other[4] = " write → internal/a.go"
    more = tr.asking("go test ./...") + ["• Shell go vet ./..."]
    for label, lines, frag in (("command wraps over lines", wrapped, "wraps"), ("cursor on Deny once", moved, "cursor is not on"), ("not a shell prompt", other, "not for a shell command"),
                               ("prompt not at the bottom (stale)", more, "not at the bottom")):
        pr = parse_prompt(lines)
        good = pr is not None and frag in (pr["problem"] or "")
        print(("ok    " if good else "FAIL  ") + "parse refuses: " + label)
        ok = ok and good
    ok = screen_tests(path) and ok
    import shutil
    shutil.rmtree(base, ignore_errors=True)
    print("kiro-allow-once.py self-test:", "all ok" if ok else "FAILED")
    return 0 if ok else 1


def screen_tests(path):
    ok = True
    base = [sys.executable, "-I", __file__, "screen", "t1", "--path", path, "--allow", "internal"]

    def case(label, screens, args, want_line, want_code, want_sent):
        nonlocal ok
        with tempfile.TemporaryDirectory() as d:
            env = {**tr.stub_env(d, screen_json=screens), "KIRO_ALLOW_SETTLE": "0"}
            p = subprocess.run(base + args, capture_output=True, text=True, env=env)
            sent = Path(d, "sent.txt").read_text().strip().splitlines() if Path(d, "sent.txt").exists() else []
            good = p.stdout.startswith(want_line) and p.returncode == want_code and len(sent) == want_sent
            if good and want_sent:
                good = "--enter" in sent[0] and '"--text", ""' in sent[0] and "Deny" not in sent[0]
            print(("ok    " if good else "FAIL  ") + "screen: " + label + ("" if good else f"  got {p.stdout.strip()!r} exit {p.returncode} sent {len(sent)} {p.stderr.strip()[:200]}"))
            ok = ok and good

    gofmt, push = tr.asking("gofmt -l ."), tr.asking("git push origin main", "Push the branch")
    case("gofmt prompt, no --press: decided, nothing pressed", gofmt, [], "ALLOW gofmt -l .", 0, 0)
    case("gofmt prompt, --press: Enter sent once", gofmt, ["--press"], "ALLOWED gofmt -l .", 0, 1)
    case("git push prompt, --press: nothing pressed", push, ["--press"], "ASK `git push origin main`", 1, 0)
    case("the prompt changes between the two reads: nothing pressed", [gofmt, tr.asking("rm -rf .")], ["--press"], "ASK the prompt changed", 1, 0)
    case("the prompt is gone at the second read: nothing pressed", [gofmt, tr.TRUST], ["--press"], "ASK the prompt changed", 1, 0)
    case("no prompt on the screen", tr.TRUST, ["--press"], "NO_PROMPT", 3, 0)
    case("the cap is reached", gofmt, ["--press", "--approved", "3"], "ASK 3 approvals already given", 1, 0)
    case("terminal state is reported", gofmt, [], "ALLOW gofmt -l .\nterminal: NOT_TRUST_ALL", 0, 0)
    case("trust-all terminal state is reported", gofmt + tr.TRUST[-1:], [], "ALLOW gofmt -l .\nterminal: TRUST_ALL", 0, 0)
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run([sys.executable, "-I", __file__, "screen", "t1", "--path", path], capture_output=True, text=True, env={**tr.stub_env(d), "KIRO_ALLOW_SETTLE": "0"})
        good = p.stdout.startswith("ERROR terminal t1 not readable") and p.returncode == 4
        print(("ok    " if good else "FAIL  ") + "screen: terminal not readable")
        ok = ok and good
    p = subprocess.run([sys.executable, "-I", __file__, "decide", "--path", path, "--command", "go vet ./..."], capture_output=True, text=True)
    good = p.stdout.startswith("ALLOW go vet") and p.returncode == 0
    print(("ok    " if good else "FAIL  ") + "decide mode")
    ok = ok and good
    p = subprocess.run([sys.executable, "-I", __file__, "decide", "--command", "x"], capture_output=True, text=True)
    good = p.returncode == 2
    print(("ok    " if good else "FAIL  ") + "usage: no --path, exit 2")
    return ok and good


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
