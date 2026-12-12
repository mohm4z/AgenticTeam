# Builds gen_plan_v10.py (the v3.6 plan generator) from gen_plan_v9.py, with exact, counted edits.
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texts36 import MANAGED, PROJECT, GUARDS, count, held
S = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad"
src = io.open(S + "/v8/gen_plan_v9.py", encoding="utf-8").read()
ml, mr = count(MANAGED); pl, pr = count(PROJECT); pids, _ = held(PROJECT)

V36 = ("Version 3.6 applies Codex's ninth round, a full review of v3.4 and v3.5 (18 new findings, 13 High; 11 corrections to the "
       "rules files; 3 rows reopened from round 8; 3 gaps), every one accepted, three with a smaller fix: the qa-verifier's verdict "
       "is bound to the final report's digest; a hunt finding is confirmed, refuted with evidence or unresolved, never dropped; the "
       "launcher classifies a small task from its real diff; a resume reconciles a journal; the domain check is a read-only launch; "
       "research runs under a clean profile; one credential-free verify entry point; and every project rule has an id and its holder.")

R11 = ("<tr><td>Round 9: the merge and the rules files</td><td>v3.4 and v3.5: the ten agents, the six practices, the two rules files, "
       "the guard-test catalogue, the skills from the manual and the port list, against v3.3 and round 8</td>"
       "<td>Not ready: 18 new findings, 13 High. The refuter could drop a finding it could not confirm; the verifier could attest an earlier "
       "report than the one published; a resume could repeat a remote operation or skip a changed input; small had examples but no rule; the "
       f"merged BA kept Edit for its read-only domain check; only 14 of the template's 24 rules named a guard, the glossary guard was not in "
       "the catalogue and the start-up row did not match its rule; the record overstated three claims. Reopened: A2, A5, A20</td>"
       f"<td>v3.6: all accepted. Three outcomes for a hunt finding; verify.json bound to the report digest, tree, base and run ids; the "
       "launcher's journal; small classified from the diff, capacity reserved for the required reviews; impact rules and the protected full "
       "suite on the exact integration, release and hotfix tree; read-only domain-check launches for a story or a design; the SA's guard list "
       "with a writer task; a clean research profile; the prompt guard scans what is inserted; deny rules keyed by role and profile, the "
       "effective model checked; one ./verify and a separate pr-prep; the critic's own Codex profile; the organisation file "
       f"({ml} lines) and the project template ({pl} lines, {pids} rules, each with an id and its holder); {len(GUARDS)} guards with their "
       "fixtures; the replay of steps 9, 21, 27 and 30 corrected; port provenance; the hunt's exit criteria; worktree retention</td></tr>")

edits = [
 ("R10 = ", "V36 = " + repr(V36) + "\nR11 = " + repr(R11) + "\nR10 = ", 1),
 ('f"Version 3.5 · 2026-12-09 ·', 'f"Version 3.6 · 2026-12-09 ·', 1),
 ('{V34} {V35} The model behind sections', '{V34} {V35} {V36} The model behind sections', 1),
 ('" " + V34 + " " + V35 + "</p>"', '" " + V34 + " " + V35 + " " + V36 + "</p>"', 1),
 ("rep('<tr><td>Round 4: the live map</td>', R10 + R9 + ", "rep('<tr><td>Round 4: the live map</td>', R11 + R10 + R9 + ", 1),
 ('"Agentic Factory plan v3.5 (', '"Agentic Factory plan v3.6 (', 1),
 ('" and 8" if ROUND8 else "") + " applied)"', '", 8" if ROUND8 else "") + " and 9 applied)"', 1),
 ('(" and <code>codex/codex-argue6.md</code> (round 8)" if ROUND8 else "") + ".</p>")',
  '(", <code>codex/codex-argue6.md</code> (round 8)" if ROUND8 else "") + " and <code>codex/codex-argue7.md</code> (round 9), with its rulings in <code>codex/round9-rulings.md</code>.</p>")', 1),
 ('rounds = "eight rounds of argument with Codex:', 'rounds = "nine rounds of argument with Codex:', 1),
 ('in the record" + (". " + ROUND8 if ROUND8 else "")', 'in the record" + (". " + ROUND8 if ROUND8 else "") + "; the ninth reviewed v3.4 and v3.5 (18 new findings, 13 High), all accepted in v3.6"', 1),
 # round 9's record corrections (A20): the merger's rationale, the template's guard claim, the manual's count
 ("carried one or two skills each", "held two to five skills each", 2),
 ("a project AGENTS.md template whose every line names the guard test that holds it",
  "a project AGENTS.md template meant to name the guard test on every line (round 9 counted 14 of 24; v3.6 gives every rule an id and its holder)", 1),
 ("the twelve skills cut from that project's pipeline manual",
  "twelve parts of that project's pipeline manual as skills (four already in the model, eight new)", 1),
]
for i, (old, new, n) in enumerate(edits, 1):
    c = src.count(old)
    assert c == n, (i, c, old[:90])
    src = src.replace(old, new)
io.open(S + "/v10/gen_plan_v10.py", "w", encoding="utf-8", newline="\n").write(src)
print("gen_plan_v10.py written", len(src))
