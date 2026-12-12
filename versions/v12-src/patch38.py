# v3.8 (Codex round 11): exact, counted replacements on the model. Usage: python patch38.py <src dir>
import sys, io, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(os.path.dirname(HERE), "v12"))
import texts37 as old
from texts38 import GUARDS
SRC = sys.argv[1]

def apply(fn, reps, scoped):
    p = SRC + "/" + fn
    t = io.open(p, encoding="utf-8").read()
    for i, r in enumerate(reps, 1):
        o, n = r[0], r[1]; k = r[2] if len(r) > 2 else 1
        c = t.count(o)
        if c != k: raise SystemExit(f"{fn} #{i}: expected {k}, found {c}: {o[:100]!r}")
        t = t.replace(o, n)
    for i, (anchor, o, n) in enumerate(scoped, 1):
        a = t.find(anchor)
        if a < 0 or t.count(anchor) != 1: raise SystemExit(f"{fn} scoped #{i}: anchor {t.count(anchor)}: {anchor[:80]!r}")
        b = t.find(o, a); nxt = t.find('\n {t:"', a + 1)
        if b < 0 or (nxt > 0 and b > nxt): raise SystemExit(f"{fn} scoped #{i}: {o!r} not in the same step")
        t = t[:b] + n + t[b + len(o):]
    io.open(p, "w", encoding="utf-8", newline="").write(t)
    print(f"{fn}: {len(reps)} replacements, {len(scoped)} scoped")

OLDG = ", ".join(g[0] for g in old.GUARDS); NEWG = ", ".join(g[0] for g in GUARDS)

data = [
 # R9 #1 and new 1 · the publication record, posted by the launcher; new 4 · every claimed item's branch
 ("at the push the launcher writes a separate publication record with both digests and the claim generation, validated against the PR description again after any edit.",
  "at the push the launcher posts the publication record (both digests and the claim generation, bound to the item, the source SHA and the target) as a PR status under its own service identity, which the agent cannot write, and the protected gate checks it against the current PR description before completion."),
 ("writes the publication record: the frozen report's and verify.json's digests and the bound claim generation; the report itself is not touched.",
  "writes the publication record (the frozen report's and verify.json's digests and the bound claim generation, for item 1212, its source SHA and the target sprint/07) and posts it as a PR status under its own service identity; the report itself is not touched."),
 ("for a feature/*, bugfix/*, fix/* or forward-port/* source,", "for any source branch that names a claimed item, hotfix/* included,"),
 ("or its digests do not match the frozen report in the PR description and verify.json.",
  "or its digests do not match the frozen report in the PR description and verify.json, or the record is missing or bound to another item, SHA or target; before completion it re-reads the current description's digest, even when the source SHA is unchanged. It also checks the committed diff against 1212's paths, the item id in each introduced commit and the PR title and link."),
 ("(the launcher adds the bound Claim generation as its own field at the push)",
  "(the claim generation and verify.json's digest go into the launcher's publication record at the push, never into the report)"),
 ("a machine artifact (items.json, verify.json, the critic's findings) keeps its own versioned schema and is cited by its digest, and the PR evidence is validated again at publication",
  "a machine artifact (items.json, the critic's findings) keeps its own versioned schema and is cited by its digest; verify.json's digest and the claim generation go only into the publication record, never into the report verify.json attests, and the PR evidence is validated again at publication"),
 # R9 #3, #10 · the tag, the model used, the decision table, the model id
 ("tagged data", "tagged migration", 2),
 ('model:"Sonnet (scout); Sonnet for the spec, Opus on a risk tag; Codex (critic)."', 'model:"Sonnet (scout); Opus (the spec, on the migration tag); Codex (critic)."'),
 ("published with its fixtures, and resolves", "printed with its fixtures in the plan's argue section, and resolves"),
 ("recording the model id the client returns;", "recording the model id the client returns and never crediting a required verdict whose recorded id is missing or outside the stage's policy;"),
 # R9 #11 · the pinned entry point, a launcher-issued PASS; rules row 1 and 2
 ("the repository's ./verify only dispatches to the pinned factory release, the same one CI runs, so a PR that edits it changes nothing CI executes;",
  "the launcher and CI run the pinned release's entry point directly, and the repository's ./verify only prints and runs that command for a person, so a PR that edits it changes nothing either executes;"),
 ("checks the staged paths, the item id in each commit and the PR title, merges the base in and refuses without a PASS record keyed by the tree id",
  "checks the staged paths in the local index, merges the base in and refuses without a PASS the launcher's runner issued, bound to the tree, the base and the factory release"),
 ("claim refuses a second active item unless the lead's exception is recorded on it;",
  "claim refuses a second active item unless the lead's exception is recorded on it (checked at claim and again by the stale-claim report, not serialised across PCs);"),
 # R9 #4 and new 2 · the protected full suite, its receipt and its identity
 ("the protected full-suite check, required on the integration PR and on every release promotion, records its run id and tree, and an equal tree reuses an existing protected pass, never a local run;",
  "the protected full-suite check, required before the integration PR completes and before each candidate's first promotion, records its run id and tree in the release manifest, checked again at every later promotion, production included; an equal tree reuses an existing protected pass only when the factory release, the suite definition and the guard manifest's digest also match, never a local run;"),
 ("reused only for an identical tree,", "reused only for an identical tree and suite identity (the factory release, the suite definition, the guard manifest's digest),"),
 ("here main had not moved, so the trees are equal and the existing protected pass on that tree is reused by its run id.",
  "here main had not moved, so the trees are equal and the existing protected pass on that tree, with the same factory release, suite definition and guard manifest, is reused by its run id; PR 52 completes only with that receipt."),
 ("and deploys it to the SIT/QA environment through the migration gate.",
  "and deploys it to the SIT/QA environment through the migration gate. The protected release job writes rc.1's manifest with the included items and their merges and PR 52's protected full-suite receipt (its run id and tree), which every later promotion checks."),
 ("rc.3's tree d410c9e has its protected full-suite pass, the run id on the release item, before the promotion;",
  "rc.3's tree d410c9e has its protected full-suite pass, the run id and tree in its release manifest, before its first promotion;"),
 ("and refuses a missing, mismatched or expired item.", "and refuses a missing, mismatched or expired item, or a manifest without the candidate tree's protected full-suite receipt."),
 ("the protected full suite on v1.8.1's tree in QA, a required check whose run id and tree go on the release item before the promotion,",
  "the protected full suite on v1.8.1-rc.1's tree before its first promotion, its run id and tree in the release manifest and checked at every later promotion,"),
 # R9 #17 · the incident's receipts; new 4 · the hotfix PR's checks
 ("its restoration signal shows the service restored at 18:05",
  "its restoration signal shows the service restored at 18:05, and AB#1260 records the failed deployment's receipt DR-0412 and the restoring receipt DR-0413, which the digest reads"),
 ("PR 61 is reviewed and completed by the lead",
  "PR 61's validation applies the claim-generation and evidence checks like any claimed item's (a stale-generation fixture on a hotfix/* branch is among the factory's tests); PR 61 is reviewed and completed by the lead"),
 ("it selects the deployments in the reporting window and follows each one's release manifest to its included items and their earlier merges, links incidents to deployment receipts and restoration events, counts deployments by deployment id,",
  "it counts the production deployment ids in the reporting window first, then follows each one's release manifest, whose included items and merges the protected release job writes, to the items and their earlier merges, and reads each incident's failed deployment receipt and restoring receipt,"),
 # R9 #5 and #7 · publish reconciles both key sets; the existing task owns the guard
 ("(publish is the lead's idempotent creation of the split items: an existing child equal to the intended payload and its recorded revision is reused, and a different one stops for a reviewed amendment)",
  "(publish is the lead's idempotent creation of the split items: it reconciles both sets of task keys, reusing a child equal to its intended payload and recorded revision, stopping on a different one for a reviewed amendment and retiring a child whose key left the split explicitly, and journals each approved payload, remote id and revision before a resume)"),
 ("factory publish creates the items by task key; a rerun reuses a child equal to its intended payload and recorded revision, creates what is missing, and stops on a child that differs, for a reviewed amendment. A writer task for each pending guard on the SA's list is among them, linked to its guard id.",
  "factory publish reconciles both sets of task keys: a child equal to its intended payload and recorded revision is reused, a missing one is created, a different one stops for a reviewed amendment, and a child whose key left the split is retired explicitly; the approved payload, the remote id and the resulting revision are journaled before a resume. The guard on the SA's list is owned by 1210: its acceptance includes the guard's first protected pass, linked to the guard id, and the Feature closes only after it."),
 # R9 #8 · the research calls only; #9 · insertion off until qualified
 ("and PreToolUse checks each outbound MCP or web call's actual arguments against the project's identifier list before it is sent",
  "and PreToolUse checks the actual arguments of each research call (the Learn MCP, web search and fetch) against the project's identifier list before it is sent, while an authorised project read and a local prompt may name the project"),
 ("an outbound MCP or web call whose actual arguments carry a listed project identifier;", "a research call (the Learn MCP, web search or fetch) whose actual arguments carry a listed project identifier;"),
 ("(project identifiers are checked on outbound MCP and web calls, not here, so a local project prompt may name the project);",
  "(project identifiers are checked on the research calls, not here, so a local project prompt may name the project);"),
 ("and each supported client and runtime is qualified with a file replaced between the scan and the insertion, a timeout and a scanner failure: insertion stays on only where the client consumes the scanned snapshot itself, otherwise it is off and the snapshot path is explicit;",
  "and each supported client and runtime pair is qualified in Phase 0 with a file replaced between the scan and the insertion, a timeout and a scanner failure: automatic insertion is off until the pair passes all three, and otherwise the person attaches the scanned snapshot by its path;"),
 # R9 #13 · rules-as-tests follows the holder table; #15 · the callers
 ("a test fails when a rule id is missing from the rules file, its detail file or the guard catalogue, or a required guard is removed or skipped",
  "a test fails when a rule id is missing from the rules file, its detail file or the holder table, or a guard-held id is missing from the catalogue; the protected runner's manifest check catches a skipped or removed guard"),
 ("QA engineer (in their own session)", "QA engineer (in their own session); the qa-verifier calls e2e-run and regression-select"),
 ('"react-engineer":["react-slice","api-client-from-openapi","ui-states","a11y-check","playwright-e2e","design-tokens"]',
  '"react-engineer":["react-slice","api-client-from-openapi","ui-states","a11y-check","playwright-e2e","design-tokens","webapp-testing"]'),
 # R10 #5 · the Feature baseline spec in the design PR
 ("The design PR (docs/adr, contracts) goes", "The design PR (docs/adr, contracts and the Feature's baseline specs/<feature>/SPEC.md) goes"),
 ("Read; Edit under docs/adr, and under contracts/", "Read; Edit under docs/adr and specs/<feature>/ (the baseline SPEC.md), and under contracts/"),
 # R10 #6 · unresolved scan results reach the GRC record; #8 · one worktree predicate
 ("no open Critical or High;", "no open Critical or High, and every material unresolved finding carried with its owner and the evidence still needed and given the officer's disposition;"),
 ("removes a worktree only when its change is merged or a salvage or discard decision is recorded, it is unclaimed, any needed local commit or recovery checkpoint is preserved and its evidence is archived; age alone never qualifies",
  "removes a worktree only when it is unclaimed, its evidence is archived, and its change is merged or a disposition is recorded that accounts for its local commits, dirty and untracked changes and recovery checkpoints; age alone never qualifies"),
 # new 3 · the manifest check leaves the guard inventory
 (f"the factory's {len(old.GUARDS)} templates ({OLDG}), each with its rule ids and a failing fixture that says what the guard observes, adapted to the project; the protected runner compares the guards it executed with the approved manifest, so a skipped or removed one fails",
  f"the factory's {len(GUARDS)} templates ({NEWG}), each with its rule ids and a failing fixture that says what the guard observes, adapted to the project; the protected runner's manifest check, a separately required status outside that inventory, compares the guards it executed with the approved manifest, so a skipped or removed one fails"),
 # new 5 · an unresolved material finding blocks the merge
 ("an unresolved one going to a test or to the lead;", "an unresolved material one opened as a blocking PR thread that waits for a test or the lead's disposition against the reviewed revision;"),
 ("or unresolved and handed on;", "or unresolved and opened as a blocking PR thread;"),
 # rules row 3 · the repair count survives a resume
 ("a verified-completion line per stage, bound to the claim generation, the input hashes and the output ids)",
  "a verified-completion line per stage, bound to the claim generation, the input hashes and the output ids, and the repair count, so a third coder-and-verifier round is refused across a resume)"),
 # new 6 · the lead's blind reviewer in step 21
 ('act:["d3","d3crit","d3rev","d3ver"],e:[["d3crit","d3rev"],["d3rev","d3"],["d3ver","d3"]]',
  'act:["d3","d3crit","d3rev","d3ver","prvL"],e:[["d3crit","d3rev"],["d3rev","d3"],["d3ver","d3"],["prvL","lead"]]'),
 ("pr-reviewer (refutes) → PR → Team Lead →", "pr-reviewer (refutes) → PR → Team Lead + the blind pr-reviewer →"),
 ('model:"Sonnet (coder, refuter); Codex (the hunt)."', 'model:"Sonnet (coder, refuter, the lead\'s blind reviewer); Codex (the hunt)."'),
 # new 7 · the definition's ceiling, the step's read-only launch
 ("domain-check of the design: the read-only launch reads", "domain-check of the design: the read-only launch (the D on the analyst's card is the definition's ceiling, not this step's) reads"),
 ("Drafting profile: Read; Edit under docs/specs;", "The D authority is this definition's ceiling, used by the drafting profile. Drafting profile: Read; Edit under docs/specs;"),
 # still missing · the hunt comparison
 ("measured per account. A second reader, the lead or a developer from another lane, rechecks one in five refuted findings, and the same items' ordinary review is the comparison.",
  "measured per account. The second reader, named at kickoff and never the original refuter, rechecks one in five refuted findings; an ordinary-review verdict on the same pre-hunt revision is locked before the hunt's results are shown; the sampled refutations are judged independently and both routes are scored."),
]

scoped = [
 ('{t:"Sync, verify and self-review"', 'how:["', 'how:["The launcher\'s journal keeps the repair count across a resume and refuses a third coder-and-verifier round, routing it to the lead.","'),
 ('{t:"Bugfix: the short loop back', 'how:["', 'how:["In the lead\'s office the lead-side pr-reviewer reads PR 48 from its blind packet, and its verdict is recorded before it sees Dev 3\'s dispositions.","'),
]

if __name__ == "__main__":
    apply("data.js", data, scoped)
    apply("shell.html", [("live 3D offices · v3.7", "live 3D offices · v3.8")], [])
