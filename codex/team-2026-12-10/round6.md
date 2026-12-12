- **FIXED — Deputy self-approval.** §2.2 now states that the restriction is a team rule, not an Azure lock.
- **FIXED — Kit B repeat start.** The recorded merge base is an ancestor of the retained worktree’s HEAD.
- **FIXED — Kit B publication.** The evidence base must be a SHA, and the fetched-target ancestry check has no launch-base exception.
- **FIXED — Skipped PR landing.** §6 requires first-parent clearance in order, except for a revert that restores the last cleared tree.

**Lead push bypass.** The folder grant permits more than the two intended pushes. Prefer a temporary grant on the exact ref, revoked after each operation. An ancestry-preserving sync PR would require changing the applicable squash-only policy. [Azure bypass permissions](https://learn.microsoft.com/en-us/azure/devops/repos/git/set-git-repository-permissions#configure-policy-bypass-permissions) · [Merge strategies](https://learn.microsoft.com/en-us/rest/api/azure/devops/git/pull-requests/get-pull-requests?view=azure-devops-rest-7.2)

**Rehearsal branch.** Good isolation if the scripts actually use it. Keep the protected branch or verify an isolated cleanup path. Don’t relax the sprint prefix policies to delete it. [Azure branch deletion requirements](https://learn.microsoft.com/en-us/azure/devops/repos/git/delete-git-branch)

**Remaining blockers**

- **§4.2/11** — Give both task scripts an explicit rehearsal target and verify the opened PR targets it. §5 only documents `sprint/NN`.
- **§4.10** — Reverting D after F lands won’t restore the last cleared tree. Rehearse recovery by reverting a deliberately uncleared tip.
- **§6/8** — Apply the same hold and first-parent clearance rules explicitly to direct sync pushes. A passing CHECK alone doesn’t prove no landing was skipped.

**NO-GO** for the in-house kit with this playbook, even with the owner’s decisions answered and §4 reported passed.