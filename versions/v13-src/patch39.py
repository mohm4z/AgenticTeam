# v3.9 (Codex round 12): exact, counted replacements on the model. A step's edit is bounded to the step whose title it names, so it
# cannot land in another step. Usage: python patch39.py <src dir>
import sys, io, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]

def step_span(t, title):
    a = t.find('{t:"' + title)
    if a < 0 or t.count('{t:"' + title) != 1: raise SystemExit(f"step {title!r}: found {t.count('{t:\"' + title)}")
    b = t.find('\n {t:"', a + 1)
    return a, (b if b > 0 else len(t))

def apply(fn, glob, steps):
    p = SRC + "/" + fn
    t = io.open(p, encoding="utf-8").read()
    for i, r in enumerate(glob, 1):
        o, n = r[0], r[1]; k = r[2] if len(r) > 2 else 1
        c = t.count(o)
        if c != k: raise SystemExit(f"{fn} #{i}: expected {k}, found {c}: {o[:100]!r}")
        t = t.replace(o, n)
    for i, (title, o, n) in enumerate(steps, 1):
        a, b = step_span(t, title)
        seg = t[a:b]; c = seg.count(o)
        if c != 1: raise SystemExit(f"{fn} step #{i} {title[:30]!r}: expected 1 inside the step, found {c}: {o[:90]!r}")
        t = t[:a] + seg.replace(o, n) + t[b:]
    io.open(p, "w", encoding="utf-8", newline="").write(t)
    print(f"{fn}: {len(glob)} replacements, {len(steps)} step-bound")

T5, T6, T7, T8 = "The SA designs the solution", "Argue the design", "The design is baselined on main", "The lead splits the Feature"
T13, T14, T15, T16 = "Sync, verify and self-review", "Push and open the PR into sprint/07", "Review: the lead, with Codex", "The lead merges; the pipeline"
T19, T21, T23 = "Their PRs take their turns", "Bugfix: the short loop back", "Freeze: release/1.8"
T26, T27, T28, T29 = "The prerelease fix on release/1.8", "QA clears rc.2", "Pre-production: regression", "GRC: the digest"
T31, T32, T33 = "Production release", "Post-release health", "If production breaks"

glob = [
 # R9 #1 and R11 #1 · the record frozen at the push, posted after the PR opens; the description re-read before completion
 ("at the push the launcher posts the publication record (both digests and the claim generation, bound to the item, the source SHA and the target) as a PR status under its own service identity, which the agent cannot write, and the protected gate checks it against the current PR description before completion.",
  "at the push the launcher freezes and journals the publication record (both digests and the claim generation); after the PR opens, its status-only publisher posts it as a required PR status under its own service identity, which the agent cannot write, bound to the PR, its iteration, the item, the source SHA and the target, and attaches verify.json to the PR validation run as a protected artifact; the PR stays pending until both verify, and the protected completion path re-reads the PR description, the claim and the evidence immediately before it completes."),
 ("(the claim generation and verify.json's digest go into the launcher's publication record at the push, never into the report)",
  "(the claim generation and verify.json's digest go only into the launcher's publication record, frozen at the push and posted after the PR opens, never into the report)"),
 ("for any source branch that names a claimed item, hotfix/* included,", "for any source branch that names a claimed item, docs/* and hotfix/* included (a docs branch's record is the design attestation),"),
 # R9 #4 and new 1 · the build manifest, the deployment envelope, deploy-gate's check
 ("records its run id and tree in the release manifest, checked again at every later promotion, production included;",
  "records its run id and tree in the candidate's immutable build manifest, which deploy-gate's manifest check reads before the first deployment and at every promotion, production included;"),
 ('"deploy-gate — one deployment at a time per environment, the artifact by digest, its owner named"',
  '"deploy-gate — one deployment at a time per environment, the artifact by digest, its owner named; its protected, fail-closed manifest check, before a candidate\'s first deployment and at every promotion, resolves the trusted run id, the PASS, the candidate tree and the suite identity from the build manifest, and in production compares the deployment envelope\'s target, flags, configuration, window and change record with their own sources; its protected rollback mode, under the recorded rollback authorization, passes the known-good build manifest"'),
 # R9 #17 · the digest joins by receipt ids
 ("then follows each one's release manifest, whose included items and merges the protected release job writes, to the items and their earlier merges, and reads each incident's failed deployment receipt and restoring receipt,",
  "then follows each receipt's build manifest id to the items and merges the protected release job wrote for every candidate, and joins each incident by its receipt ids, its detection time and its dated restoration signal,"),
 # R9 #3 and new 5 · quota deferral for an ordinary item's hunt only
 ("Which reviews an item needs comes from the launcher's one decision table; a non-small item's hunt waits too, unless the lead defers it on the item with the reason; a deferred hunt is recorded, never counted as done.",
  "Which reviews an item needs comes from the launcher's decision table: a risk item's argue and hunt wait; only an ordinary item's hunt may be deferred, by the lead on the item with the reason; a small item has no Codex stage; a deferred hunt is recorded, never counted as done."),
 # new 6 · publish never retires live or landed work
 ("stopping on a different one for a reviewed amendment and retiring a child whose key left the split explicitly, and journals each approved payload, remote id and revision before a resume)",
  "stopping on a different one for a reviewed amendment, retiring a child whose key left the split explicitly but stopping instead, for the lead to reconcile, when that child has a live claim, an open PR or landed work, whose history stays under a superseding disposition that counts as closed for the Feature, and journals each approved payload, remote id and revision before a resume)"),
 # R9 #8 and new 7 · the * matcher by tool and method; no research tools in the writer
 ("a research call (the Learn MCP, web search or fetch) whose actual arguments carry a listed project identifier;",
  "a research call, matched on the * hook by tool and method (the Learn MCP, WebSearch, WebFetch), whose actual arguments carry a listed project identifier;"),
 ("and PreToolUse checks the actual arguments of each research call (the Learn MCP, web search and fetch) against the project's identifier list before it is sent, while an authorised project read and a local prompt may name the project",
  "and the * PreToolUse hook matches each research call by tool and method (the Learn MCP, WebSearch, WebFetch) and checks its actual arguments against the project's identifier list before it is sent, while an authorised project read and a local prompt may name the project; the writer has no research tools and asks this profile through a sanitized, person-approved brief"),
 ("item the launcher runs the pinned generator for it), Playwright MCP, Microsoft Learn MCP\"",
  "item the launcher runs the pinned generator for it), Playwright MCP; no Learn MCP, web search or fetch: research goes to the clean research profile through a sanitized, person-approved brief\""),
 ('"documentation lookup for .NET, Azure and the platform; a question names the technology, never the project"',
  '"documentation lookup for .NET, Azure and the platform, from the clean research profile, never the writer\'s session; a question names the technology, never the project"'),
 # R11 rules row 1 · the cap in the report
 ("stale-claim-report — claims without a checkpoint", "stale-claim-report — claims without a checkpoint, and every assignee with two active claims and no recorded lead exception (grouped by assignee; a fixture makes two fresh claims)"),
 # rules row 5 · holder pairs
 ("every project rule a machine can check gets a stable id, a guard test and a failing fixture, recorded at design sign-off and implemented by a claimed writer task",
  "every project rule gets a stable id and the holder the holder table names, a guard test with a failing fixture where a machine can check it, recorded at design sign-off and implemented by a claimed writer task"),
 ("a test fails when a rule id is missing from the rules file, its detail file or the holder table, or a guard-held id is missing from the catalogue;",
  "a test fails when a declared rule-to-holder pair is missing from the rules file, its detail file, the holder table or the catalogue (a fixture removes one of two guards mapped to one id);"),
 # rules rows 4 and 6 · the shim by hash; the sync commit's id
 ("checks the staged paths in the local index, merges the base in and refuses", "checks the staged paths in the local index, merges the base in with the item id in the merge commit's message and refuses"),
 ("so a PR that edits it changes nothing either executes;", "so a PR that edits it changes nothing either executes; the protected validation matches ./verify to its approved form by hash, never executing it, and a PASS from ./verify is never admissible;"),
 # R10 #8 · one predicate, on both paths
 ("removes a worktree only when it is unclaimed, its evidence is archived, and its change is merged or a disposition is recorded that accounts for its local commits, dirty and untracked changes and recovery checkpoints; age alone never qualifies",
  "removes a worktree only when it is unclaimed, its evidence is archived, and either its landing accounts for every local commit, dirty and untracked change and recovery checkpoint or a recorded salvage or discard disposition does; a merge alone or age alone never qualifies"),
 # R10 #6 · the GRC gate needs the record of unresolved findings
 ("the compliance evidence attached, every exception with an expiry.",
  "the compliance evidence attached, every exception with an expiry, and the digest-bound record of unresolved findings (owner, missing evidence, the officer's disposition) attached; a material one without a disposition blocks."),
 # R10 #5 · the SA may write the Feature's baseline spec
 ("PreToolUse: writes allowed only under docs/adr, and under contracts/ only on the design-baseline docs branch",
  "PreToolUse: writes allowed only under docs/adr and specs/<feature>/SPEC.md, and under contracts/ only on the design-baseline docs branch"),
 # new 4 · applicability in the manifest
 ("compares the guards it executed with the approved manifest, so a skipped or removed one fails",
  "compares the guards it executed with the approved manifest, which carries each guard's applicability predicate, the runner deriving not applicable from the diff itself, so a skipped, removed or wrongly omitted one fails"),
 # found in passing · step 15's monitor still said the data tag
 ("Codex in the slot (data tag)", "Codex in the slot (migration tag)"),
]

steps = [
 # R10 #5 · the Feature's baseline spec produced, argued and merged
 (T5, "PreToolUse: writes only under docs/adr and contracts/, on docs/1205-cancel-design only", "PreToolUse: writes only under docs/adr, contracts/ and specs/<feature>/SPEC.md, on docs/1205-cancel-design only"),
 (T5, "The SA edits and owns the design.", "The SA edits and owns the design, and writes the Feature's baseline specs/<feature>/SPEC.md."),
 (T5, "design.md, ADR-031, the contract diff,", "design.md, ADR-031, specs/<feature>/SPEC.md, the contract diff,"),
 (T5, "the contracts/ write holds on that branch only", "the contracts/ and specs/<feature>/SPEC.md writes hold on that branch only"),
 (T6, "argue-plan sends the design, the story and the contract to Codex", "argue-plan sends the design, the Feature's baseline SPEC.md, the story and the contract to Codex"),
 (T6, "for every other item the launcher's one decision table says which spec review, hunt or deferral applies, and only the lead may defer, on the item.",
  "for an ordinary item the decision table lets only the lead defer the hunt, on the item; a small item has no Codex stage."),
 (T7, "ADR-031 and the unreleased contract change on main @ 5d0b7f1;", "ADR-031, specs/<feature>/SPEC.md and the unreleased contract change on main @ 5d0b7f1;"),
 # new 3 · the design attestation
 (T7, "PR 37's sign-off carries the SA's guard list:",
  "The launcher posts PR 37's design attestation as its required status, claim-bound to AB#1205: the argue verdict's digest, the baseline files' digests and the schema and compatibility proof; no branch prefix is exempt from the claimed-item checks. PR 37's sign-off carries the SA's guard list:"),
 # R9 #7 and new 6
 (T8, "The guard on the SA's list is owned by 1210: its acceptance includes the guard's first protected pass, linked to the guard id, and the Feature closes only after it.",
  "The guard on the SA's list is owned by 1210: its published acceptance names the guard id and the guard's first protected PASS on PR 44's reviewed revision; 1210 and the Feature close only with that receipt. A dropped key whose child has a live claim, an open PR or landed work stops publish for the lead to reconcile; landed history stays under a superseding disposition, which counts as closed."),
 # R11 #6 · the blind reviewer leaves step 13
 (T13, 'act:["d3","d3crit","d3rev","d3ver","prvL"],e:[["d3crit","d3rev"],["d3rev","d3"],["d3ver","d3"],["prvL","lead"]]',
  'act:["d3","d3crit","d3rev","d3ver"],e:[["d3crit","d3rev"],["d3rev","d3"],["d3ver","d3"]]'),
 # R9 #11 · the protected runner issues the PASS
 (T13, "verify runs the repository's one command on the tests test-select chooses, the guard tests always among them.",
  "The launcher's protected runner runs the pinned entry point directly on the tests test-select chooses, the guard tests always among them where their applicability predicate holds, and issues the PASS; ./verify is the person's convenience command and never a source of an admissible PASS."),
 # R11 #5 · journaled before the push, posted once the PR opens
 (T13, "an unresolved material one opened as a blocking PR thread that waits for a test or the lead's disposition against the reviewed revision;",
  "an unresolved material one journaled by finding id before the push and posted as a blocking thread once the PR opens;"),
 (T13, "or unresolved and opened as a blocking PR thread;", "or unresolved and journaled for its blocking PR thread;"),
 # R11 #1 · frozen at the push, posted after the PR opens
 (T13, "writes the publication record (the frozen report's and verify.json's digests and the bound claim generation, for item 1212, its source SHA and the target sprint/07) and posts it as a PR status under its own service identity; the report itself is not touched.",
  "freezes and journals the publication record (the frozen report's and verify.json's digests and the bound claim generation, for item 1212, its source SHA and the target sprint/07), posted after PR 41 opens (step 14); the report itself is not touched."),
 (T14, "opens the PR into sprint/07 with the evidence report;",
  "opens the PR into sprint/07 with the evidence report; once PR 41 exists, the launcher's status-only publisher posts the journaled publication record as the required status, its context and issuer named, bound to PR 41 and its iteration, attaches verify.json to validation #41 as a protected artifact and posts any journaled hunt finding as a blocking thread by its finding id; PR 41 stays pending until the record and the file verify;"),
 (T14, "before completion it re-reads the current description's digest, even when the source SHA is unchanged.",
  "immediately before completion it re-reads the current description, the claim and the evidence, even when both SHAs are unchanged (a fixture edits only the description of a green PR, and completion is refused)."),
 (T16, "the evidence and the exact source and target SHA.",
  "the evidence and the exact source and target SHA. The merge gate compares the hunt journal with PR 41's threads, each with current-revision evidence or the lead's disposition, and the protected completion path re-reads the description, the claim and the evidence immediately before it completes."),
 # R9 #7 · the guard's receipt on PR 44
 (T19, "Dev 2 proves the UI against the live API now, not the mock.",
  "Dev 2 proves the UI against the live API now, not the mock. PR 44's merge turn records the guard's first protected PASS on its reviewed revision 3d1c7e9, the receipt 1210's acceptance names."),
 (T19, "1210 and 1211 merged in order and proved on Test by their owners.", "1210 and 1211 merged in order and proved on Test by their owners; the guard's first protected PASS recorded on PR 44."),
 # R11 #6 · the blind reviewer in step 21
 (T21, '"lead","test","tq","ba"]', '"lead","prvL","test","tq","ba"]'),
 (T21, '["ci","test"],["test","ba"]]', '["ci","test"],["test","ba"],["prvL","lead"]]'),
 (T21, "Dev 1 and Dev 2 close their tasks with the proof.", "Dev 1 and Dev 2 close their tasks with the proof, 1210's close also checking the guard's receipt."),
 # R9 #4 and new 1 · the build manifest before the first deployment, and at every promotion
 (T23, "records its digest and SBOM, and deploys it to the SIT/QA environment through the migration gate. The protected release job writes rc.1's manifest with the included items and their merges and PR 52's protected full-suite receipt (its run id and tree), which every later promotion checks.",
  "records its digest and SBOM, and the protected release job writes rc.1's immutable build manifest: the source commit 1f6c2d8 and its Git tree as separate fields, the digest, the SBOM, the included items and their merges, and PR 52's protected full-suite receipt (its run id and tree). deploy-gate's manifest check passes on it before the first deployment, and the pipeline deploys rc.1 to the SIT/QA environment through the migration gate."),
 (T26, "rc.2 reruns the required SIT checks and the protected full suite on its exact tree, and goes back to QA.",
  "rc.2 reruns the required SIT checks and the protected full suite on its exact tree; the protected release job writes rc.2's build manifest with its items, merges and that receipt, deploy-gate's manifest check passes before its SIT deployment, and it goes back to QA."),
 (T27, "The same artifact is promoted to UAT.", "deploy-gate's manifest check passes and the same artifact is promoted to UAT."),
 (T28, "The same artifact deploys to pre-production.", "deploy-gate's manifest check passes and the same artifact deploys to pre-production."),
 # new 2 · the protected rollback mode, rehearsed
 (T28, "rollback-plan: redeploy the known-good manifest v1.7.2's deployment receipt records (sha256:9d0b…, its bundle, flag and configuration revision), 6 minutes, the expansion stays;",
  "rollback-plan: redeploy, through deploy-gate's protected rollback mode under the recorded rollback authorization, the known-good build manifest v1.7.2's deployment receipt names (sha256:9d0b…, its bundle, flag and configuration revision, the schema kept), 6 minutes, the expansion stays; the rollback mode is rehearsed here with the new gate;"),
 (T29, "rc.3's tree d410c9e has its protected full-suite pass, the run id and tree in its release manifest, before its first promotion;",
  "rc.3's source commit d410c9e and its tree have their protected full-suite pass, the run id and tree in rc.3's build manifest with its items and merges, checked by deploy-gate before its first promotion;"),
 # new 5 · PR 58 is ordinary: its hunt runs
 (T29, "then the standard review; fix-only PR 60", "then the standard review and, PR 58 being an ordinary change (a dependency upgrade, not small), its row-4 hunt by the Codex critic before the merge; fix-only PR 60"),
 (T31, "The pipeline reads only the run's manifest (source d410c9e, sha256:5be2…, bundle sha256:71aa…, flags r14, prod config r9, target prod), fixed when the run is queued and read-only to the stage:",
  "The pipeline reads only rc.3's build manifest (source commit d410c9e and its tree, sha256:5be2…, bundle sha256:71aa…, the items and the full-suite receipt) and the deployment envelope written after CR-0412's authorization (flags r14, prod config r9, target prod, the window, CR-0412), both immutable and read-only to the stage:"),
 (T31, "writes the deployment receipt DR-0412 once on the release item", "writes the deployment receipt DR-0412, carrying both records' ids, once on the release item"),
 (T31, "with the run's manifest and refuses a missing, mismatched or expired item, or a manifest without the candidate tree's protected full-suite receipt.",
  "with the build manifest and the deployment envelope, each field against its own source of truth, and refuses a missing, mismatched or expired item, or a build manifest without the candidate tree's protected full-suite receipt."),
 (T31, "only from that checked manifest.", "only from those checked records."),
 (T32, "after every child is closed and the change is live.", "after every child is closed, 1210 with the guard's receipt, and the change is live."),
 # R9 #17 · the incident's ids; new 5 · the hotfix routes by the table
 (T33, "its restoration signal shows the service restored at 18:05, and AB#1260 records the failed deployment's receipt DR-0412 and the restoring receipt DR-0413, which the digest reads,",
  "its restoration signal shows the service restored at 18:05; AB#1260 records the detection time, that dated restoration signal and both receipt ids, DR-0412 for the deployment live at the failure and DR-0413 for the restoring one, by which the digest joins it,"),
 (T33, "(a stale-generation fixture on a hotfix/* branch is among the factory's tests);",
  "(a stale-generation fixture on a hotfix/* branch is among the factory's tests), and the decision table routes it like any change: a timeout fix is ordinary, so its row-4 hunt runs;"),
 (T33, "its run id and tree in the release manifest and checked at every later promotion,", "its run id and tree in its build manifest, which deploy-gate checks before its first deployment and at every later promotion,"),
 (T33, "an emergency change record CR-0413 with its own manifest and window", "an emergency change record CR-0413 with its own deployment envelope and window"),
 (T33, "the GRC re-scan of the new digest", "the GRC re-scan of the new digest with its record of unresolved findings"),
]

if __name__ == "__main__":
    apply("data.js", glob, steps)
    apply("shell.html", [("live 3D offices · v3.8", "live 3D offices · v3.9")], [])
