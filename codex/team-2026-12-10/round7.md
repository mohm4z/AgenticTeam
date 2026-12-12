**A. Round 6 fixes**

- **FIXED — §4, steps 2 and 12.** Rehearsal PRs are opened by hand against `sprint/99-rehearsal`. The kit scripts run only against the real sprint branch.
- **FIXED — §4.10 and §6.5.** Revert the deliberately uncleared tip and lift the hold only when the revert restores the last cleared tree.
- **FIXED — §2.1, §4.11 and §8.** The lead’s push bypass is temporary and scoped to the exact branch. Clearance requires both the previous cleared first parent and the tree that passed CHECK.

**B. Exact name vs. prefix**

Exact names are **weaker**. The folder Deny protects against developers, but the lead can create a new sprint branch at an unintended commit or push to it directly before its policies exist, without a bypass grant. A missed setup leaves that hole open. With the current names, I’d choose the `sprint/` prefix and temporary **Bypass policies when pushing** grants on the exact helper refs. If the kit can move helpers under `carry/`, use the prefix without helper grants. [Azure branch policy scopes](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops) · [Azure bypass permissions](https://learn.microsoft.com/en-us/azure/devops/repos/git/set-git-repository-permissions#configure-policy-bypass-permissions)

**C. Contradictions and Azure behavior**

- **§2.1 / §4.4–5.** **Set PRs to auto-complete on creation by default** is a default, not a prohibition. Under the developer identity, verify Azure refuses both actions after lead approval and that no auto-complete remains queued. [Microsoft release notes](https://learn.microsoft.com/en-us/azure/devops/release-notes/2026/sprint-270-update#auto-complete-pull-requests-by-default)
- **§2.1 / §8.** Carry PRs not specifying a merge type is no reason to omit **Limit merge types**. The lead chooses squash at completion. Keep squash enforced if it’s mandatory. The missing work-item link is a separate issue. [Azure merge-type policy](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies?view=azure-devops#limit-merge-types)
- **§4.7–10 / §6.5 / §8.** §4 assigns A–G to the developer but D must be lead-authored. It also allows New items but expects them to stay Active. Make D lead-authored and activate the items first. Record the rehearsal seed as cleared, clear B, D and F in landing order before G, and link the revert to a work item so it passes the policy.
- **§6.3–5.** The last read before **Complete** is not an atomic check. Use Azure’s recorded landed SHA, not the fetched branch tip, and hold if either its first parent or its tree differs from what was reviewed. The PR iteration ID comes from the separate iterations endpoint. [Azure PR fields](https://learn.microsoft.com/en-us/rest/api/azure/devops/git/pull-requests/update?view=azure-devops-rest-7.1) · [Azure PR iterations](https://learn.microsoft.com/en-us/rest/api/azure/devops/git/pull-request-iterations/list?view=azure-devops-rest-7.1)

**D. Three day-one blockers**

1. Decide who reviews, completes and runs candidate code (D-B through D-D). Apply the actual Azure policies and permissions, then prove the developer denials and lead-only completion with the two identities.
2. Make the corrected rehearsal executable. Record the initial full CHECK, confirm the kit self-check result, and dry-run the preview, clearance and revert steps before the real first task.
3. Restore Development or name a tested substitute for §4.12. Supply the Oracle recipe and prove one developer PC can start the app with `Database__Oracle`.

**Verdict — NO-GO for the full rehearsal as written.** Run the isolated Azure permission probes as preflight, but don’t start §4.12 on `sprint/01` until the rehearsal and deploy prerequisites are in place.