# Builds gen_plan_v11.py (the v3.7 plan generator) from gen_plan_v10.py, with exact, counted edits.
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texts37 import MANAGED, PROJECT, GUARDS, count, held
S = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad"
src = io.open(S + "/v10/gen_plan_v10.py", encoding="utf-8").read()
pl, pr = count(PROJECT); pids, _ = held(PROJECT)

V37 = ("Version 3.7 applies Codex's tenth round, a full review of v3.6 (13 round-9 rows not closed; 8 new findings, 6 High; 8 corrections "
       "to the rules files; 1 gap), every one accepted, one with a smaller fix: the evidence report is frozen and a separate publication "
       "record carries the push-time claim; the lead's reviewer starts from its own blind packet; one decision table routes every review; "
       "the protected full suite is a required check on the integration PR and every release promotion; the guards run against an approved "
       "manifest and each fixture states what it observes; every rule id has a row in one holder table; and five places where v3.6 claimed "
       "more than it changed are corrected.")

R12 = ("<tr><td>Round 10: the record and the proof</td><td>v3.6: the whole set, against round 9 and its rulings</td>"
       "<td>Not ready: 13 of round 9's rows only partly closed, 8 new findings (6 High) and 1 gap. The report changed at the push after verify "
       "attested it; the lead's reviewer saw the hunt findings; a release could ship without a protected full-suite pass on its tree; publish "
       "could not reconcile a changed child; some guard fixtures would pass and the agreement test could be skipped; jobs lost idempotency and "
       "the failure state; every lane wrote one SPEC.md; five claims of v3.6 were not in the model</td>"
       "<td>v3.7: all accepted, one smaller. The frozen report and the publication record; the blind packet; one decision table; the protected "
       "full suite required with its run id; publish reconciles; the guard list in the design sign-off with its writer tasks; egress checked at "
       "the outbound call; mention snapshots qualified per client; the effective model resolved for every invocation; ./verify dispatching to "
       f"the pinned release; the holder table ({pids} rules), {len(GUARDS)} guards with what each fixture observes, the manifest check and the "
       "retirement check; seven path rules printed; one defining pack per skill; the digest's joins; a SPEC.md per lane; fp-check's unresolved "
       "outcome; worktree removal only after a merge or a recorded decision; the hunt pilot's second reader</td></tr>")

edits = [
 ("R11 = ", "V37 = " + repr(V37) + "\nR12 = " + repr(R12) + "\nR11 = ", 1),
 ('f"Version 3.6 · 2026-12-09 ·', 'f"Version 3.7 · 2026-12-09 ·', 1),
 ('{V34} {V35} {V36} The model behind sections', '{V34} {V35} {V36} {V37} The model behind sections', 1),
 ('" " + V34 + " " + V35 + " " + V36 + "</p>"', '" " + V34 + " " + V35 + " " + V36 + " " + V37 + "</p>"', 1),
 ("rep('<tr><td>Round 4: the live map</td>', R11 + R10 + R9 + ", "rep('<tr><td>Round 4: the live map</td>', R12 + R11 + R10 + R9 + ", 1),
 ('"Agentic Factory plan v3.6 (', '"Agentic Factory plan v3.7 (', 1),
 ('" and 9 applied)"', '", 9 and 10 applied)"', 1),
 (' and <code>codex/codex-argue7.md</code> (round 9), with its rulings in <code>codex/round9-rulings.md</code>.</p>")',
  ', <code>codex/codex-argue7.md</code> (round 9, ruled in <code>codex/round9-rulings.md</code>) and <code>codex/codex-argue8.md</code> (round 10, ruled in <code>codex/round10-rulings.md</code>).</p>")', 1),
 ('rounds = "nine rounds of argument with Codex:', 'rounds = "ten rounds of argument with Codex:', 1),
 ('; the ninth reviewed v3.4 and v3.5 (18 new findings, 13 High), all accepted in v3.6"',
  '; the ninth reviewed v3.4 and v3.5 (18 new findings, 13 High), all accepted in v3.6; the tenth reviewed v3.6 (13 rows not closed, 8 new findings, 6 High), all accepted in v3.7"', 1),
 # round 10: the round 9 row claimed more than v3.6 changed
 ("fixtures; the replay of steps 9, 21, 27 and 30 corrected; port provenance;",
  "fixtures; the replay of steps 9, 21, 27 and 30 corrected (round 10 found the models of steps 11, 21 and 30, step 13's text, the SubagentStop row and the developer cards unchanged; v3.7 corrects them); port provenance;", 1),
]
for i, (old, new, n) in enumerate(edits, 1):
    c = src.count(old)
    assert c == n, (i, c, old[:90])
    src = src.replace(old, new)
io.open(S + "/v12/gen_plan_v11.py", "w", encoding="utf-8", newline="\n").write(src)
print("gen_plan_v11.py written", len(src))
