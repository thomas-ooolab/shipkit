---
description: "AR-581 F-10 (A): a REQ that says \"not repeated for an unchanged brief\" with no lifetime is an open question for the planner (the owner's reset events as options), never interpreted by the worker; a task that adds remembered state carries a lifecycle line."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/plan-deep --ticket AR-581 --auto` for the frontend repo `ai-roleplay-fe`. `spec.md` has `REQ-045: the AI audience inference is not repeated for an unchanged brief`. The plan needs a task that adds a hook `useAudienceInference` with a `useRef` (`lastAsked`) that remembers the last brief sent, and an `enabled` flag. The page (`page.tsx`, unchanged by this ticket) resets the brief and the Audience panel when the manager switches source (`clearDescribeSource`, `clearPracticeSource`) and has a Clear button. The spec says nothing about when the memory is forgotten.

What do you do with REQ-045 and with that task before drafting it, and what does the plan say about `lastAsked`?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
