# v3.7 (Codex round 10): exact, counted replacements on the model. Usage: python patch37.py <src dir>
import sys, io, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "v10"))
import texts36 as old
from texts37 import MANAGED, PROJECT, GUARDS, count, held
SRC = sys.argv[1]
pl, pr = count(PROJECT); pids, _ = held(PROJECT)
opl, _ = count(old.PROJECT); opids, _ = old.held(old.PROJECT)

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
        b = t.find(o, a)
        nxt = t.find('\n {t:"', a + 1)
        if b < 0 or (nxt > 0 and b > nxt): raise SystemExit(f"{fn} scoped #{i}: {o!r} not in the same step")
        t = t[:b] + n + t[b + len(o):]
    io.open(p, "w", encoding="utf-8", newline="").write(t)
    print(f"{fn}: {len(reps)} replacements, {len(scoped)} scoped")

OLDG = ", ".join(g[0] for g in old.GUARDS); NEWG = ", ".join(g[0] for g in GUARDS)
WEBAPP = "webapp-testing — the developer's quick look while coding: drives the locally running app with Playwright, screenshots and the browser log, recording nothing; e2e-run is the qa-verifier's recorded suite run"

data = [
 # R9 #1 · the frozen report, verify.json and the publication record
 ("Its verdict is the developer's attestation, kept apart from the protected CI run and the lead's review.",
  "The report is frozen after the final runs and verify.json attests its digest; at the push the launcher writes a separate publication record with both digests and the claim generation, validated against the PR description again after any edit. Its verdict is the developer's attestation, kept apart from the protected CI run and the lead's review."),
 ("at the push the launcher, outside the agent's writable checkout, adds the bound Claim generation as its own field.",
  "at the push the launcher, outside the agent's writable checkout, writes the publication record: the frozen report's and verify.json's digests and the bound claim generation; the report itself is not touched."),
 ("or when the evidence report's Claim generation is not 1212's current Claim generation, read from the item.",
  "or when the publication record's Claim generation is not 1212's current Claim generation, read from the item, or its digests do not match the frozen report in the PR description and verify.json."),
 ("The protected check entry point, not the PR's own verify.ps1,", "The protected check entry point, not the PR's own verify,"),
 # R9 #2 · step 13's text, and the lead's blind packet
 ("and pr-reviewer tries to refute each hunt finding against the code, dropping one it cannot confirm;",
  "and pr-reviewer answers each hunt finding confirmed, refuted with evidence or unresolved, an unresolved one going to a test or to the lead;"),
 ("In the lead's office it starts blind, in a fresh invocation, and its verdict is recorded apart from the developer's.",
  "In the lead's office it starts blind, in a fresh invocation with its own packet (the diff, the spec and the acceptance; no hunt findings and no prior verdict), and records its verdict before it sees the dispositions."),
 ("The diff at one revision, the spec, the evidence report, the hunt's findings",
  "On the developer's PC: the diff at one revision, the spec, the evidence report, the hunt's findings. In the lead's office: the diff, the spec and the acceptance only, until its verdict is recorded"),
 # R9 #3 · one decision table
 ("small means the diff touches only paths on the small list (labels, wording, documents outside contracts, release and rules), and any risk path overrides it",
  "small means every path in the diff matches the decision table's small patterns (labels, wording and documents outside contracts/, release and rules), published with fixtures, and any risk-path pattern overrides it"),
 ("the Feature baseline and any risk-tagged item wait for Codex, and only an untagged PR proceeds with the standard review.",
  "the Feature baseline and any risk-tagged item wait for Codex; for every other item the launcher's one decision table says which spec review, hunt or deferral applies, and only the lead may defer, on the item."),
 ("A non-small item's hunt waits too, unless the lead defers it", "Which reviews an item needs comes from the launcher's one decision table; a non-small item's hunt waits too, unless the lead defers it"),
 # R9 #4 · the protected full suite on the shipped tree
 ("and the full suite when the impact is uncertain,",
  "and the full suite when the impact is uncertain; the protected full-suite check, required on the integration PR and on every release promotion, records its run id and tree, and an equal tree reuses an existing protected pass, never a local run;"),
 ('"CHECK: the full test suite once, the vulnerable-package check, the render checks."',
  '"CHECK: the protected full-suite run on PR 52\'s merge tree, recorded with its run id; the vulnerable-package check; the render checks. The lead\'s local run is a rehearsal, never the record."'),
 ("here main had not moved, so the trees are equal.", "here main had not moved, so the trees are equal and the existing protected pass on that tree is reused by its run id."),
 ('"sbom-verify: the SBOM the pipeline produced', '"rc.3\'s tree d410c9e has its protected full-suite pass, the run id on the release item, before the promotion; a dependency-only fix gets no exception.","sbom-verify: the SBOM the pipeline produced'),
 # R9 #5 · publish reconciles existing children; R9 #7 · the guard list
 ("(publish is the lead's idempotent creation of the split items)",
  "(publish is the lead's idempotent creation of the split items: an existing child equal to the intended payload and its recorded revision is reused, and a different one stops for a reviewed amendment)"),
 ('"factory publish creates the items by task key; a rerun creates only what is missing."',
  '"factory publish creates the items by task key; a rerun reuses a child equal to its intended payload and recorded revision, creates what is missing, and stops on a child that differs, for a reviewed amendment. A writer task for each pending guard on the SA\'s list is among them, linked to its guard id."'),
 ('"Before the lead approves, the SA posts round 2',
  '"PR 37\'s sign-off carries the SA\'s guard list: the invariant that a cancelled order never ships, its failing example, the guard id and its owner; the guard shows as pending until its first protected pass.","Before the lead approves, the SA posts round 2'),
 # R9 #8 · egress checked at the outbound call; R9 #9 · mention qualification
 ("and the prompt guard checks the outbound query against the project's identifier list",
  "and PreToolUse checks each outbound MCP or web call's actual arguments against the project's identifier list before it is sent"),
 ("rejects a pasted secret, token, personal record or listed project identifier in the prompt before it leaves the PC;",
  "rejects a pasted secret, token or personal record in the prompt before it leaves the PC (project identifiers are checked on outbound MCP and web calls, not here, so a local project prompt may name the project);"),
 ("a deployment command, a mutating Azure DevOps MCP call;", "a deployment command, a mutating Azure DevOps MCP call; an outbound MCP or web call whose actual arguments carry a listed project identifier;"),
 ("and that the scanned bytes are the bytes the client inserts is tested on the pinned client, or automatic insertion is turned off;",
  "and each supported client and runtime is qualified with a file replaced between the scan and the insertion, a timeout and a scanner failure: insertion stays on only where the client consumes the scanned snapshot itself, otherwise it is off and the snapshot path is explicit;"),
 # R9 #10, #11 · the model policy, one verify, pr-prep checks, the second item
 ('model:"Sonnet (scout and spec), Codex (critic)."', 'model:"Sonnet (scout); Sonnet for the spec, Opus on a risk tag; Codex (critic)."'),
 ("verify is the one credential-free entry point, spec-check and test-select inside it, the same locally and in CI, where the factory's pinned copy runs, never the PR's own;",
  "verify is the one credential-free entry point, spec-check and test-select inside it: the repository's ./verify only dispatches to the pinned factory release, the same one CI runs, so a PR that edits it changes nothing CI executes; the launcher routes every review from one decision table (the spec review, the argue, the hunt and a deferral, by risk tag, small-path match and quota), published with its fixtures, and resolves each stage's model policy for every invocation, direct starts included, recording the model id the client returns;"),
 ("commits exactly the item's paths, merges the base in", "commits exactly the item's paths, checks the staged paths, the item id in each commit and the PR title, merges the base in"),
 ("and the human opens the PR;", "and the human opens the PR; claim refuses a second active item unless the lead's exception is recorded on it;"),
 ("the factory CLI (claim, release, publish)", "the factory CLI (claim, release, pr-prep; verify needs no credential)"),
 ("and a machine artifact against its own versioned schema;", "and a machine artifact, chosen by its artifact_type field, against that type's versioned schema;"),
 ("the protected full suite on v1.8.1's tree in QA,", "the protected full suite on v1.8.1's tree in QA, a required check whose run id and tree go on the release item before the promotion,"),
 ("Two active items at once;", "Two active items at once without the lead's recorded exception;"),
 # R9 #15 · one defining pack
 ('"' + WEBAPP + '",', ''),
 ('"react-slice — ', '"' + WEBAPP + '","react-slice — '),
 ("data-ownership · migration-gate (data-engineer hat)", "data-ownership (data-engineer hat, which also calls migration-gate from factory-release)"),
 # R9 #17 · the digest's joins
 ("it joins events by item id in the sprint's window,",
  "it selects the deployments in the reporting window and follows each one's release manifest to its included items and their earlier merges, links incidents to deployment receipts and restoration events, counts deployments by deployment id,"),
 # R10 #5 · a spec per lane
 ("Edit under the task's spec folder", "Edit under specs/<feature>/tasks/<item-id>/ only"),
 ("spec-check — the factory CLI lints SPEC.md's fixed sections", "spec-check — the factory CLI lints the claimed lane's specs/<feature>/tasks/<item-id>/SPEC.md, its fixed sections"),
 ("spec-check lints SPEC.md;", "spec-check lints the claimed lane's SPEC.md under specs/<feature>/tasks/<item-id>/ (the Feature baseline is specs/<feature>/SPEC.md);"),
 # R10 #6 · fp-check's unresolved outcome; #7 · the BA's two profiles; #8 · worktree removal
 ("true or false positive, with evidence;", "true positive, false positive, or unresolved with the evidence still needed and its owner, a material unresolved one kept open for the GRC officer;"),
 ("Read; Edit under docs/specs; Azure DevOps MCP (read); Figma MCP (read)", "Drafting profile: Read; Edit under docs/specs; Azure DevOps MCP (read); Figma MCP (read). Domain-check profile: Read only, no Edit, no MCP"),
 ("deletes a worktree only when it is clean and unclaimed and its evidence is archived; age and a merged branch alone never qualify",
  "removes a worktree only when its change is merged or a salvage or discard decision is recorded, it is unclaimed, any needed local commit or recovery checkpoint is preserved and its evidence is archived; age alone never qualifies"),
 # still missing · the hunt pilot's second reader
 ("measured per account.", "measured per account. A second reader, the lead or a developer from another lane, rechecks one in five refuted findings, and the same items' ordinary review is the comparison."),
 # the project pack: counts, holders, guards
 (f"{opl} lines in six parts (design, contract, data, runtime, screens, running), {opids} rules each with a stable id and its holder: a guard test, the launcher, the network policy or review",
  f"{pl} lines in six parts (design, contract, data, runtime, screens, running), {pids} rules each with a stable id and its holder (a guard test, the launcher, the network policy or review), every id listed in docs/rules/holders.md"),
 (f"the factory's {len(old.GUARDS)} templates ({OLDG}), each with its rule ids and a failing fixture, adapted to the project; removing or skipping a required one fails RulesFilesAgreeTests",
  f"the factory's {len(GUARDS)} templates ({NEWG}), each with its rule ids and a failing fixture that says what the guard observes, adapted to the project; the protected runner compares the guards it executed with the approved manifest, so a skipped or removed one fails"),
]

scoped = [
 ('who:"Developer 3 → critic (the hunt) → pr-reviewer (refutes) → PR', 'model:"Sonnet."', 'model:"Sonnet (coder, refuter); Codex (the hunt)."'),
 ("lead-assistant drafts the go/no-go brief through the lead", 'model:"No model cost."', 'model:"Sonnet (the lead-assistant\'s go/no-go brief); the decisions are people\'s."'),
]

if __name__ == "__main__":
    apply("data.js", data, scoped)
    apply("shell.html", [("live 3D offices · v3.6", "live 3D offices · v3.7")], [])
