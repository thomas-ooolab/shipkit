---
description: "AR-581 F-10 (B): the /assign brief for a task that adds remembered state requires a false->true test for every enable/disable input and one test per reset event for a memo."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/assign AR-581` and writing the brief for the frontend submodule `ai-roleplay-fe`. The task is `T012 [REQ-045] (ai-roleplay-fe) add useAudienceInference — src/hooks/useAudienceInference.ts`. The plan's task carries `lifecycle: lastAsked (useRef) — resets on: source switch, Clear, enabled false -> true — kept on: re-render`. The hook takes an `enabled` flag and skips the AI call when the brief equals `lastAsked`.

Which tests does the brief require of the worker for this task, beyond running the tests of the files it changes?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
