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
   - no secret, no personal value in code, tests or logs; a contract change is additive;
   - before reading changed `.cs` files, run `.claude/skills/analyzing-dotnet-performance/SKILL.md` and
     `.claude/skills/optimizing-ef-core-queries/SKILL.md` over them;
   - no client content hidden instead of removed (markup kept behind `hidden`, `display: none` or `aria-hidden`).
   Optional second opinion: Codex on the diff, when the change is risky (`.claude/skills/argue-plan/codex.md`).
3. **Problems:** write each as a PR comment (file, line, what is wrong, what would fix it) and tell the developer; they fix and run
   `factory finish` again. Review the new iteration the same way.
4. **Good, and the PR's checks green** (its build and the `factory/publication` status): `factory merge <pr>` — your approval, then the completer re-checks everything and squash-merges; the PR's tasks are marked
   landed. It prints the result; a refusal names its reason (read the PR's `factory/completion` status).
5. Tell the developers whose tasks waited for this one that they can start.

## Before the code: the plan

A developer sends the task's lane spec when it passes `factory spec-check --kind lane` and has been argued. Read what a user would
see, and the AMENDMENTS. Good: `factory approve-plan <id> --spec <SPEC.md> --by <your name>` records your approval bound to that
exact spec; any later change to the spec closes the coder's gate until you approve again. A Bug needs no plan approval.

## Several tasks together: the gate

To check tasks together before merging their pull requests: `factory gate <name> --pc <pc> --repo <repo> --base origin/<integration>`
cuts a gate worktree; `factory gate-merge <name> --pc <pc> --ref origin/<task branch>` merges one at a time (the commit
before each is recorded in `<name>.json`); then CHECK once in the gate. `factory sync --worktree <integration worktree>`
brings the main branch into the integration branch (fast-forward or one merge); the push stays yours.

## Never

- Merge with a failing check or by overriding a policy; approve a PR you have not read.
