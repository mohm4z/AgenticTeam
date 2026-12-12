# Builds gen_plan_v12.py (the v3.8 plan generator) from gen_plan_v11.py, with exact, counted edits.
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texts38 import MANAGED, PROJECT, GUARDS, count, held
S = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad"
src = io.open(S + "/v12/gen_plan_v11.py", encoding="utf-8").read()
pl, pr = count(PROJECT); pids, _ = held(PROJECT)

V38 = ("Version 3.8 applies Codex's eleventh round, a full review of v3.7 (15 round-10 rows not closed; 8 new findings, 5 High; 8 corrections "
       "to the rules files; 1 gap), every one accepted, four with a smaller fix: the launcher posts the publication record as a PR status "
       "under its own identity; a full-suite pass is reused only for the same tree and suite identity and rides in the release manifest to "
       "every promotion; the manifest check is the runner's own required status, outside the guard inventory; every claimed item's branch, "
       "hotfix included, gets the claim and evidence checks; an unresolved material hunt finding blocks the merge; the review decision table "
       "is printed in the argue section; and six places v3.7 left unchanged are corrected.")

R13 = ("<tr><td>Round 11: the receipts and the routes</td><td>v3.7: the whole set, against round 10 and its rulings</td>"
       "<td>Not ready: 15 of round 10's rows only partly closed, 8 new findings (5 High) and 1 gap. Nothing proved who issued the publication "
       "record; an equal-tree reuse ignored a changed guard manifest; the manifest check sat inside the inventory it compares; a hotfix branch "
       "skipped the claim and evidence checks; an unresolved material finding could pass once handed on; the decision table was claimed, not "
       "printed; six places of v3.7 were unchanged</td>"
       "<td>v3.8: all accepted, four smaller. The record as the launcher's PR status; reuse keyed on the suite identity; the receipt in the "
       f"release manifest to production; {len(GUARDS)} guard tests and the runner's separate manifest check; every claimed branch checked; "
       "blocking threads for unresolved findings; the decision table in §7; publish reconciling both key sets; the guard owned by an existing "
       "task; egress checked on research calls only; insertion off until a client passes; a launcher-issued PASS; the lane spec folder in the "
       "trees; unresolved scan results in the GRC record; one worktree predicate; the blind reviewer in the bugfix replay; the hunt comparison "
       "locked before the hunt's results</td></tr>")

edits = [
 ("R12 = ", "V38 = " + repr(V38) + "\nR13 = " + repr(R13) + "\nR12 = ", 1),
 ('f"Version 3.7 · 2026-12-09 ·', 'f"Version 3.8 · 2026-12-09 ·', 1),
 ('{V34} {V35} {V36} {V37} The model behind sections', '{V34} {V35} {V36} {V37} {V38} The model behind sections', 1),
 ('" " + V34 + " " + V35 + " " + V36 + " " + V37 + "</p>"', '" " + V34 + " " + V35 + " " + V36 + " " + V37 + " " + V38 + "</p>"', 1),
 ("rep('<tr><td>Round 4: the live map</td>', R12 + R11 + ", "rep('<tr><td>Round 4: the live map</td>', R13 + R12 + R11 + ", 1),
 ('"Agentic Factory plan v3.7 (', '"Agentic Factory plan v3.8 (', 1),
 ('", 9 and 10 applied)"', '", 9, 10 and 11 applied)"', 1),
 (' and <code>codex/codex-argue8.md</code> (round 10, ruled in <code>codex/round10-rulings.md</code>).</p>")',
  ', <code>codex/codex-argue8.md</code> (round 10, ruled in <code>codex/round10-rulings.md</code>) and <code>codex/codex-argue9.md</code> (round 11, ruled in <code>codex/round11-rulings.md</code>).</p>")', 1),
 ('rounds = "ten rounds of argument with Codex:', 'rounds = "eleven rounds of argument with Codex:', 1),
 ('; the tenth reviewed v3.6 (13 rows not closed, 8 new findings, 6 High), all accepted in v3.7"',
  '; the tenth reviewed v3.6 (13 rows not closed, 8 new findings, 6 High), all accepted in v3.7; the eleventh reviewed v3.7 (15 rows not closed, 8 new findings, 5 High), all accepted in v3.8"', 1),
 # round 11: the round 10 row claimed more than v3.7 changed
 ("the hunt pilot's second reader</td></tr>",
  "the hunt pilot's second reader (round 11 found the PostToolUse hook, rules-as-tests, §6's claim, §11's worktree rule, the data tag and §10's count unchanged; v3.8 corrects them)</td></tr>", 1),
]
for i, (old, new, n) in enumerate(edits, 1):
    c = src.count(old)
    assert c == n, (i, c, old[:90])
    src = src.replace(old, new)
io.open(S + "/v14/gen_plan_v12.py", "w", encoding="utf-8", newline="\n").write(src)
print("gen_plan_v12.py written", len(src))
