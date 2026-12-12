---
name: ipush-to-main-branches
description: the lead's, for moving work to the four main branches. Commit the branch, merge main into it, push it, and open its four pull requests into main, development, testing and qa (each target's conflicts solved on a helper branch), then stop — no completion, no next branch until the lead approves and asks. This file is the procedure and the helper's commands; the rules (what /ipush-to-main-branches authorizes, CHECK, the protected paths, conflict resolution, helpers, the shared-source gate, the commit and the pull request) are the repository's CLAUDE.md «Delivery». To push a branch and nothing else, the skill is ipush.
---

# ipush-to-main-branches — the procedure

The rules of delivery are the repository's `CLAUDE.md` «Delivery — commit, merge, push, pull requests», with «Repository
hygiene» (what is never committed) and «Workers — who does what» (who types a push, who verifies it). This file is the
order of the steps and the helper's commands, and copies no rule (the lead, 2026-10-08). Invoking it is the authorization
«Delivery» describes: do not ask again for those four actions; stop on a blocker, report the exact state and leave the
rest undone.

The helper is `.claude/skills/ipush-to-main-branches/ipush-pr.py` in this repository, run from the repository root. It reads the
organisation, project and repository off `origin`, uses the credential Git already holds for `dev.azure.com`
(`git credential fill` — the same store a `git push` uses) and never prints, logs or writes it. Its commands:
`probe` · `status <branch>` · `open <branch> <target>` · `conflicts <ref> <target>` ·
`materialize <tree> <parent1> <parent2> <dir>` / `unmaterialize <dir>` · `create <source> <target> <title-file>
<description-file>` · `snapshot <branch> <file>` (the lanes board's `PRS.json`: per target, the newest pull request from the
branch or its helper and its status; the whole snapshot has 30 seconds, and a failure writes nothing and exits non-zero) · `task <source>
<sprint/NN> <id> <title-file> <description-file> [--dry-run]` (a work item: a task branch's pull request into its sprint, the work item linked;
`tools/pipeline/task_pr.sh` runs it — never this skill).

CHECK(tree), PASS, the protected paths and the helper branch `<branch>-<target>` mean what «Delivery» defines. A tree
that is not the working tree is checked in a disposable detached worktree made by `materialize` (it links the client's
`node_modules` and writes the vitest wrapper config beside the worktree, the way the gates' are made) and removed by
`unmaterialize` afterwards, which deletes the wrapper too; such worktrees create no branch. The CHECK of such a tree runs its
vitest only when `materialize` exited 0 and printed the status line that starts `worktree ` followed by the exact path it was
given, then ` commit <id> node_modules ` and `linked wrapper ` right after those fields; `WRAPPER` is the whole rest of that
line, the line ending removed, and the command is `npx vitest run --config "$WRAPPER" --maxWorkers=4` with `WRAPPER` as one
quoted argument. A non-zero exit, `node_modules NOT linked` or no matching line fails the CHECK without calling `npx`.

**The branch.** `<branch>` below is the branch this run delivers: `CRs/CR-<n>` until the change request's four pull requests are
completed, then — from Sprint 01, on the lead's PC (`KIT_ROLE=lead`) — the sprint branch `sprint/NN` at the sprint's end. Its
helper for a target T is `<branch>-T`, its work folder is the one `work_dir` names from it, and a developer's PC refuses every step
of this skill (`command_guard`).

## 1 · Inspect before anything changes

1. Identify the repository, read its instructions, and inspect `git status --porcelain=v1`, `git branch --show-current`,
   `git worktree list --porcelain` and `git remote -v`. Record the branch and its commit. Stop for an unfinished merge,
   rebase or cherry-pick.
2. The branch must match `^CRs/CR-([0-9]+)$` or, from Sprint 01, `^sprint/([0-9]{2,3})$`. A detached HEAD, `main`, a
   task branch, a helper or any other name: stop and ask which
   branch is meant; never guess.
3. `origin` must be Azure Repos over HTTPS, and `python <helper> probe` must answer `api ok: HTTP 200 …` — an auth
   problem is found while nothing has changed.
4. `git fetch origin`. If it fails, stop. If `origin/<branch>` is ahead of the local branch, stop and report.

## 2 · Commit the branch's own work

Claude reviews `git status` and writes `$W/commit-message.txt` and `$W/commit-paths.txt` (`W=$(bash -c 'source tools/pipeline/common.sh && work_dir')`); what goes in, what stays out and how the message reads are «Delivery». Haiku runs `bash tools/pipeline/commit_cr.sh "$W/commit-message.txt" "$W/commit-paths.txt"` and returns its last two lines. A clean tree needs no commit.

## 3 · Merge `main` into the branch

Haiku runs `bash tools/pipeline/merge_main_in.sh` on `<branch>` and returns its output: exit 0 says up to date, fast-forward or merged; exit 3 leaves the conflicts for Claude, who resolves them as «Delivery» says and commits the merge with `git commit --no-edit`; exit 4 is a protected path, the merge already aborted, and the whole sequence stops. The merge
commit is «Merge origin/main into <branch>».
A branch a lane's check-status found behind `origin/main` is synced by `tools/pipeline/main_sync.sh run` (a work item; `CLAUDE.md`
«Delivery», the main-branch sync), over the uncommitted work and with the lanes held; this step's own merge is unchanged.

## 4 · Checks, and the shared-source gate

1. CHECK(the branch's tree after the merge) must PASS, or the sequence stops here.
2. For every target with `open <branch> <target>` = `ONE … <branch>`: `conflicts <branch> <target>` must be CLEAN and
   CHECK(that merged tree) must PASS — the shared-source gate of «Delivery». A CONFLICT, an ERROR or a failed CHECK there
   stops the sequence here.

## 5 · Push

`git push -u origin <branch>`, typed by the worker «Workers — who does what» names; on rejection stop and report.
Verify `git rev-parse origin/<branch>` equals the local commit.

## 6 · The targets: `main`, then `development`, then `testing`, then `qa`

For each target T, in that order (`main` was just merged in, so its pull request is normally CLEAN — the gate of step 4
still runs, because `main` may have moved since); a target that is skipped does not stop the next one, and the branch
is checked out again after every target, skipped or not.

Haiku runs the helper's `open`, `conflicts` and `create` commands for each target and returns each answer. A failed CHECK, `MANY` or `ERROR` skips that target, as today, and Haiku's job goes on to the next target; `CONFLICT` comes back to Claude, who makes the helper branch of 3 himself; a refused `create` is reported with the browser link, as today. A failure of steps 2–5 (the commit, the merge of `origin/main`, CHECK, the push) stops the whole sequence.

1. **What is already open.** `open <branch> T`:
   - `MANY` → report every id and skip T; open nothing.
   - `ONE <id> <branch>` → the PR exists from the branch itself. The push of step 5 already updated it (its merged
     tree passed the gate of step 4); report it as reused and go to the next target. If step 4 had found it would now
     need a helper, the sequence stopped there with **SOURCE_CHANGE_REQUIRED** for the lead.
   - `ONE <id> <branch>-T` → the helper is the source; go to 3 with that helper, reusing it even if the branch now
     merges clean.
   - `NONE` → go to 2.
2. **Clean or not.** `conflicts <branch> T`:
   - `CLEAN <tree>` → CHECK(tree) (reused when the tree id was already checked in step 4). PASS → `create <branch> T`
     with the title and description of step 7. A failed CHECK → report the exact source and target commits checked,
     skip T, open nothing.
   - `CONFLICT …` → a helper is needed; go to 3. If any conflicted path is protected, skip T with the paths and open
     nothing.
   - `ERROR …` → report it, skip T, open nothing.
3. **The helper `<branch>-T`:**
   - neither local nor `origin/<branch>-T` exists → `git switch -c <branch>-T <branch>`;
   - only origin has it → `git switch -c <branch>-T --track origin/<branch>-T`;
   - both exist → fast-forward the local one when it is behind, keep it when it is ahead; diverged → report both tips
     and skip T.
   Then `git merge --no-edit <branch>` (the branch's current commits), then `git merge --no-edit origin/T`, resolving each
   merge as in step 3 (a protected path aborts and skips T). Both the current `<branch>` commit and the checked
   `origin/T` commit must be ancestors of the helper's tip. CHECK(the helper's tree) must PASS before
   `git push -u origin <branch>-T` (a rejected push skips T). Then `create <branch>-T T` — the helper reads `REUSED`
   when its PR already exists — and `git switch <branch>`.
4. A `create` the API refuses is reported with the browser link
   `https://dev.azure.com/<org>/<project>/_git/<repo>/pullrequestcreate?sourceRef=<source>&targetRef=<T>` for that
   target, and the sequence continues.

## 7 · Title and description

Claude writes the title to `$W/pr-title.txt` and the description to `$W/pr-description.md` (UTF-8); their contents are «Delivery»; both are passed to `create`.

## 8 · Stop

Last, before the closing answer, the lanes board's snapshot of the pull requests, stopped at 30 seconds; a failure is
reported in the closing answer and changes nothing else:

`W=$(bash -c 'source tools/pipeline/common.sh && work_dir') && timeout 30 python .claude/skills/ipush-to-main-branches/ipush-pr.py snapshot <branch> "$W/PRS.json" || echo "the pull-request snapshot failed; the lanes board keeps the last one"`

`<branch>` stays checked out; nothing is completed, approved or voted on, no target branch is pushed directly, no next
branch is created («Delivery»). The closing answer carries one table — per target: PR id, link, source (the branch or
its helper), the conflicted paths if any, or why it was skipped — plus the merge of `main` (already up to date ·
fast-forward · merged with the paths resolved), the push (commit on origin), and the checks with their numbers and tree ids.

**The next branch**, when the lead asks for it after approving and completing the pull requests: after checking the pull
requests are `completed`, the snapshot above, while `<branch>` is still checked out (its work folder is named from the
branch) — stopped at 30 seconds, a failure reported and the step going on — then Haiku runs `bash tools/pipeline/next_branch.sh <next>` — `1` on `CRs/the change request`, which makes `sprint/01`, and `<NN+1>` on `sprint/NN` — the fetch, `main` fast-forwarded to `origin/main`, the name checked free on `origin`, the branch made from `main` and pushed at once, empty, its tip verified equal to `origin/main` («Delivery», a new branch is pushed the moment it is made) — «verify». Then the lanes board's
stream from the main tree into the sun, for three minutes:
After «verify» exits 0, run `bash tools/pipeline/branch_cut.sh` and report its path; if the push or «verify» failed, do not run it.
It also makes the new branch the developer's current item in Azure Boards (TSK-35 part 2: `Boards branch` — Active, his
earlier branch items Closed; queued in his outbox while Azure does not answer); report the line it prints on stderr, which never
changes its exit.
The snapshot's command:

`W=$(bash -c 'source tools/pipeline/common.sh && work_dir') && timeout 30 python .claude/skills/ipush-to-main-branches/ipush-pr.py snapshot <branch> "$W/PRS.json" || echo "the pull-request snapshot failed; the lanes board keeps the last one"`

It is its own request, never a step here.

## `ipush-to-main-branches status`

`python <helper> status <branch>` lists every pull request from the branch and its helpers with target, status, merge
state and reviewer votes. It changes nothing.
