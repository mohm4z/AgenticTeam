# Builds gen_plan_v13.py (the v3.9 plan generator) from gen_plan_v12.py, with exact, counted edits.
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texts39 import GUARDS
S = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad"
src = io.open(S + "/v14/gen_plan_v12.py", encoding="utf-8").read()

V39 = ("Version 3.9 applies Codex's twelfth round, a full review of v3.8 (14 round-11 rows not closed; 7 new findings, 6 High; 7 corrections "
       "to the rules files; no gap), every one accepted, two with a smaller fix: the publication record is frozen at the push and posted after "
       "the PR opens, with verify.json attached to the validation run; a candidate carries an immutable build manifest, and production a "
       "deployment envelope, which deploy-gate's one manifest check reads before the first deployment and at every promotion; a protected "
       "rollback mode; the design PR's own attestation; each guard's applicability in the manifest; the routing table split into change class, "
       "spec materiality and quota; publish never retires live or landed work; research tools leave the writer's session; and two misses of "
       "v3.8's application corrected (the blind reviewer moved to step 21, the claim-generation paragraph).")

R14 = ("<tr><td>Round 12: the records and the gates</td><td>v3.8: the whole set, against round 11 and its rulings</td>"
       "<td>Not ready: 14 of round 11's rows only partly closed, 7 new findings (6 High). A PR status posted before the PR existed; one "
       "manifest with two lifecycles; promotions after SIT unchecked; rollback with no way through the new check; the design PR caught by the "
       "claimed-branch rule with no record; every guard required on every PR; the quota row unreachable; the writer still holding all three "
       "trifecta legs; v3.8 lit the blind reviewer in the wrong step</td>"
       "<td>v3.9: all accepted, two smaller. The record frozen at the push and posted after the PR opens; the description re-read before "
       "completion; the build manifest and the deployment envelope; deploy-gate's manifest check at every promotion and its rollback mode; the "
       "design attestation; applicability predicates in the guard manifest; the decision table in three decisions; the hunt journal reconciled "
       "with the PR's threads; the guard's receipt on PR 44, 1210 and the Feature; research out of the writer; the Feature spec through steps 5 "
       f"to 7; the stale-claim report finds a second claim; {len(GUARDS)} guard tests with sharper fixtures</td></tr>")

edits = [
 ("R13 = ", "V39 = " + repr(V39) + "\nR14 = " + repr(R14) + "\nR13 = ", 1),
 ('f"Version 3.8 · 2026-12-09 ·', 'f"Version 3.9 · 2026-12-09 ·', 1),
 ('{V37} {V38} The model behind sections', '{V37} {V38} {V39} The model behind sections', 1),
 ('" + V37 + " " + V38 + "</p>"', '" + V37 + " " + V38 + " " + V39 + "</p>"', 1),
 ("rep('<tr><td>Round 4: the live map</td>', R13 + R12 + ", "rep('<tr><td>Round 4: the live map</td>', R14 + R13 + R12 + ", 1),
 ('"Agentic Factory plan v3.8 (', '"Agentic Factory plan v3.9 (', 1),
 ('", 9, 10 and 11 applied)"', '", 9, 10, 11 and 12 applied)"', 1),
 ('(round 11, ruled in <code>codex/round11-rulings.md</code>).</p>")',
  '(round 11, ruled in <code>codex/round11-rulings.md</code>) and <code>codex/codex-argue10.md</code> (round 12, ruled in <code>codex/round12-rulings.md</code>).</p>")', 1),
 ('rounds = "eleven rounds of argument with Codex:', 'rounds = "twelve rounds of argument with Codex:', 1),
 ('(15 rows not closed, 8 new findings, 5 High), all accepted in v3.8"',
  '(15 rows not closed, 8 new findings, 5 High), all accepted in v3.8; the twelfth reviewed v3.8 (14 rows not closed, 7 new findings, 6 High), all accepted in v3.9"', 1),
 ("locked before the hunt's results</td></tr>",
  "locked before the hunt's results (round 12 found the blind reviewer lit in step 13 instead of step 21 and the plan's paragraph on the claim generation unchanged; v3.9 corrects them)</td></tr>", 1),
]
for i, (old, new, n) in enumerate(edits, 1):
    c = src.count(old)
    assert c == n, (i, c, old[:90])
    src = src.replace(old, new)
io.open(S + "/v16/gen_plan_v13.py", "w", encoding="utf-8", newline="\n").write(src)
print("gen_plan_v13.py written", len(src))
