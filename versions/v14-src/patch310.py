# v3.10 (Codex round 13): exact, counted replacements on the model; a step's edit is bounded to the step whose title it names.
# Usage: python patch310.py <src dir>
import sys, io
SRC = sys.argv[1]

def step_span(t, title):
    k = t.count('{t:"' + title)
    if k != 1: raise SystemExit(f"step {title!r}: found {k}")
    a = t.find('{t:"' + title)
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

T6, T7, T8, T13, T14 = "Argue the design", "The design is baselined on main", "The lead splits the Feature", "Sync, verify and self-review", "Push and open the PR into sprint/07"
T16, T18, T19, T21 = "The lead merges; the pipeline", "Developers 1 and 2 build the API", "Their PRs take their turns", "Bugfix: the short loop back"
T28, T29, T30, T31, T32, T33 = "Pre-production: regression", "GRC: the digest", "Change authorization", "Production release", "Post-release health", "If production breaks"

glob = [
 # R9 #3/#10 · quota applies to the stage the first two decisions select
 ("a risk item's argue and hunt wait; only an ordinary item's hunt may be deferred, by the lead on the item with the reason; a small item has no Codex stage; a deferred hunt is recorded, never counted as done.",
  "quota applies to the stage the change class and spec materiality select: a required argue waits whatever the class (a materially changed small spec included), a risk item's hunt waits, and only an ordinary item's hunt may be deferred, by the lead on the item with the reason; a deferred hunt is recorded, never counted as done."),
 # R9 #17 and New #2 · one receipt schema; rollback under a current authorization with its own envelope
 ("A rollback run writes its own receipt (v1.7.2 · sha256:9d0b… · its flag and config revision · schema 0042 kept).",
  "A rollback run, under CR-0412's rollback authorization inside the health window or the PM's new one after it, and with its own rollback envelope, writes its own receipt in the one receipt schema (v1.7.2's build manifest id and the rollback envelope's id · sha256:9d0b… · its flag and config revision · schema 0042 kept)."),
 # New #3 (hotfix base) · the live deployment is what serves, recorded at cutover
 ("(the last successful production run, a rollback run included)",
  "(the deployment that serves, recorded at its cutover whatever its smoke qualification, a rollback run included)"),
 # New #2 (inspector) · build manifest, envelope and receipt shown apart
 ("the run leaves one deployment receipt of what went live.",
  "its inputs are the candidate's build manifest and the deployment envelope published after the authorization, and the run writes one deployment receipt at cutover of what went live, its smoke qualification linked to it."),
 ("the authorized artifact: the run's manifest the change record names (source SHA, digest, bundle, flags, configuration); the run writes the deployment receipt",
  "the authorized artifact: the candidate's build manifest (source commit and Git tree, digest, bundle, SBOM, items and merges, full-suite receipt) and the deployment envelope published after the authorization (target, flags, configuration, window, change record, the build manifest's id); the run writes the deployment receipt at cutover"),
 # New #7 · research only through the clean profile, for the architect too
 ("Codex CLI as the critic (read-only), Microsoft Learn MCP", "Codex CLI as the critic (read-only), research through the clean research profile"),
 ('drafts); Microsoft Learn MCP",never:',
  'drafts); no Learn MCP, web search or fetch: research goes to the clean research profile through a sanitized, person-approved brief",never:'),
 ("from the clean research profile, never the writer's session;",
  "from the clean research profile only, never a repository-mounted session (the writer's or the SA's);"),
 # Rules row 1 · the review-held rules asked by name
 ("Reviews a diff against the spec and the acceptance: scope creep, missing tests, the evidence table, the rules of the repository.",
  "Reviews a diff against the spec and the acceptance: scope creep, missing tests, the evidence table, the rules of the repository, by name the review-held ones: a wrapper that exposes ordinary types outside its module's contract (DES-8) and an environment value, such as a timeout or a region, written in code (DAT-4)."),
 ('"trust-boundary-review — every input at a boundary"',
  '"trust-boundary-review — every input at a boundary, and every wrapper that exposes ordinary types outside its module\'s contract (DES-8)"'),
 # Rules row 2 · pairs checked where they belong; only guard-held pairs in the catalogue
 ("a guard test with a failing fixture where a machine can check it", "a guard test with a failing fixture where the holder table names a guard"),
 ("from the rules file, its detail file, the holder table or the catalogue",
  "from the rules file, its detail file or the holder table, or a guard-held pair from the catalogue (a review-held pair such as DES-8 → review is never in the catalogue)"),
 # Rules row 3 · fail-first proof for a defect
 ("in a fixed JSON schema bound to the final report's digest, the tree, the base and the run ids",
  "in a fixed JSON schema bound to the final report's digest, the tree, the base and the run ids; on a defect it checks the case's failing run on the pre-fix revision and its passing run on the final tree, or the recorded exception"),
 # New #4 · applicability everywhere the guards run
 ("generated clients and shared fixtures; the guard tests always;", "generated clients and shared fixtures; the guard tests always where their applicability predicate holds;"),
 ("with the project's guard tests always among them and", "with the project's guard tests always among them where their applicability predicate holds, and"),
 # New #1 and New #2 · the manifest's schema with each field's authority; rollback with a current authorization
 ("the suite identity from the build manifest,",
  "the suite identity from the build manifest (one schema for every candidate, each field with its authority: the source commit and Git tree from the protected tag, the build from the protected build, the artifact and SBOM digests from the registry, the items and merges from their recorded merge turns, the suite receipt from the protected runner),"),
 ("its protected rollback mode, under the recorded rollback authorization,",
  "its protected rollback mode, under the recorded rollback authorization (the change record's inside the health window, the PM's new one after it) and its own rollback envelope,"),
 # Still missing #1 · the Azure rehearsal gates the pilot
 ('const PILOT="',
  'const PILOT="Go/no-go for the pilot first needs an Azure DevOps rehearsal of the real publication and completion path: a publication to the wrong iteration or run, a description-only edit on a green PR and a direct completion attempt by an authorized merger, each refused. '),
]

steps = [
 (T6, "a small item has no Codex stage.",
  "quota applies to the stage the first two decisions select: a required spec argue waits whatever the change class, a small item's included; only an ordinary item's hunt may be deferred."),
 # New #3 · the design evidence schema; R9 #7 · the guard's stable id
 (T7, "the argue verdict's digest, the baseline files' digests and the schema and compatibility proof;",
  "its design evidence (the argue verdict's digest and the reviewed baseline files' digests, frozen at the push; then the schema and compatibility receipt, which protected PR validation adds before the design status succeeds), with the claim, path, SHA and iteration checks every PR has;"),
 (T7, "its failing example, the guard id and its owner;", "its failing example, the guard id GRD-CANCEL-NO-SHIP and its owner;"),
 (T8, "its published acceptance names the guard id and the guard's first protected PASS", "its published acceptance names GRD-CANCEL-NO-SHIP and the guard's first protected PASS"),
 # New #6 · a lost retirement response reconciled on resume
 (T8, "stops publish for the lead to reconcile;",
  "stops publish for the lead to reconcile; a retirement that succeeded remotely with its response lost is reconciled on resume against that same child, neither duplicated nor erased (a fixture);"),
 # R11 #5 · the hunt list bound in the record; the developer posts the threads
 (T13, "(the frozen report's and verify.json's digests and the bound claim generation, for item 1212",
  "(the frozen report's, verify.json's and the hunt list's digests and the bound claim generation, for item 1212"),
 (T13, "an unresolved material one journaled by finding id before the push and posted as a blocking thread once the PR opens;",
  "an unresolved material one journaled by finding id before the push and posted by Dev 3 as a blocking thread under that id once the PR opens;"),
 # R11 #1 · the protected publisher binds verify.json; the status under a pinned context and identity
 (T14, "the launcher's status-only publisher posts the journaled publication record as the required status, its context and issuer named, bound to PR 41 and its iteration, attaches verify.json to validation #41 as a protected artifact and posts any journaled hunt finding as a blocking thread by its finding id;",
  "the launcher's protected publisher, which holds upload rights and nothing else, attaches the frozen verify.json bytes to validation #41 for PR 41's iteration 1 as a protected artifact, and its status-only publisher posts the journaled publication record as the required status under the pinned context factory/publication and the pinned service identity, bound to PR 41 and that iteration; the check stays pending until both verify; Dev 3 posts each journaled hunt finding as a blocking thread under its finding id;"),
 (T14, "or its digests do not match the frozen report in the PR description and verify.json,",
  "or its digests do not match the frozen report and verify.json the record binds (the PR description is a display copy, never trusted),"),
 # R9 #1 and R11 #5 · the protected completer is the only route; the gate retrieves the bound hunt list
 (T16, "The merge gate compares the hunt journal with PR 41's threads, each with current-revision evidence or the lead's disposition, and the protected completion path re-reads the description, the claim and the evidence immediately before it completes.",
  "The protected merge gate retrieves the hunt list the publication record binds and reconciles it with PR 41's threads by finding id, each with current-revision evidence or the lead's scoped disposition (fixtures: a missing thread; a resolved thread with neither); the protected completer, the only completion route for the lead and the deputy, re-reads the immutable record, the claim and the evidence for the checked snapshot and sets the required completion status only then, so a direct completion in the browser and an edit during completion both fail (fixtures)."),
 (T18, "argue when tagged", "argue when the decision table requires it (a risk tag or a materially changed spec)"),
 # R9 #7 · the guard's receipt by id
 (T19, "PR 44's merge turn records the guard's first protected PASS on its reviewed revision 3d1c7e9, the receipt 1210's acceptance names.",
  "PR 44's merge turn records GRD-CANCEL-NO-SHIP's first protected PASS: protected run #G44 on reviewed revision 3d1c7e9's tree, PASS, the receipt 1210's acceptance names."),
 (T19, "no open finding at 3d1c7e9 onto c2d81f5 · Test #118",
  "no open finding at 3d1c7e9 onto c2d81f5 · GRD-CANCEL-NO-SHIP: protected run #G44 on 3d1c7e9's tree, PASS · Test #118"),
 (T21, "1210's close also checking the guard's receipt.", "1210's close also checking GRD-CANCEL-NO-SHIP's receipt (run #G44, PASS)."),
 # New #2 · the rollback target qualified and an application rollback rehearsed
 (T28, "the rollback mode is rehearsed here with the new gate;",
  "the rollback mode is rehearsed here with the new gate: v1.7.2's build manifest, flag and configuration revisions are qualified and retained with their compatibility with schema 0042, and an application rollback to them through deploy-gate succeeds in pre-production, its run recorded;"),
 # R9 #4 · every promotion; New #5 · every port on its own diff; New finding 4 · the critic and the refuter lit
 (T29, "checked by deploy-gate before its first promotion;",
  "checked by deploy-gate before its first promotion and again before QA deployment #137 and pre-production deployment #139;"),
 (T29, "The GRC attestation for sha256:5be2…:", "The GRC attestation for sha256:5be2…, naming #139's checked deployment:"),
 (T29, "its row-4 hunt by the Codex critic before the merge;",
  "its row-4 hunt by the Codex critic before the merge; PR 59 and PR 60 are routed on their own diffs, each an ordinary change with its own row-4 hunt (main and sprint/08 are other contexts, so no carry applies);"),
 (T29, "PR 58 standard review, approved and completed by the lead · PR 59 approved by the deputy, completed by the lead · PR 60 reviewed by the deputy,",
  "deploy-gate's manifest check before #137 and #139 · PR 58, PR 59 and PR 60 each with its own row-4 hunt · PR 58 standard review, approved and completed by the lead · PR 59 approved by the deputy, completed by the lead · PR 60 reviewed by the deputy,"),
 (T29, 'act:["grc","grco","secR","d3","lead",', 'act:["grc","grco","secR","d3","d3crit","d3rev","lead",'),
 (T29, '["d3","repos"],["lead","repos"]', '["d3crit","d3rev"],["d3rev","d3"],["d3","repos"],["lead","repos"]'),
 # New #1 · the envelope published by a protected release job, naming the build manifest
 (T30, "CR-0412 and its manifest are read-only once recorded;",
  "CR-0412 is read-only once recorded; after its authorization a protected release job publishes the deployment envelope ENV-0412 (target prod, flags r14, prod config r9, the window, CR-0412), naming rc.3's build manifest BM-rc.3 by id, both immutable;"),
 (T30, "Change record CR-0412 and the go/no-go brief redone for rc.3",
  "Change record CR-0412, deployment envelope ENV-0412 (naming build manifest BM-rc.3) and the go/no-go brief redone for rc.3"),
 # New #1, New finding 3 · the full manifest, the published envelope, the receipt written at cutover
 (T31, "rc.3's build manifest (source commit d410c9e and its tree, sha256:5be2…, bundle sha256:71aa…, the items and the full-suite receipt)",
  "rc.3's build manifest BM-rc.3 (source commit d410c9e and its tree, the protected tag and build, sha256:5be2…, bundle sha256:71aa…, the SBOM digest, the items with their recorded merge turns and the full-suite receipt)"),
 (T31, "the deployment envelope written after CR-0412's authorization (flags r14, prod config r9, target prod, the window, CR-0412)",
  "the deployment envelope ENV-0412 the protected release job published after CR-0412's authorization (BM-rc.3, flags r14, prod config r9, target prod, the window, CR-0412)"),
 (T31, "sets flags r14 and prod config r9, runs the smoke and writes the deployment receipt DR-0412, carrying both records' ids, once on the release item.",
  "sets flags r14 and prod config r9 and, the moment the new artifact serves, writes the deployment receipt DR-0412 once on the release item, carrying both records' ids and the cutover time; the smoke then writes its qualification QR-0412 against DR-0412. A smoke that fails after the cutover leaves DR-0412 naming what serves, so rollback and a hotfix resolve the observed live deployment (a fixture)."),
 (T31, "with the build manifest and the deployment envelope, each field against its own source of truth,",
  "with the build manifest and the deployment envelope, each field against its own source of truth (the digests against the registry, the SBOM and the build against the protected build, the merges against their recorded merge turns, the suite receipt against the protected runner, the flags and configuration against their stores),"),
 (T31, "Deployment receipt DR-0412, written once by the run and never edited: deployment #140, target prod,",
  "Deployment receipt DR-0412, written once by the run at cutover and never edited, in the one receipt schema every deployment uses (normal, emergency, rollback): deployment #140, BM-rc.3, ENV-0412, target prod,"),
 (T31, "receipt DR-0412 written;", "receipt DR-0412 written at cutover and its qualification QR-0412 green;"),
 (T31, "deployment receipt DR-0412 on the release item", "deployment receipt DR-0412 and its qualification QR-0412 on the release item"),
 # New #6 · the superseding disposition at Feature closure; New #2 · rollback after the window
 (T32, "the business owner accepts Feature AB#1200 after every child is closed, 1210 with the guard's receipt,",
  "the business owner accepts Feature AB#1200 after every child is closed or carries the approved superseding disposition (its landed record kept), 1210 with GRD-CANCEL-NO-SHIP's receipt,"),
 (T32, "(redeploy v1.7.2 from its deployment receipt, the expansion stays)",
  "(redeploy v1.7.2's qualified build manifest through deploy-gate's rollback mode, the expansion stays)"),
 (T32, "past the deployment window's end.",
  "past the deployment window's end; after it, a rollback needs the PM's new authorization and its own rollback envelope."),
 # R9 #17 · DR-0413 with both ids; New #5 · ports on their own diffs; New finding 4
 (T33, "(window 17:30-18:30 UTC+3, authorized by the PM 17:20), live at 17:45;",
  "(window 17:30-18:30 UTC+3, authorized by the PM 17:20), deployed from build manifest BM-1.8.1-rc.1 and envelope ENV-0413, live at 17:45 by receipt DR-0413, which carries both ids;"),
 (T33, "since their only new content is Developer 1's fix;",
  "since their only new content is Developer 1's fix; each port is routed on its own diff and runs its own row-4 hunt, main and sprint/08 being other contexts;"),
 (T33, "standard review by the lead ·", "standard review by the lead and a row-4 hunt on each of PR 61, PR 62 and PR 63 ·"),
 (T33, 'act:["prod","lead","d1","repos",', 'act:["prod","lead","d1","d1crit","d1rev","repos",'),
 (T33, '["lead","d1"],["d1","repos"]', '["lead","d1"],["d1crit","d1rev"],["d1rev","d1"],["d1","repos"]'),
]

shell = [('v3.9', 'v3.10')]

if __name__ == "__main__":
    apply("data.js", glob, steps)
    apply("shell.html", shell, [])
