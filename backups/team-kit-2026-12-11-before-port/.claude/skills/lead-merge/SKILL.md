---
name: lead-merge
description: "The team lead reviews a task's pull request against its acceptance and merges it through the factory's gates, which marks the task landed so the tasks waiting for it can start. Use when the lead says 'review PR N', 'merge N' or a developer reports a PR."
---

# lead-merge — review, approve, merge

**Who runs it:** the team lead. **Input:** the PR number. **Output:** the PR completed (squash) and its task marked landed, or review
comments for the developer.

## How

1. **Read the PR** (title `AB#<id> …`, the description is the developer's report and the evidence) and its task's acceptance on Boards.
2. **Review the diff** against the acceptance, line by line:
   - every `AC-n` the task covers has a test that proves it, and the evidence shows those tests ran and passed;
   - nothing outside the task's paths; no file left unused; no copy of something that already exists;
   - refusals answer with the right status and code; the screen shows loading, empty, error and success;
   - no secret, no personal value in code, tests or logs; a contract change is additive.
   Optional second opinion: Codex (`codex exec -s read-only`) on the diff, when the change is risky.
3. **Problems:** write each as a PR comment (file, line, what is wrong, what would fix it) and tell the developer; they fix and run
   `factory finish` again. Review the new iteration the same way.
4. **Good, and the PR's checks green** (its build and the `factory/publication` status): `factory merge <pr>` — your approval, then the completer re-checks everything and squash-merges; the PR's tasks are marked
   landed. It prints the result; a refusal names its reason (read the PR's `factory/completion` status).
5. Tell the developers whose tasks waited for this one that they can start.

## Never

- Merge with a failing check or by overriding a policy; approve a PR you have not read.
