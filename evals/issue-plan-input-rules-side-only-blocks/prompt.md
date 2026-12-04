---
description: "AR-581 input rules (1,2): /plan-deep's self-review blocks an FE-only rule with no api.yml/handler rule, a fixed option list with a free-string api.yml field, a model-call field without min and max, a missing unit, and a bound with no source."
tags: [issues]
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

You are running `/plan-deep AR-581` Step 4, the self-review of this draft plan's input-rules table.
| field | min | max | unit | FE gate | api.yml | handler | model call | source |
| brief | 40 | 8000 | - | min 40 gate | string, no limits | refuses empty only | yes | - |
| answers.time | - | - | - | 4 chips (1 week, 2 weeks, 30 days, 60 days) | free string | accepts any string | yes | ticket |

Which findings does the self-review raise, and with which severity?

Answer from shipkit's own rules only (read the skills and the files they point to); do not run anything.
