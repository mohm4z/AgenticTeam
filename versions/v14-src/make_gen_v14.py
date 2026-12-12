# Builds gen_plan_v14.py (the v3.10 plan generator) from gen_plan_v13.py, with exact, counted edits.
import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from texts310 import GUARDS
S = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad"
src = io.open(S + "/v16/gen_plan_v13.py", encoding="utf-8").read()

V310 = ("Version 3.10 applies Codex's thirteenth round, a full review of v3.9 (14 round-12 rows not closed; 4 new findings, 3 High; 4 "
        "corrections to the rules files; 1 gap), every one accepted, one with Codex's own smaller option: the immutable publication record is "
        "authoritative and the PR description its display copy, and the protected completer is the only completion route, for the lead and the "
        "deputy; a protected publisher binds verify.json to the exact iteration's validation run under a pinned status context and identity; "
        "quota applies to the stage the change class and spec materiality select; the build manifest's schema names each field's authority, a "
        "protected release job publishes the deployment envelope, and every deployment writes one receipt schema at cutover; the rollback target "
        "is qualified and an application rollback rehearsed; the guard has a stable id; every port runs its own hunt; the Learn MCP stays in the "
        "research profile; and the pilot's go/no-go adds an Azure rehearsal of the publication and completion path.")

R15 = ("<tr><td>Round 13: the completion path and the release records</td><td>v3.9: the whole set, against round 12 and its rulings</td>"
       "<td>Not ready: 14 of round 12's rows only partly closed, 4 new findings (3 High). Completion still open to a direct route; the publisher's "
       "upload rights undefined; quota contradicting decision 2 for small items; promotions after rc.3's first unchecked; the guard with no id; "
       "the envelope with no owner; the receipt written after smoke; ports with no hunt; the architect still holding the Learn MCP; v3.9 gave the "
       "hunt threads to the status-only publisher</td>"
       "<td>v3.10: all accepted, one smaller. The protected completer the only route; the record authoritative, the description a display copy; "
       "the protected publisher and the pinned status; quota on the selected stage; the small class on implementation paths, control files never "
       "small; GRD-CANCEL-NO-SHIP and run #G44; the manifest schema, the envelope by a protected release job, the receipt at cutover with its "
       "qualification; the rollback target qualified and rehearsed; a hunt per port; the critic and refuter lit in steps 29 and 33; fail-first "
       f"evidence and the generated-file inventory in the rules; the Azure rehearsal as the fifth go/no-go check; {len(GUARDS)} guard tests</td></tr>")

edits = [
 ("V39 = ", "V310 = " + repr(V310) + "\nR15 = " + repr(R15) + "\nV39 = ", 1),
 ('f"Version 3.9 · 2026-12-09 ·', 'f"Version 3.10 · 2026-12-09 ·', 1),
 ('{V37} {V38} {V39} The model behind sections', '{V37} {V38} {V39} {V310} The model behind sections', 1),
 ('" + V37 + " " + V38 + " " + V39 + "</p>"', '" + V37 + " " + V38 + " " + V39 + " " + V310 + "</p>"', 1),
 ("rep('<tr><td>Round 4: the live map</td>', R14 + R13 + R12 + ", "rep('<tr><td>Round 4: the live map</td>', R15 + R14 + R13 + R12 + ", 1),
 ('"Agentic Factory plan v3.9 (', '"Agentic Factory plan v3.10 (', 1),
 ('", 9, 10, 11 and 12 applied)"', '", 9, 10, 11, 12 and 13 applied)"', 1),
 ('(round 12, ruled in <code>codex/round12-rulings.md</code>).</p>")',
  '(round 12, ruled in <code>codex/round12-rulings.md</code>) and <code>codex/codex-argue11.md</code> (round 13, ruled in <code>codex/round13-rulings.md</code>).</p>")', 1),
 ('rounds = "twelve rounds of argument with Codex:', 'rounds = "thirteen rounds of argument with Codex:', 1),
 ('(14 rows not closed, 7 new findings, 6 High), all accepted in v3.9"',
  '(14 rows not closed, 7 new findings, 6 High), all accepted in v3.9; the thirteenth reviewed v3.9 (14 rows not closed, 4 new findings, 3 High, 1 gap), all accepted in v3.10"', 1),
]
for i, (old, new, n) in enumerate(edits, 1):
    c = src.count(old)
    assert c == n, (i, c, old[:90])
    src = src.replace(old, new)
io.open(S + "/v17/gen_plan_v14.py", "w", encoding="utf-8", newline="\n").write(src)
print("gen_plan_v14.py written", len(src))
