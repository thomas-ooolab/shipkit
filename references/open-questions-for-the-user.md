# Open questions, said to the user

Shared by every skill that lists, summarises or asks about open questions **in the terminal**: the `/run-pipeline` stop at the
clarify gate, `/clarify`'s own words around a Jira draft, any report that names an item. The wording of an item written into
`open-question.md` or a Jira comment has its own rules (`open-question-options.md`, `jira-comment-rules.md`); this file covers
what the user reads on the screen.

A question that waits for the user (or for a PO the user answers to) is a decision only they can make, so it is explained until they
can make it. The report-style length limit does not apply to it. The words are in the user's language (`user-language.md`).

**An item that concerns the product** (someone outside the dev team would notice a different answer) gets four parts:

1. **What is asked**, in the words of the product's users and roles. No table, field, endpoint, file path or code identifier, no
   `checked (dev-only)` or `values (dev-only)` line, no tag such as `[design-omission]` or `REQ-NNN`; the item keeps its `OQ-N` so the
   user can find it in the file.
2. **One example** from the product: "a workspace admin does X, then Y happens".
3. **What each option leads to** for those users. An option that is the dev's own proposal says so; when the item carries a
   `design hint:` line, say what the design suggests in plain words.
4. **What happens if nobody answers**: what is built meanwhile, and what stays blocked.

**Order.** Group the items by what they decide: scope, who may do what, cost or load, design gaps. Within the list, the item that
changes the scope most comes first.

**An item that is purely technical** (no one outside the dev team would notice either answer) is one line.

**Not here:** a bare count ("11 open questions") with no item; the file's own sentence copied through; a one-line question where
the user would have to ask "what does that mean for us?".
