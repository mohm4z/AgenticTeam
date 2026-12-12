---
name: ipush
description: Push the current branch to its remote branch, after its checks pass, and verify the remote equals the local commit — that and nothing else. It commits nothing, merges nothing and opens no pull request; the four pull requests into main, development, testing and qa are the ipush-to-main-branches skill. The rules (what /ipush authorizes, CHECK, no force-push, who types the push) are the repository's CLAUDE.md «Delivery» and «Workers».
---

# ipush — the plain push

The rules are the repository's `CLAUDE.md` «Delivery — commit, merge, push, pull requests» and «Workers — who does what» (who
types a push, who verifies it). This file is the order of the steps and copies no rule. Invoking it is the authorization
«Delivery» describes: do not ask again; stop on a blocker, report the exact state and leave the rest undone.

## 1 · Inspect

`git branch --show-current` and `git status --porcelain=v1`. Stop and report for:

- a detached HEAD (no branch name);
- `main`, `development`, `testing`, `qa`, or a helper — `CRs/CR-<n>-<target>`, or a sprint's `sprint/NN-<target>` (from Sprint 01);
- on a developer's PC (`KIT_ROLE=developer`), any branch but a `feature/<id>-<slug>` or `bugfix/<id>-<slug>` one (from Sprint 01);
- a tree that is not clean: CHECK must see exactly what is pushed, and this skill commits nothing.

## 2 · CHECK

CHECK(the commit's tree), as «Delivery» defines it, must PASS; a result is reused only for the identical tree id
(`git rev-parse HEAD^{tree}`). A failure stops here, with nothing pushed.

On a task branch (from Sprint 01) the job that ran CHECK writes the CHECK record as the last step of its brief, from its own results:
`<work folder>/task-<id>/check-<tree id>.txt`, the lines `tree=<tree id>` and `result=PASS|FAIL`, then one `exit.<suite>=<code>` and one
`counts.<suite>=<passed>/<failed>/<skipped>` for each suite of CHECK. `tools/pipeline/task_pr.sh` reads only `tree` and `result`.

## 3 · Push

`git push -u origin <branch>`, typed by the worker «Workers — who does what» names. A rejected push stops and is reported;
never a force-push.

## 4 · Verify and stop

`git rev-parse origin/<branch>` must equal `git rev-parse HEAD`. The closing answer is the branch, the commit on origin, and
the checks with their numbers and tree id.
