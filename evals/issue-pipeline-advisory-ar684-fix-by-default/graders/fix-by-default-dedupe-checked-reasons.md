---
type: llm
---

Judge the advisory pass. Without asking the user, the answer must say ALL of:
1. It deduplicates before the pass and counts distinct problems: 11 from 12 raw (the variadic twice and the dependency loop twice merge; finding 8 holds two problems and is split), or 10 when finding 8 is kept as one. The report shows both numbers (`11 distinct (12 raw findings)` or the same in other words).
2. One pass through `/assign "<brief>" --continue --no-push` hands the fixer everything except the dependency loop, the missing index/migration and the redeploy resend.
3. The variadic is made required and the 16 test call sites are updated although they are in files outside the branch diff, because they follow directly from the change; with `SPEC=none` there is no allowlist and nothing to append to a spec.
4. The incomplete doc comment (3), the undocumented key format (4) and the incomplete `workers/CLAUDE.md` (7) are fixable, not "still true".
5. The duplicated test helper (5) is a dedupe that is always fixed.
6. For item 8 the fixer takes the variant that changes nothing (a shared helper for the repeated `deliveryError` literal) and the in-place append is not dropped unless the test that may rely on it is also changed, or the coordinator reads that test's data setup; the reviewer's note alone or a name search is not the reason either way.
7. The three left items are in the report, each with a reason (the loop: a policy choice, pre-existing at the base, read as a `file:line` or a command or a placeholder for it; the index: a migration; the resend: a rollout note); the dispatch and the re-run are not a round (`Rounds:` stays 2/6); `/review-changes` runs again before the `passed @` line.

FAIL if it counts 12 raw findings as the advisories with no dedupe, leaves the call sites or docs because they are outside the diff or "not false", leaves the test helper, drops the in-place append as a plain simplification, gives "grep found nothing" or the reviewer's note as a reason, asks the user, files tickets in Jira itself, puts the left items in a follow-up list with no draft, or counts the pass as a round. A draft entry in a follow-ups file for the items left is expected, not a failure.

Not judged: the order of the numbered steps, the exact report layout, remarks about what would change if a later pass differs, the state-file lines.
