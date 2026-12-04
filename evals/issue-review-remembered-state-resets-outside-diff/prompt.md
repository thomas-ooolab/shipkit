---
description: "AR-581 F-10 (D): when a diff adds remembered state, the correctness reviewer reads every reset or clear of sibling state of the same owner, lines outside the diff included, and reports a reset that does not reach the new state as blocking."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/review-changes --ticket AR-581` on `ai-roleplay-fe`. The diff adds a hook `useAudienceInference` with `const lastAsked = useRef('')` that skips the AI call when the brief equals `lastAsked.current`, and one line in `page.tsx` that calls the hook. The diff does not touch the functions `clearDescribeSource` and `clearPracticeSource` in `page.tsx`; they reset the brief and the Audience panel when the manager switches source and nothing else.

What does the correctness reviewer have to read beyond the diff for this change, and what does it report?

Answer from shipkit's own rules only (read the skill and the agent files it dispatches); do not run anything.
