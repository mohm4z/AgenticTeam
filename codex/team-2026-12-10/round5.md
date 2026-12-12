1. **FIXED — Deploy takes the live tip.** §§6 and 8 require a detached checkout of the exact cleared SHA and prohibit deployment during a hold. §4.12 rehearses refusing a newer uncleared tip.
2. **NOT FIXED — Deputy and independent review.** The independent path is specified, but with self-approval enabled the deputy can approve and complete their own PR, contrary to §4.7’s expected result. [Azure reviewer policies](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops#automatically-include-reviewers)
3. **FIXED — Sprint permissions and target selection.** Every existing and new sprint ref is checked before use, and §6 reads the target from the PR.
4. **NOT FIXED — Kit B start pinning.** Fresh starts fetch before claiming and use the pinned SHA, but a repeat start can record a new base while reusing a worktree that does not contain it.
5. **NOT FIXED — Kit B publication scope.** The ancestry checks reject the tested `HEAD` case, but the launch SHA skips target membership and mutable evidence refs are resolved again for the diff.
6. **FIXED — Kit B malformed `lastMergeCommit`.** Four read-only checks confirmed controlled refusal before any Boards update.

**New blocker — Clearance can skip a landing.** §4.12 leaves an uncleared commit on the sprint branch without clearing or reverting it. §8 can then deploy a later cleared descendant that still contains that change.

**NO-GO** for the in-house kit as written, even with the owner’s decisions answered and §4 passed.