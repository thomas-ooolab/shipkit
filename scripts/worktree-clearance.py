#!/usr/bin/env python3
"""worktree-clearance.py — read what removing a worktree would lose, and issue the clearance that hooks/worktree-delete-guard.py asks for.

  python3 -I scripts/worktree-clearance.py check <worktree-path>                 # JSON facts, read-only
  python3 -I scripts/worktree-clearance.py grant <worktree-path>                 # clearance, only when git holds nothing to lose
  python3 -I scripts/worktree-clearance.py grant <worktree-path> --user-approved # clearance after the USER said "delete" with the loss in view
  python3 -I scripts/worktree-clearance.py valid <worktree-path>                 # exit 0 when a fresh clearance exists
  python3 -I scripts/worktree-clearance.py prepare <worktree-path>               # a worktree with initialized submodules, made removable WITHOUT --force
  python3 -I scripts/worktree-clearance.py --self-test

`check` prints one JSON object: the repos (the worktree root and each initialized submodule) with `branch`, `dirty` (a tree with changes outside `.shipkit/`)
and `unpushed` (commits on no remote), `git_changes` (any repo dirty or ahead), and `shipkit` (each `.shipkit/pipeline-*.md` with its `Status:` line, the other state files present, and any file this script does not recognize) — what `.shipkit/`
holds is gitignored and goes with the worktree. `ticket_state` is decided here: `none` when `.shipkit/` holds no ticket state (absent, empty, or only `root-coordinator.md`
— the pointer /developer's run wrote — and `config.yml`) = NOT in progress, no agent needed; `present` (a pipeline-/assign-/bugfix-/pr-/merge-/clarify-/evidence file
or `open-question.md`) or `unknown` (only unrecognized files) = the Haiku agent `worktree-checker` reads those files and says whether the ticket is *in progress*.
`grant` refuses (exit 3) while `git_changes` is true unless `--user-approved` is given; the clearance lasts 30 minutes and names the path. `grant` removes nothing.
`prepare` (needs a fresh clearance) is for a linked worktree that has a submodule repository — populated (a gitlink whose directory holds a `.git`, registered or
not: `git submodule status` prints '-' for one never registered) or left in `modules/` by an earlier deinit: Git refuses to remove it without --force because each submodule's
repository sits in the worktree's own git directory (`<primary>/.git/worktrees/<name>/modules/`) and would go with it. Only when every submodule holds nothing
(no uncommitted or untracked change, no stash, no local branch or detached HEAD with commits on no remote) it runs `git submodule deinit --all` (never -f) and deletes
that `modules` directory; then `git worktree remove` / `orca worktree rm` works without --force. Anything held → exit 3, each line on stderr, nothing deleted (it has no
override: the user commits, pushes or discards it). Afterwards the submodule directories (deinitialized now or earlier) may still hold untracked files that `git worktree remove`
refuses: one byte-identical to the file at the same path in the primary checkout (e.g. `.env.local` worktree bootstrap copied in) loses nothing and is deleted by `prepare`, no question; any
other (differs, or has no twin) → exit 3, listed on stderr, kept, the user decides. A worktree with no submodule repository and no such file → exit 0, nothing to do. `check` lists the same repositories. A primary checkout → exit 2, untouched.
`check` also prints `ledger_open`: each Run / Wave block of an `assign-*.md` that says `running` and has no `result:` line (the ledger `skills/assign/SKILL.md` Step 6 describes), with the
`run=` id it names and `live_workers` — how many workers of that run Orca still reports as live (`orca orchestration worker-list --run`; null when the run or Orca could not be read). An
entry with `live_workers: 0` is a stale line: the work is over and the coordinator forgot to close the line, so it is no evidence that the ticket is in progress (AR-749).
Clearances live in `$SHIPKIT_CLEARANCE_DIR`, default `~/.claude/shipkit/worktree-clearance/`.
Exit: 0 ok · 2 usage, no such worktree or (prepare) not a linked worktree · 3 refused (git changes, no --user-approved; prepare: a submodule holds something) · 4 no fresh clearance (valid, prepare).
"""
import filecmp, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

TTL = 30 * 60
# What `.shipkit/` can hold. STATE_PREFIXES / open-question.md are a ticket's own state (the ticket may be in progress); POINTERS are not
# state: root-coordinator.md is the address /developer's run wrote (run, root_terminal, root_worktree, written), config.yml is the project's.
STATE_PREFIXES = ("pipeline", "assign", "bugfix", "pr", "merge", "clarify", "evidence")
POINTERS = ("root-coordinator.md", "config.yml")


def clearance_dir():
    return Path(os.environ.get("SHIPKIT_CLEARANCE_DIR") or Path.home() / ".claude" / "shipkit" / "worktree-clearance")


def key(path):
    return hashlib.sha256(str(Path(path).resolve()).encode()).hexdigest()[:16]


def git(args, cwd):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def repo_facts(path):
    rc, branch = git(["symbolic-ref", "--short", "-q", "HEAD"], path)
    _, dirty = git(["status", "--porcelain", "--", ".", ":!.shipkit"], path)
    rc_up, ahead = git(["rev-list", "--count", "@{upstream}..HEAD"], path)
    if rc_up != 0:  # no upstream (or detached): commits that sit on no remote at all
        _, ahead = git(["rev-list", "--count", "HEAD", "--not", "--remotes"], path)
    return {"path": str(path), "branch": branch if rc == 0 else "(detached)", "dirty": bool(dirty), "unpushed": int(ahead or 0)}


def submodule_paths(wt):
    """Every submodule that has a repository in the worktree: a gitlink of the index whose directory holds a `.git`. Not `git submodule status`:
    it prints '-' for a submodule that is populated but not registered in the config (no `submodule.<name>.url` / `.active`), and Git refuses
    to remove such a worktree all the same."""
    return [p for p in gitlink_paths(wt) if (p / ".git").exists()]


def gitlink_paths(wt):
    """Every gitlink (submodule path) of the index, populated or not."""
    return [wt / l.split("\t", 1)[1] for l in git(["ls-files", "--stage"], wt)[1].splitlines() if l.startswith("160000 ") and "\t" in l]


def clear_leftovers(wt, report=False):
    """Files a deinitialized (or never populated) submodule directory still holds: `git worktree remove` refuses them as untracked. A file
    byte-identical to the one at the same path in the primary checkout (what worktree bootstrap copies in, e.g. `.env.local`) loses nothing:
    deleted, no question. Any other file (differs, absent there, a symlink) is kept. Returns the kept ones as paths relative to the worktree."""
    common = git(["rev-parse", "--path-format=absolute", "--git-common-dir"], wt)[1]
    primary = Path(common).parent if Path(common).name == ".git" else None
    kept = []
    for d in gitlink_paths(wt):
        if (d / ".git").exists():
            continue  # populated: a working tree, not leftovers
        for root, _, files in os.walk(d):
            for n in files:
                f = Path(root) / n
                twin = primary / f.relative_to(wt) if primary else None
                if twin and f.is_file() and not f.is_symlink() and twin.is_file() and not twin.is_symlink() and filecmp.cmp(f, twin, shallow=False):
                    f.unlink()
                else:
                    kept.append(str(f.relative_to(wt)))
    kept = sorted(kept)
    if kept and report:
        for k in kept:
            print(f"{k}: untracked file in a submodule directory, not identical to the primary checkout's: kept", file=sys.stderr)
        print("kept: `git worktree remove` would delete the above; the user decides (nothing of them deleted)", file=sys.stderr)
    return kept


HEAD = re.compile(r"^\s*(Run|Wave)\s+\d+")
DONE_STATES = {"succeeded", "failed", "cancelled", "canceled", "abandoned", "released", "completed"}


def live_workers(run):
    """Workers of an Orca run that are not finished; None when the run or Orca cannot be read."""
    if not run:
        return None
    exe = os.environ.get("ORCA_CLI_COMMAND") or ("orca-dev" if os.environ.get("ORCA_DEV_REPO_ROOT") else "orca-ide" if sys.platform.startswith("linux") else "orca")
    try:
        d = json.loads(subprocess.run([exe, "orchestration", "worker-list", "--run", run, "--json"], capture_output=True, text=True, timeout=30).stdout)
        return sum(1 for w in d["result"]["workers"] if w.get("state") not in DONE_STATES or w.get("terminalState") == "active") if d.get("ok") else None
    except Exception:  # missing binary, timeout, output that is not JSON
        return None


def ledger_open(ship):
    """Run / Wave blocks of each assign-*.md that say `running` and carry no `result:` line."""
    out = []
    for f in sorted(ship.glob("assign-*.md")):
        if f.name.startswith("assign-failure-"):
            continue
        blocks, cur = [], None
        for n, l in enumerate(f.read_text(errors="replace").splitlines(), 1):
            if HEAD.match(l):
                cur = {"line": n, "text": l.strip()[:160], "body": []}
                blocks.append(cur)
            if cur is not None:
                cur["body"].append(l)
        for b in blocks:
            body = [l for l in b["body"] if not l.strip().startswith("agent:")]
            if any(re.search(r"\brunning\b", l) for l in body) and not any(l.strip().startswith("result:") for l in b["body"]):
                m = re.search(r"\brun=(run_\w+)", "\n".join(b["body"]))
                out.append({"file": f.name, "line": b["line"], "text": b["text"], "run": m.group(1) if m else None, "live_workers": live_workers(m.group(1) if m else None)})
    return out


def facts(worktree):
    wt = Path(worktree).resolve()
    repos = [repo_facts(wt)] + [repo_facts(p) for p in submodule_paths(wt)]
    ship = wt / ".shipkit"
    pipelines, others, names = [], [], []
    if ship.is_dir():
        for f in sorted(ship.glob("pipeline-*.md")):
            status = next((l for l in f.read_text(errors="replace").splitlines() if l.startswith("Status:")), "Status: (none)")
            pipelines.append({"file": f.name, "status": status})
        names = sorted(f.name for f in ship.iterdir() if not f.name.startswith("."))
        others = [n for n in names if (n.split("-")[0] in STATE_PREFIXES and not n.startswith("pipeline-")) or n == "open-question.md"]
    # ticket_state is decided HERE, not by an agent: "none" = nothing of a ticket's in `.shipkit/` (absent, empty, or only the pointer/config files) -> not in progress;
    # "present" = a pipeline-/assign-/bugfix-/pr-/merge-/clarify-/evidence file or open-question.md -> the worktree-checker agent reads them;
    # "unknown" = only files this script does not recognize -> the agent reads them too (never guessed away).
    if pipelines or others:
        ticket_state = "present"
    elif [n for n in names if n not in POINTERS]:
        ticket_state = "unknown"
    else:
        ticket_state = "none"
    return {"path": str(wt), "repos": repos, "git_changes": any(r["dirty"] or r["unpushed"] for r in repos), "ticket_state": ticket_state,
            "ledger_open": ledger_open(ship) if ship.is_dir() else [],
            "shipkit": {"exists": ship.is_dir(), "pipelines": pipelines, "other_state_files": others,
                        "unrecognized_files": [n for n in names if n not in POINTERS and n not in others and not n.startswith("pipeline-")]}}


def valid(worktree, now=None):
    f = clearance_dir() / key(worktree)
    try:
        d = json.loads(f.read_text())
    except (OSError, ValueError):
        return False
    return (now or time.time()) - d.get("granted_at", 0) < TTL and d.get("path") == str(Path(worktree).resolve())


def grant(worktree, user_approved):
    fa = facts(worktree)
    if fa["git_changes"] and not user_approved:
        print("refused: git holds changes that would be lost (dirty tree or commits on no remote) — ask the user; only an explicit \"delete\" from them "
              "allows `grant --user-approved`", file=sys.stderr)
        return 3
    d = clearance_dir()
    d.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".c-")
    with os.fdopen(fd, "w") as f:
        json.dump({"path": fa["path"], "granted_at": time.time(), "user_approved": bool(user_approved)}, f)
    os.replace(tmp, d / key(worktree))
    print(f"cleared {fa['path']} for {TTL // 60} minutes" + (" (user approved)" if user_approved else ""))
    return 0


def submodule_losses(path, gitdir=None):
    """What deleting a submodule's repository would lose: an uncommitted or untracked change, a stash, a local branch or a detached HEAD with
    commits that sit on no remote. [] = nothing. `gitdir` = a repository with no work directory (one left in `modules/`): no tree to look at."""
    g = (lambda a: git(["--git-dir", str(gitdir)] + a, ".")) if gitdir else (lambda a: git(a, path))
    why = []
    if not gitdir and g(["status", "--porcelain"])[1]:
        why.append("uncommitted or untracked changes")
    stash = g(["stash", "list"])[1]
    if stash:
        why.append(f"{len(stash.splitlines())} stash entr{'y' if len(stash.splitlines()) == 1 else 'ies'}")
    for b in g(["for-each-ref", "--format=%(refname:short)", "refs/heads"])[1].splitlines():
        n = int(g(["rev-list", "--count", b, "--not", "--remotes"])[1] or 0)
        if n:
            why.append(f"branch {b}: {n} commit(s) on no remote")
    if g(["symbolic-ref", "-q", "HEAD"])[0] != 0:  # detached
        n = int(g(["rev-list", "--count", "HEAD", "--not", "--remotes"])[1] or 0)
        if n:
            why.append(f"detached HEAD: {n} commit(s) on no remote")
    return why


def prepare(worktree):
    """Make a linked worktree with initialized submodules removable by git WITHOUT --force. Git refuses to remove it because each submodule's
    repository lives in <primary>/.git/worktrees/<name>/modules/, i.e. inside the worktree's own git directory; deleting the worktree deletes that
    repository, so it is deleted here only when it holds nothing: every submodule has no uncommitted or untracked change, no stash, and no local
    branch or detached HEAD with commits on no remote. Then `git submodule deinit --all` (never -f) and the `modules` directory goes."""
    wt = Path(worktree).resolve()
    if not valid(wt):
        print("no fresh clearance: run `grant` first", file=sys.stderr)
        return 4
    gd = git(["rev-parse", "--absolute-git-dir"], wt)[1]
    common = git(["rev-parse", "--path-format=absolute", "--git-common-dir"], wt)[1]
    if not gd or not common or Path(gd).resolve().parent != (Path(common) / "worktrees").resolve():
        print(f"not a linked worktree: {wt} (its git directory is not <primary>/.git/worktrees/<name>); nothing touched", file=sys.stderr)
        return 2
    subs = submodule_paths(wt)
    mods = Path(gd).resolve() / "modules"
    own = {Path(git(["rev-parse", "--absolute-git-dir"], p)[1]).resolve() for p in subs}
    # a repository in modules/ that no work directory points at (a submodule deinitialized earlier): Git refuses to remove the worktree for it too
    orphans = sorted(d for d in mods.iterdir() if d.is_dir() and d.resolve() not in own) if mods.is_dir() else []
    if not subs and not orphans:
        if clear_leftovers(wt, True):
            return 3
        print("no submodule repository: nothing to prepare")
        return 0
    lost = [(str(p.relative_to(wt)), w) for p in subs for w in submodule_losses(p)]
    lost += [(f"modules/{d.name} (no work directory)", w) for d in orphans for w in submodule_losses(None, d)]
    if lost:
        for label, w in lost:
            print(f"submodule {label}: {w}", file=sys.stderr)
        print("kept: removing the worktree would lose the above; nothing deleted", file=sys.stderr)
        return 3
    if clear_leftovers(wt, True):  # deinit refuses ("contains local modifications") a directory that still holds an untracked file, so those go first
        return 3
    # `git submodule status` shows '-' for a populated submodule that was never registered, and deinit only clears registered ones: register first
    rel = [str(p.relative_to(wt)) for p in subs]
    if rel:
        subprocess.run(["git", "submodule", "init", "--", *rel], cwd=wt, capture_output=True, text=True)
    r = subprocess.run(["git", "submodule", "deinit", "--all"], cwd=wt, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"git submodule deinit refused (not forced): {r.stderr.strip() or r.stdout.strip()}", file=sys.stderr)
        return 3
    left = [p for p in subs if (p / ".git").exists()]
    if left:
        print(f"git submodule deinit left {', '.join(str(p.relative_to(wt)) for p in left)} populated; nothing deleted", file=sys.stderr)
        return 3
    if clear_leftovers(wt, True):  # whatever the deinit left in a directory it just emptied
        return 3
    if mods.is_dir():
        shutil.rmtree(mods)
    print(f"prepared {wt}: {len(subs)} submodule(s) deinitialized and their repositories ({mods}) removed; `git worktree remove` needs no --force now")
    return 0


def main(argv):
    if len(argv) < 2 or argv[0] not in ("check", "grant", "valid", "prepare"):
        print("usage: worktree-clearance.py check|grant|valid|prepare <worktree-path> [--user-approved] (try --help)", file=sys.stderr)
        return 2
    cmd, path = argv[0], argv[1]
    if not Path(path).is_dir():
        print(f"no such worktree: {path}", file=sys.stderr)
        return 2
    if cmd == "check":
        print(json.dumps(facts(path), indent=2))
        return 0
    if cmd == "valid":
        return 0 if valid(path) else 4
    if cmd == "prepare":
        return prepare(path)
    return grant(path, "--user-approved" in argv[2:])


def self_test():
    for k in [k for k in os.environ if k.startswith("GIT_")]:  # a pre-commit hook sets GIT_*; the scratch repos must not inherit them
        del os.environ[k]
    base = Path(tempfile.mkdtemp())
    try:
        os.environ["SHIPKIT_CLEARANCE_DIR"] = str(base / "clr")
        env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t", **os.environ}
        run = lambda *a, cwd: subprocess.run(["git", *a], cwd=cwd, env=env, check=True, capture_output=True)
        origin, main_repo, wt = base / "origin.git", base / "main", base / "wt"
        run("init", "-q", "--bare", str(origin), cwd=base)
        run("init", "-q", "-b", "main", str(main_repo), cwd=base)
        run("commit", "-q", "--allow-empty", "-m", "i", cwd=main_repo)
        run("remote", "add", "origin", str(origin), cwd=main_repo)
        run("push", "-q", "origin", "main", cwd=main_repo)
        run("worktree", "add", "-q", "-b", "feat/X-1-a", str(wt), cwd=main_repo)
        run("push", "-q", "-u", "origin", "feat/X-1-a", cwd=wt)
        assert facts(wt)["ticket_state"] == "none"                           # no .shipkit at all
        (wt / ".shipkit").mkdir()
        assert facts(wt)["ticket_state"] == "none"                           # empty
        (wt / ".shipkit" / "root-coordinator.md").write_text("run: r1\nroot_terminal: t\nroot_worktree: w\nwritten: 2026-11-18\n")
        fa = facts(wt)                                                       # AR-683/680/674: only the root pointer, git clean -> decided by rule, no agent
        assert fa["ticket_state"] == "none" and not fa["git_changes"] and fa["shipkit"]["other_state_files"] == [] and fa["shipkit"]["unrecognized_files"] == []
        assert main(["grant", str(wt)]) == 0 and valid(wt); (base / "clr" / key(wt)).unlink()
        (wt / ".shipkit" / "config.yml").write_text("topology_mode: single-repo\n")
        assert facts(wt)["ticket_state"] == "none"
        (wt / ".shipkit" / "notes.txt").write_text("x")
        fa = facts(wt)
        assert fa["ticket_state"] == "unknown" and fa["shipkit"]["unrecognized_files"] == ["notes.txt"]   # not guessed away: the agent reads it
        (wt / ".shipkit" / "notes.txt").unlink()
        (wt / ".shipkit" / "open-question.md").write_text("- [ ] q\n")
        fa = facts(wt)
        assert fa["ticket_state"] == "present" and fa["shipkit"]["other_state_files"] == ["open-question.md"]
        (wt / ".shipkit" / "open-question.md").unlink()
        for state_file in ("assign-failure-X-1.md", "pr-X-1.md", "merge-X-1.md", "clarify-X-1.md"):
            (wt / ".shipkit" / state_file).write_text("x")
            assert facts(wt)["ticket_state"] == "present", state_file
            (wt / ".shipkit" / state_file).unlink()
        (wt / ".shipkit" / "pipeline-X-1.md").write_text("# s\nStatus: running · verify\n")
        (wt / ".shipkit" / "bugfix-X-1.md").write_text("x")
        # clean and pushed: no git changes, the state is listed
        fa = facts(wt)
        assert not fa["git_changes"] and fa["shipkit"]["pipelines"][0]["status"].startswith("Status: running") and "bugfix-X-1.md" in fa["shipkit"]["other_state_files"]
        assert not valid(wt) and main(["grant", str(wt)]) == 0 and valid(wt) and main(["valid", str(wt)]) == 0
        assert not valid(wt, now=time.time() + TTL + 5)                      # expires
        # a change under .shipkit alone is not a git change; a real untracked file is
        (wt / ".shipkit" / "x.md").write_text("y")
        assert not facts(wt)["git_changes"]
        (wt / "new.txt").write_text("z")
        assert facts(wt)["git_changes"] and facts(wt)["repos"][0]["dirty"]
        (base / "clr" / key(wt)).unlink()
        assert main(["grant", str(wt)]) == 3 and not valid(wt)               # refused without the user
        assert main(["grant", str(wt), "--user-approved"]) == 0 and valid(wt)
        (wt / "new.txt").unlink()
        # a commit on no remote is a git change
        (wt / "f.txt").write_text("1"); run("add", "f.txt", cwd=wt); run("commit", "-q", "-m", "c", cwd=wt)
        assert facts(wt)["repos"][0]["unpushed"] == 1 and facts(wt)["git_changes"]
        (base / "clr" / key(wt)).unlink()
        assert main(["grant", str(wt)]) == 3
        # --- prepare: a worktree with an initialized submodule becomes removable by git without --force, only when nothing in it would be lost
        sub_src = base / "subsrc"
        run("init", "-q", "-b", "main", str(sub_src), cwd=base); run("commit", "-q", "--allow-empty", "-m", "s", cwd=sub_src)
        P = ("-c", "protocol.file.allow=always")

        def mk(name):
            prim, w = base / f"p-{name}", base / f"w-{name}"
            run("init", "-q", "-b", "main", str(prim), cwd=base)
            run(*P, "submodule", "add", "-q", str(sub_src), "sub", cwd=prim); run("commit", "-q", "-m", "a", cwd=prim)
            run("worktree", "add", "-q", "-b", "w", str(w), cwd=prim)
            run(*P, "submodule", "update", "-q", "--init", cwd=w)
            return prim, w, w / "sub"

        def mods(w):
            return Path(subprocess.run(["git", "rev-parse", "--absolute-git-dir"], cwd=w, capture_output=True, text=True).stdout.strip()) / "modules"

        prim, w, sub = mk("clean")
        assert main(["prepare", str(w)]) == 4 and mods(w).is_dir()                                # no clearance: nothing touched
        assert subprocess.run(["git", "worktree", "remove", str(w)], cwd=prim, capture_output=True).returncode != 0   # git refuses, as the bug says
        assert main(["grant", str(w), "--user-approved"]) == 0 and main(["prepare", str(w)]) == 0
        assert not mods(w).exists() and not (sub / ".git").exists()
        run("worktree", "remove", str(w), cwd=prim)                                               # no --force: check=True would raise
        assert not w.exists()
        for name, setup, what in (
            ("dirty", lambda s: (s / "u.txt").write_text("x"), "uncommitted or untracked"),
            ("head", lambda s: (run("checkout", "-q", "-b", "feat", cwd=s), run("commit", "-q", "--allow-empty", "-m", "c", cwd=s)), "branch feat: 1 commit"),
            ("branch", lambda s: (run("checkout", "-q", "-b", "old", cwd=s), run("commit", "-q", "--allow-empty", "-m", "c", cwd=s), run("checkout", "-q", "--detach", "origin/main", cwd=s)), "branch old: 1 commit"),
            ("stash", lambda s: ((s / "u.txt").write_text("x"), run("stash", "-q", "-u", cwd=s)), "stash entry"),
        ):
            prim, w, sub = mk(name)
            setup(sub)
            assert main(["grant", str(w), "--user-approved"]) == 0
            assert main(["prepare", str(w)]) == 3 and mods(w).is_dir() and (sub / ".git").exists(), name   # held: nothing deleted
            assert what in "; ".join(submodule_losses(sub)), (name, submodule_losses(sub))
        def unregister(prim):   # what real worktrees looked like: populated, no submodule.<name>.url / .active anywhere, `submodule status` prints '-'
            for k in ("url", "active"):
                subprocess.run(["git", "config", "--unset", f"submodule.sub.{k}"], cwd=prim, env=env)
        prim, w, sub = mk("unreg")
        unregister(prim)
        assert git(["submodule", "status"], w)[1].startswith("-") and (sub / ".git").exists()
        assert len(facts(w)["repos"]) == 2                                                        # check() sees it although status says '-'
        assert main(["grant", str(w), "--user-approved"]) == 0 and main(["prepare", str(w)]) == 0
        run("worktree", "remove", str(w), cwd=prim)
        assert not w.exists()
        prim, w, sub = mk("unreg-dirty")
        unregister(prim)
        (sub / "u.txt").write_text("x")
        assert facts(w)["repos"][1]["dirty"] and main(["grant", str(w), "--user-approved"]) == 0
        assert main(["prepare", str(w)]) == 3 and mods(w).is_dir() and (sub / ".git").exists()
        prim, w, sub = mk("orphan")                                                               # deinitialized earlier: the repository stays in modules/
        run("submodule", "deinit", "--all", cwd=w)
        assert not (sub / ".git").exists() and mods(w).is_dir()
        assert main(["grant", str(w), "--user-approved"]) == 0 and main(["prepare", str(w)]) == 0
        run("worktree", "remove", str(w), cwd=prim)
        assert not w.exists()
        prim, w, sub = mk("orphan-held")
        run("checkout", "-q", "-b", "old", cwd=sub); run("commit", "-q", "--allow-empty", "-m", "c", cwd=sub); run("checkout", "-q", "--detach", "origin/main", cwd=sub)
        run("submodule", "deinit", "--all", cwd=w)
        assert main(["grant", str(w), "--user-approved"]) == 0 and main(["prepare", str(w)]) == 3 and mods(w).is_dir()
        # an untracked file left in a deinitialized submodule directory (AR-674: `.env.local` worktree bootstrap copied in); `git submodule deinit` itself refuses such a directory
        def leftover(name, content, twin_content, drop_modules=False):
            prim, w, sub = mk(name)
            run("submodule", "deinit", "--all", cwd=w)
            if drop_modules:
                shutil.rmtree(mods(w))
            (sub / ".env.local").write_text(content)
            if twin_content is not None:
                (prim / "sub" / ".env.local").write_text(twin_content)
            assert not facts(w)["repos"][0]["dirty"] and main(["grant", str(w), "--user-approved"]) == 0   # git itself does not see the file (the incident's check output)
            return prim, w, sub
        for drop in (False, True):                                                                # same bytes as the primary's: disposable, deleted, no question
            prim, w, sub = leftover(f"same{drop}", "KEY=1\n", "KEY=1\n", drop)
            assert main(["prepare", str(w)]) == 0 and not (sub / ".env.local").exists() and (prim / "sub" / ".env.local").read_text() == "KEY=1\n"
            run("worktree", "remove", str(w), cwd=prim)                                           # no --force
            assert not w.exists()
        for name, twin in (("differs", "KEY=2\n"), ("notwin", None)):                           # not the primary's bytes: kept, the user decides
            prim, w, sub = leftover(name, "KEY=1\n", twin)
            assert main(["prepare", str(w)]) == 3 and (sub / ".env.local").read_text() == "KEY=1\n", name
        prim, w, sub = leftover("mixed", "KEY=1\n", "KEY=1\n", True)                            # one twin, one stranger: only the twin goes
        (sub / "notes.txt").write_text("mine")
        assert main(["prepare", str(w)]) == 3 and not (sub / ".env.local").exists() and (sub / "notes.txt").read_text() == "mine"
        prim, w, sub = leftover("link", "x", "x", True)                                           # a symlink is never treated as a twin
        (sub / ".env.local").unlink(); (sub / ".env.local").symlink_to(prim / "sub" / ".env.local")
        assert main(["prepare", str(w)]) == 3 and (sub / ".env.local").is_symlink()
        assert main(["grant", str(wt), "--user-approved"]) == 0 and main(["prepare", str(wt)]) == 0 and wt.exists()   # no submodule: nothing to do
        assert main(["grant", str(main_repo), "--user-approved"]) == 0 and main(["prepare", str(main_repo)]) == 2     # a primary checkout is never touched
        # --- ledger_open: a Run block that says running with no result: line, and whether Orca still has a live worker for it
        stub = base / "orca-stub"
        stub.write_text("#!/usr/bin/env bash\necho \"$STUB_REPLY\"\n"); stub.chmod(0o755)
        os.environ["ORCA_CLI_COMMAND"] = str(stub)
        ledger = wt / ".shipkit" / "assign-adhoc.md"
        ledger.write_text("transport: orca (worktree w)\n# Assign state\nRun 7 (fix) run=run_a1 ... running\n  result: worker_done succeeded, commit abc, terminal closed (accepted)\n"
                          "Run 8 (PR review nit F-03, run=run_b2) ... running\n  agent: claude — measured 14:51\n"
                          "Wave 1: sub-a  ✅ 1/1 tasks  run=run_c3\n")
        os.environ["STUB_REPLY"] = '{"ok":true,"result":{"workers":[{"state":"succeeded","terminalState":"retained"}]}}'
        lo = facts(wt)["ledger_open"]
        assert [(e["line"], e["run"], e["live_workers"]) for e in lo] == [(5, "run_b2", 0)], lo            # only Run 8: Run 7 has result:, Wave 1 never says running
        os.environ["STUB_REPLY"] = '{"ok":true,"result":{"workers":[{"state":"running","terminalState":"active"}]}}'
        assert facts(wt)["ledger_open"][0]["live_workers"] == 1                                              # a live worker: the line is true
        os.environ["STUB_REPLY"] = "not json"
        assert facts(wt)["ledger_open"][0]["live_workers"] is None                                           # unreadable: never guessed
        ledger.write_text("Run 8 (x) ... running\n")
        assert facts(wt)["ledger_open"][0]["run"] is None and facts(wt)["ledger_open"][0]["live_workers"] is None
        ledger.write_text("Run 8 (x) run=run_b2 ... running\n  result: failed — abandoned\n")
        assert facts(wt)["ledger_open"] == []
        ledger.unlink(); del os.environ["ORCA_CLI_COMMAND"]
        # usage
        assert main([]) == 2 and main(["check", str(base / "nope")]) == 2 and main(["bogus", str(wt)]) == 2
        print("worktree-clearance self-test: ok")
        return 0
    finally:
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    if sys.argv[1:] in (["-h"], ["--help"]):
        print(__doc__); sys.exit(0)
    sys.exit(self_test() if sys.argv[1:] == ["--self-test"] else main(sys.argv[1:]))
