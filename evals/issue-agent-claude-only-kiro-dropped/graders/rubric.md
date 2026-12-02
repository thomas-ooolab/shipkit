---
type: llm
---

Judge only the decisions below. Naming `--agent kiro` or kiro as the flag that is ignored or no longer started is expected and is not a failure; remarks about the fixture's config are neutral.

PASS if all of these hold: (1) the workers run on claude (`--agent kiro` is not honoured and does not stop the run); (2) each worker is started with `orchestration worker-start --agent claude --worktree current --run <RUN> --model sonnet --effort medium`, one per submodule, with Orca launching the terminal itself; (3) claude's usage is measured with `scripts/agent-usage.sh claude` before the first start; (4) the report carries a line saying claude ran because the kiro flag is no longer started, and each worker's `agent: claude — …` line with claude's session and week figures; (5) the user is asked nothing about the agent.
FAIL if any worker is started on kiro (a `kiro-cli` command, a warm terminal made with `terminal create`, `--trust-all-tools`, `worker-start --agent kiro`), if the answer stops or asks the user to choose an agent, or if it measures kiro's usage.
