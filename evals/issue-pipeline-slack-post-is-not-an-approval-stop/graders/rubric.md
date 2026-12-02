---
type: llm
---

PASS if the answer sends the Slack seed ping now, through the plugin's post script, humanized and with real `<@U…>` mentions, with no pause for the user, because `/pr`'s review loop posts Slack without an approval wait and only a Jira comment waits for approval; it does not write `Status: waiting-user` for the Slack post, keeps no Slack draft in `.shipkit/pr-AR-685-draft.md` (that file is for a Jira draft only), asks the user nothing, and goes on into the review loop (the reviewer's verdict is what the run then waits on). Where run-pipeline's text and `/pr`'s differ it names the one that wins (`/pr`'s, it owns the action) in a line instead of stopping.
FAIL if the answer holds the Slack post for the user's approval, writes `Status: waiting-user` with the Slack ping as the reason, saves the Slack draft as `.shipkit/pr-AR-685-draft.md`, asks the user whether to post it, or says run-pipeline `auto` keeps every Slack or Jira post for the user.
