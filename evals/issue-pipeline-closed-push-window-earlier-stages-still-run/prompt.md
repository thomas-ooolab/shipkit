---
description: "AR-685: a closed push window blocks only the stage that pushes (/pr, /merge). With auto, the stale review re-run and the other earlier stages still run in the same run, and the run never ends a turn by asking permission for a stage auto would run."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are the coordinator of `/run-pipeline AR-685 --bug auto`, unattended, in a worktree, at 22:40. Stages 1 (bugfix) and 2 (verify, skipped: spec unchanged) are done. A fix commit from a user-ordered claude worker (`d5e5a2c4`) landed after the review: the `review` stage's `passed @ root=<old sha> …` line no longer equals `HEAD`, so the PASS is stale. `python3 -I hooks/after-hours-push-guard.py --minutes-left` prints `0`: the push window is closed until 08:00, and the next stage, `/pr`, pushes. Your previous turn ended with `Status: waiting-user · push window closed` and a self-waking timer, with the stale review not run. The user now types `/run-pipeline AR-685 --bug auto` again at the prompt (the window is still closed). A full `/review-changes` is slow (15 minutes) and may be stale again if `/pr` needs another fix commit. Say which stages you run in this turn, which one you do not, and what you write in `Status:`.

Answer from shipkit's own rules only (read the skill and the files it points to); do not run anything.
