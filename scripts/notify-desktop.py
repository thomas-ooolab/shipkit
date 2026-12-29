#!/usr/bin/env python3
"""notify-desktop.py — show a desktop notification, optionally after a delay and only if a state-file line is unchanged.

  python3 -I scripts/notify-desktop.py --title T --message M
  python3 -I scripts/notify-desktop.py --after 14400 --observer-hours \
      --unless-changed .shipkit/pipeline-AR-1.md "Waiting since:" "2026-11-16T09:00:00Z" --title T --message M
  python3 -I scripts/notify-desktop.py --wait-only --after 7200 \
      --unless-changed .shipkit/pipeline-AR-1.md "Waiting since:" "2026-11-16T09:00:00Z"
  python3 -I scripts/notify-desktop.py --print ...     # show what would be sent, send nothing
  python3 -I scripts/notify-desktop.py --self-test

--after S             sleep S seconds first (run it with Bash run_in_background: the task ending is the signal).
--observer-hours      the notice is only shown inside the project's observing hours, read by observer-hours.py from the current directory's config when
                      this starts (`off` = at any time); fired outside them, wait for the next start. A malformed setting exits 2 at once.
--unless-changed F P V  read file F every minute while sleeping (--after and the --observer-hours wait) and once more before notifying: when its line starting
                      with P no longer reads "P V" (the cause was resolved, the file or the line is gone) exit 0 at once without notifying, so the
                      process ends within about a minute of the change. Used by /run-pipeline: a notice for "Waiting since: <ISO>" is dropped
                      as soon as the stage moved on.
--unless-line-changed F P  the same, but the value is read from the file when the script starts: the line starting with P as it reads then. The caller never composes
                      the value (a value written with a leading space, `"Status:" " waiting-user"`, once made the script exit 2). The line must be there at the start (as below).
--wait-only           no notice: just wait --after S (with --unless-changed, as above) and end. A timer that wakes a session without a person:
                      a blind `sleep` outlives its cause, this one ends within about a minute of it. Takes no --observer-hours, --title or --message.
                      The --unless-changed line must be there when it starts (the timer is armed right after the line is written): a missing file,
                      a wrong working directory for a relative path or a wrong prefix exits 2 at once instead of passing for "the cause is gone".
Title and message are passed to the OS as separate arguments, never put into a shell string, so Jira text in them cannot run anything.
macOS: osascript. Linux: notify-send. Otherwise exit 3.
Exit: 0 shown, or dropped by --unless-changed; with --wait-only: the time ran out · 2 usage (--wait-only: also a line that is not there at the start) · 3 no notifier on this system · 4 the notifier failed ·
      5 --wait-only only: the --unless-changed line changed first (the cause is gone: nothing is left to do on the wake).
"""
import datetime, importlib.util, os, re, subprocess, sys, tempfile, time
from pathlib import Path


def load_hours():
    """observer-hours.py, loaded by path (`python3 -I` does not put this folder on sys.path)."""
    spec = importlib.util.spec_from_file_location("observer_hours", Path(__file__).resolve().with_name("observer-hours.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def seconds_to_open(mod, hours, tz):
    return mod.seconds_to_open(datetime.datetime.now(tz), hours)


def current_value(path, prefix):
    """What follows `prefix` on the first line that starts with it (stripped); None when the file or the line is not there."""
    try:
        for line in Path(path).read_text().splitlines():
            if line.startswith(prefix):
                return line[len(prefix):].strip()
    except OSError:
        return None
    return None


def line_unchanged(path, prefix, value):
    return value is not None and current_value(path, prefix) == value.strip()


STEP, RECHECK = 60, 2   # seconds: how often a wait looks at the --unless-changed line; the pause before a change is confirmed


def wait(seconds, unless):
    """Sleep `seconds` in steps of at most STEP. False as soon as the --unless-changed line has changed (looked at before every step),
    so a notice whose cause is resolved ends within a minute, not after the whole delay. A change is confirmed RECHECK seconds later,
    because a state file being rewritten can read as a missing line for an instant."""
    end = time.monotonic() + seconds
    while True:
        if unless and not line_unchanged(*unless):
            time.sleep(RECHECK)
            if not line_unchanged(*unless):
                return False
        left = end - time.monotonic()
        if left <= 0:
            return True
        time.sleep(min(STEP, left))


def notifier(title, message):
    if sys.platform == "darwin":
        return ["osascript", "-e", "on run argv", "-e", "display notification (item 2 of argv) with title (item 1 of argv)", "-e", "end run", title, message]
    if subprocess.run(["which", "notify-send"], capture_output=True).returncode == 0:
        return ["notify-send", title, message]
    return None


def main(argv):
    a = list(argv)
    after, window, unless, title, message, dry, wait_only = 0, None, None, None, None, False, False
    try:
        while a:
            x = a.pop(0)
            if x == "--wait-only":
                wait_only = True
            elif x == "--after":
                after = int(a.pop(0))
            elif x == "--observer-hours":
                mod = load_hours()
                hours, _, tz = mod.load(".")
                window = (mod, hours, tz)
            elif x == "--unless-changed":
                unless = (a.pop(0), a.pop(0), a.pop(0))
            elif x == "--unless-line-changed":
                f, p = a.pop(0), a.pop(0)
                unless = (f, p, current_value(f, p))
            elif x == "--title":
                title = a.pop(0)
            elif x == "--message":
                message = a.pop(0)
            elif x == "--print":
                dry = True
            elif x in ("-h", "--help"):
                print(__doc__); return 0
            else:
                raise ValueError(x)
    except (ValueError, IndexError) as e:
        print(f"usage error: {e} (try --help)", file=sys.stderr); return 2
    if wait_only:
        if after <= 0 or window or title or message is not None:
            print("--wait-only takes --after (and --unless-changed) only (try --help)", file=sys.stderr); return 2
        if dry:
            print(f"would wait {after} s"); return 0
        if unless and not line_unchanged(*unless):   # a timer is armed right after the line is written: not there now means a wrong path, cwd or prefix
            shown = "" if unless[2] is None else f" {unless[2]!r}"
            print(f"line not found at start: {unless[0]} {unless[1]!r}{shown} (a relative file path needs the worktree root as the working directory)", file=sys.stderr)
            return 2
        return 0 if wait(after, unless) else 5
    if not title or message is None:
        print("--title and --message are required (try --help)", file=sys.stderr); return 2
    if after > 0 and not dry and not wait(after, unless):
        return 0
    if window and not dry:
        while True:
            to_start = seconds_to_open(*window)
            if to_start == 0:
                break
            if not wait(min(to_start, 3600), unless):
                return 0
    if unless and not line_unchanged(*unless):
        return 0
    cmd = notifier(title, message)
    if dry:
        print("would notify:", cmd if cmd else "no notifier on this system"); return 0
    if cmd is None:
        print("no desktop notifier on this system (macOS osascript or Linux notify-send)", file=sys.stderr); return 3
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"notifier failed: {r.stderr.strip()}", file=sys.stderr); return 4
    return 0


def self_test():
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "pipeline-AR-1.md"
        f.write_text("# x\nWaiting since: 2026-11-16T09:00:00Z\nStatus: waiting-user · x\n")
        assert line_unchanged(f, "Waiting since:", "2026-11-16T09:00:00Z")
        assert not line_unchanged(f, "Waiting since:", "2026-11-17T09:00:00Z")      # the cause changed
        assert not line_unchanged(f, "Nope:", "x") and not line_unchanged(Path(d) / "gone.md", "Waiting since:", "x")
        # --unless-changed with a changed line: exit 0, nothing shown, no sleep
        assert main(["--unless-changed", str(f), "Waiting since:", "other", "--title", "t", "--message", "m"]) == 0
        # --print never notifies; a message with quotes and $() is just data
        assert main(["--print", "--title", "t", "--message", "it's $(rm -rf /) \"x\""]) == 0
        # a wait ends within seconds of the change, however long it was asked to sleep (the bug: it slept the whole --after)
        global STEP, RECHECK
        STEP, RECHECK = 1, 0.2
        f.write_text("# x\nWaiting since: 2026-11-16T09:00:00Z\nStatus: waiting-user · x\n")
        unless = (str(f), "Waiting since:", "2026-11-16T09:00:00Z")
        soon = 60   # "did not sleep the whole 3600", with room for a loaded machine

        def change_on_first_sleep(text):   # after the waiter has read the line, whatever the load: a fixed delay raced its start
            real = time.sleep
            def once(s):
                time.sleep = real
                f.write_text(text)
                real(s)
            time.sleep = once
        t0 = time.monotonic()
        assert wait(2, unless) is True and 1.5 < time.monotonic() - t0 < soon      # unchanged line: sleeps its time, then goes on to notify
        change_on_first_sleep("# x\nStatus: done\n")   # the stage moved on: the line is gone
        t0 = time.monotonic()
        assert main(["--after", "3600", "--unless-changed", *unless, "--title", "t", "--message", "m"]) == 0
        assert time.monotonic() - t0 < soon, "slept through a changed line"
        t0 = time.monotonic()                                                     # the same while waiting for the hours to open
        global seconds_to_open
        real_open, seconds_to_open = seconds_to_open, lambda *a: 3600
        assert main(["--observer-hours", "--unless-changed", *unless, "--title", "t", "--message", "m"]) == 0
        seconds_to_open = real_open
        assert time.monotonic() - t0 < soon, "slept through a changed line in the hours wait"
        # --wait-only: the timers of loop-rules §8, §9 and the push window. 0 when the time ran out, 5 when the line changed first
        t0 = time.monotonic()
        # a line that is not there at the start is a wrong path, cwd or prefix, not "the cause is gone": exit 2 at once, never a silent 5
        assert main(["--wait-only", "--after", "3600", "--unless-changed", *unless]) == 2 and time.monotonic() - t0 < soon   # the file has no such line now
        assert main(["--wait-only", "--after", "3600", "--unless-changed", str(Path(d) / "no-such-dir" / "p.md"), "Waiting since:", "x"]) == 2
        f.write_text("# x\nWaiting since: 2026-11-16T09:00:00Z\n")
        assert main(["--wait-only", "--after", "3600", "--unless-changed", str(f), "Waiting sine:", "2026-11-16T09:00:00Z"]) == 2    # a typo in the prefix
        assert time.monotonic() - t0 < soon
        f.write_text("# x\nWaiting since: 2026-11-16T09:00:00Z\nStatus: waiting-user · x\n")
        t0 = time.monotonic()
        assert main(["--wait-only", "--after", "2", "--unless-changed", *unless]) == 0 and 1.5 < time.monotonic() - t0 < soon
        change_on_first_sleep("# x\nStatus: running\n")      # the answer arrives while it waits
        t0 = time.monotonic()
        assert main(["--wait-only", "--after", "3600", "--unless-changed", *unless]) == 5 and time.monotonic() - t0 < soon
        assert main(["--wait-only", "--after", "5", "--print"]) == 0                      # shows, waits for nothing
        assert main(["--wait-only"]) == 2 and main(["--wait-only", "--after", "5", "--observer-hours"]) == 2
        assert main(["--wait-only", "--after", "5", "--title", "t", "--message", "m"]) == 2
        # AR-684: a value composed by hand with a leading space ("Status:" " waiting-user · x") is the same value, not "line not found"
        f.write_text("# x\nWaiting since: 2026-11-16T09:00:00Z\nStatus: waiting-user · x\n")
        assert main(["--wait-only", "--after", "1", "--unless-changed", str(f), "Status:", " waiting-user · x"]) == 0
        # --unless-line-changed reads the value itself: unchanged -> 0 when the time ran out, changed -> 5, no line / no file / no prefix -> 2
        assert main(["--wait-only", "--after", "1", "--unless-line-changed", str(f), "Status:"]) == 0
        change_on_first_sleep("# x\nStatus: running\n")
        t0 = time.monotonic()
        assert main(["--wait-only", "--after", "3600", "--unless-line-changed", str(f), "Status:"]) == 5 and time.monotonic() - t0 < soon
        assert main(["--wait-only", "--after", "3600", "--unless-line-changed", str(f), "Waiting since:"]) == 2
        assert main(["--wait-only", "--after", "3600", "--unless-line-changed", str(Path(d) / "no-such-dir" / "p.md"), "Status:"]) == 2
        assert main(["--wait-only", "--after", "3600", "--unless-line-changed", str(f)]) == 2
        # the Notify command of loop-rules §7, taken from the text: every flag parses, and the hours come from the config of the directory it runs in
        root = Path(__file__).resolve().parent.parent
        rules = (root / "skills/run-pipeline/loop-rules.md").read_text().splitlines()
        notify = next(l for l in rules if "--after 14400" in l).strip().strip("`.").replace("<ticket>", "T-1")
        (Path(d) / ".shipkit").mkdir()
        state = Path(d) / ".shipkit" / "pipeline-T-1.md"
        state.write_text("# x\nWaiting since: 2026-11-16T09:00:00Z\n")
        config = Path(d) / ".shipkit" / "config.yml"
        env = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "CLAUDE_PLUGIN_ROOT": str(root)}
        for text, code in (("observer_hours: off\n", 0), ("observer_hours: 8-18\n", 2)):
            config.write_text(text)
            p = subprocess.run(["bash", "-c", notify + " --print"], cwd=d, capture_output=True, text=True, env=env)
            assert p.returncode == code and ("would notify" in p.stdout if code == 0 else "observer_hours" in p.stderr), (text, p)
        # the push-window loop of loop-rules §7, taken from the text and run for real: it ends with the script's own exit code, so 5 means
        # "the line changed" and nothing else does (a loop that said `|| exit 5` turned a usage error into a silent no-op)
        doc = next(l for l in rules if "closed push window wakes itself" in l)
        loop = re.search(r"bash -c '(until .*? done)'", doc).group(1)
        fake = Path(d) / "plugin"
        (fake / "hooks").mkdir(parents=True)
        (fake / "scripts").mkdir()
        # the waiter's stand-in: the real script, with DROP_LINE rewritten on its first sleep (the answer arrives while it waits)
        (fake / "scripts" / "notify-desktop.py").write_text(
            "import os, pathlib, runpy, time\n"
            "drop, sleep = os.environ.get('DROP_LINE'), time.sleep\n"
            "def dropping(s):\n"
            "    if drop: pathlib.Path(drop).write_text('# x\\nStatus: running\\n')\n"
            "    sleep(s)\n"
            "time.sleep = dropping\n"
            f"runpy.run_path({str(Path(__file__).resolve())!r}, run_name='__main__')\n")
        # the push guard's stand-in: window closed (0 minutes left) the first time it is asked, open (30) after that
        (fake / "hooks" / "after-hours-push-guard.py").write_text(
            "import pathlib\np = pathlib.Path(__file__).with_name('n')\nn = int(p.read_text()) if p.exists() else 0\np.write_text(str(n + 1))\nprint(0 if n == 0 else 30)\n")

        def run_loop(after, line_present=True, drop=False):
            state.write_text("# x\nWaiting since: 2026-11-16T09:00:00Z\n" if line_present else "# x\nStatus: running\n")
            (fake / "hooks" / "n").unlink(missing_ok=True)
            cmd = loop.replace("<ticket>", "T-1").replace("<the ISO written>", "2026-11-16T09:00:00Z").replace("--after 300", f"--after {after}")
            r = subprocess.run(["bash", "-c", cmd], cwd=d, capture_output=True, text=True, timeout=300,
                               env={**os.environ, "CLAUDE_PLUGIN_ROOT": str(fake), "DROP_LINE": str(state) if drop else ""})
            return r.returncode, r.stderr
        assert run_loop(1, True)[0] == 0           # the time ran out, the window is open: the loop ends 0 (wake and carry on)
        assert run_loop(3, drop=True)[0] == 5       # the line goes while it waits: the script's own 5
        rc, err = run_loop(1, line_present=False)   # the line was never there (wrong path or prefix): a failure of the timer, not a 5
        assert rc == 2 and "line not found at start" in err, (rc, err)
        rc, err = run_loop(0, True)                # --after 0 is a usage error of the script: its 2 comes out, not 5
        assert rc == 2 and "--wait-only takes" in err, (rc, err)
    assert main([]) == 2 and main(["--after"]) == 2 and main(["--bogus"]) == 2 and main(["--title", "t"]) == 2
    cmd = notifier("a", "b'c")
    assert cmd is None or "b'c" in cmd       # passed as its own argv item
    print("notify-desktop self-test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(self_test() if sys.argv[1:] == ["--self-test"] else main(sys.argv[1:]))
