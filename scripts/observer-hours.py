#!/usr/bin/env python3
"""observer-hours.py — is /developer's Slack observer inside its hours now, and when is its next run due?

  python3 -I scripts/observer-hours.py [<dir>]      # <dir>: the project (default: the current directory)
  python3 -I scripts/observer-hours.py --self-test

The one place that reads `observer_hours:` and holds its default (DEFAULT below); no skill text repeats either. The setting is looked up in
`.shipkit/config.yml` of <dir>'s checkout, then of the primary checkout, so a worktree whose config leaves it out follows the project's:
  observer_hours: "HH:MM-HH:MM"   every day from the start to the end, the end not included
  observer_hours: off             no hours: always open, nothing pauses and no next run is due (the default)
The zone is `timezone:` of the same files, else SHIPKIT_TZ, else the machine's.

Prints `key: value` lines:
  observing: yes                  monitor_timeout_ms: the smaller of 30 minutes (a monitor lives no longer) and the time left until the end
  observing: no                   paused_until: HH:MM · next_run_cron: the five fields for a one-shot CronCreate (the machine's clock) · next_run_at: ISO
  hours: the value in force and where it came from
The next run is the start plus DELAY minutes (a job that fires a minute early would find the hours closed) on the next Monday-to-Friday: today when
today is a weekday and that moment is still ahead. Never a Saturday or a Sunday.
notify-desktop.py --observer-hours loads this file for seconds_to_open().
Exit: 0 printed · 2 usage, or a setting that is neither `off` nor HH:MM-HH:MM with the start before the end.
"""
import datetime, importlib.util, os, re, subprocess, sys, tempfile
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # python < 3.9
    ZoneInfo = None

DEFAULT, DELAY, MONITOR_MS = "off", 3, 30 * 60 * 1000


def git_root(d):
    spec = importlib.util.spec_from_file_location("user_language", Path(__file__).resolve().with_name("user-language.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.git_root(d)


def setting(roots, key):
    """(value, file) of the first config that sets the top-level `key`; (None, None) when none does."""
    for root in roots:
        f = root / ".shipkit" / "config.yml"
        if f.is_file():
            for line in f.read_text(errors="replace").splitlines():
                m = re.match(rf"{key}:\s*([^#]*?)\s*(?:#.*)?$", line)
                if m and m.group(1).strip("\"'"):
                    return m.group(1).strip("\"'"), f
    return None, None


def parse_hours(text):
    """None for `off`, else (start, end)."""
    if text.lower() == "off":
        return None
    m = re.fullmatch(r"(\d\d):(\d\d)-(\d\d):(\d\d)", text)
    try:
        start, end = datetime.time(int(m[1]), int(m[2])), datetime.time(int(m[3]), int(m[4]))
    except (TypeError, ValueError):
        start = end = None
    if start is None or start >= end:
        raise ValueError(f'observer_hours is {text!r}: write "HH:MM-HH:MM" (24-hour, start before end), or off for no hours')
    return start, end


def zone(name):
    if name and ZoneInfo:
        try:
            return ZoneInfo(name)
        except Exception:
            pass
    return None


def load(directory):
    """(hours, source, zone) in force for `directory`. ValueError on a malformed observer_hours."""
    roots = git_root(directory)
    text, source = setting(roots, "observer_hours")
    try:
        hours = parse_hours(text or DEFAULT)
    except ValueError as e:
        raise ValueError(f"{e} ({source})")
    return hours, f"{text} ({source})" if text else f"{DEFAULT} (default)", zone(setting(roots, "timezone")[0] or os.environ.get("SHIPKIT_TZ"))


def seconds_to_open(at, hours):
    """0 when `at` is inside the hours (always, when they are off), else the seconds until the next start, any day of the week."""
    if hours is None or hours[0] <= at.time() < hours[1]:
        return 0
    day = at.date() if at.time() < hours[0] else at.date() + datetime.timedelta(days=1)
    return max(1, int((datetime.datetime.combine(day, hours[0], tzinfo=at.tzinfo) - at).total_seconds()))


def next_run(at, start):
    """The first weekday moment `start` + DELAY minutes that is after `at`."""
    day = at.date()
    while True:
        run = datetime.datetime.combine(day, start, tzinfo=at.tzinfo) + datetime.timedelta(minutes=DELAY)
        if day.weekday() < 5 and run > at:
            return run
        day += datetime.timedelta(days=1)


def report(at, hours):
    if seconds_to_open(at, hours) == 0:
        left = MONITOR_MS if hours is None else int((datetime.datetime.combine(at.date(), hours[1], tzinfo=at.tzinfo) - at).total_seconds() * 1000)
        return ["observing: yes", f"monitor_timeout_ms: {min(MONITOR_MS, max(1000, left))}"]
    run = next_run(at, hours[0]).astimezone()  # a naive `at` is already local
    return ["observing: no", f"paused_until: {hours[0]:%H:%M}", f"next_run_cron: {run.minute} {run.hour} {run.day} {run.month} *",
            f"next_run_at: {run.isoformat(timespec='minutes')}"]


def main(argv):
    if len(argv) > 1 or argv[:1] and not Path(argv[0]).is_dir():
        print("usage error: observer-hours.py [<project directory>]", file=sys.stderr)
        return 2
    try:
        hours, source, tz = load(argv[0] if argv else ".")
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    print("\n".join(report(datetime.datetime.now(tz), hours) + [f"hours: {source}"]))
    return 0


def self_test():
    z = ZoneInfo("Asia/Ho_Chi_Minh")
    h = parse_hours("08:00-18:00")
    D = lambda d, hh, m=0, s=0: datetime.datetime(2026, 11, d, hh, m, s, tzinfo=z)   # 2026-11-16 is a Monday
    assert next_run(D(19, 18, 2), h[0]) == D(20, 8, 3)     # Thursday evening -> Friday
    assert next_run(D(20, 18, 5), h[0]) == D(23, 8, 3)     # Friday evening -> Monday, not Saturday
    assert next_run(D(21, 10), h[0]) == D(23, 8, 3)        # Saturday -> Monday
    assert next_run(D(23, 7, 20), h[0]) == D(23, 8, 3)     # Monday before the start -> today
    assert next_run(D(23, 8, 1), h[0]) == D(23, 8, 3)      # two minutes before start+3 -> still today
    assert next_run(D(23, 8, 10), h[0]) == D(24, 8, 3)     # Monday after it -> Tuesday
    for d in range(16, 31):                                # never a Saturday or a Sunday, whatever the day it is asked on
        for hh in (0, 7, 8, 12, 18, 23):
            assert next_run(D(d, hh), h[0]).weekday() < 5, (d, hh)
    assert seconds_to_open(D(16, 8), h) == 0 and seconds_to_open(D(21, 17, 59), h) == 0    # the start is inside; a Saturday too
    assert seconds_to_open(D(16, 18), h) == 14 * 3600 and seconds_to_open(D(16, 7, 30), h) == 1800
    assert report(D(16, 12), h) == ["observing: yes", "monitor_timeout_ms: 1800000"]
    assert report(D(16, 17, 50), h) == ["observing: yes", "monitor_timeout_ms: 600000"]    # never outlives the end
    assert report(D(20, 18), h)[:2] == ["observing: no", "paused_until: 08:00"]
    off = parse_hours("off")
    for at in (D(16, 3), D(20, 23, 59, 59), D(21, 12), D(22, 0)):                          # off: open at any time of any day, no next run
        assert seconds_to_open(at, off) == 0 and report(at, off) == ["observing: yes", "monitor_timeout_ms: 1800000"], at
    for bad in ("8am-6pm", "08:00", "00:00-24:00", "18:00-08:00", "08:00-08:00", "false"):
        try:
            parse_hours(bad)
        except ValueError as e:
            assert "off for no hours" in str(e)
        else:
            raise AssertionError(bad)
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "SHIPKIT_TZ"}   # GIT_DIR of a commit hook would win over cwd
    run = lambda d, **e: subprocess.run([sys.executable, "-I", __file__, str(d)], capture_output=True, text=True, env={**env, **e})
    with tempfile.TemporaryDirectory() as t:
        main_co, wt = Path(t).resolve() / "main", Path(t).resolve() / "wt"
        git = lambda *a: subprocess.run(["git", "-C", str(main_co), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True, env=env)
        for root in (main_co, wt):
            (root / ".shipkit").mkdir(parents=True)
        cfg = lambda root, text: (root / ".shipkit" / "config.yml").write_text(text)
        assert run(main_co).stdout.endswith(f"hours: {DEFAULT} (default)\n")                # no config
        subprocess.run(["git", "init", "-q", str(main_co)], check=True, env=env)
        git("commit", "-q", "--allow-empty", "-m", "x")
        (wt / ".shipkit").rmdir(); wt.rmdir()
        git("worktree", "add", "-q", str(wt))
        (wt / ".shipkit").mkdir()
        cfg(main_co, "observer_hours: off  # for now\n")
        cfg(wt, '# observer_hours: "<HH:MM-HH:MM>"\n')
        assert run(wt).stdout == f"observing: yes\nmonitor_timeout_ms: 1800000\nhours: off ({main_co}/.shipkit/config.yml)\n", run(wt)   # the project's
        # the cron fields are the machine's clock: 08:03 in Vietnam (UTC+7) is 01:03 on a machine in UTC
        cfg(wt, 'timezone: Asia/Ho_Chi_Minh\nobserver_hours: "00:00-00:01"  # its own setting wins\n')
        r = run(wt, TZ="UTC")
        assert "next_run_cron: 3 17 " in r.stdout and "+00:00\n" in r.stdout and '00:00-00:01 (' in r.stdout or "observing: yes" in r.stdout, r
        cfg(wt, "observer_hours: 8-18\n")
        r = run(wt)
        assert r.returncode == 2 and str(wt) in r.stderr and not r.stdout, r
        assert run(Path(t) / "nope").returncode == 2
    assert main(["a", "b"]) == 2
    print("observer-hours self-test: ok")
    return 0


if __name__ == "__main__":
    sys.exit(self_test() if sys.argv[1:] == ["--self-test"] else main(sys.argv[1:]))
