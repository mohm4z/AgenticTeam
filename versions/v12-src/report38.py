# Aligns the review report with v3.8: the two rules files' text, the holder sentence, and section 7's record.
import io, sys
sys.path.insert(0, r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v14")
sys.path.insert(1, r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v12")
import texts37 as old
from texts38 import MANAGED, PROJECT, GUARDS, count, held
P = r"F:/ZatProj/ClaudeCode/AgenticTeam/reports/Bayan practices for the factory.md"
t = io.open(P, encoding="utf-8").read()
ml, mr = count(MANAGED); pl, pr = count(PROJECT); pids, _ = held(PROJECT)
oml, omr = count(old.MANAGED); opl, _ = count(old.PROJECT); opids, _ = old.held(old.PROJECT)
assert (ml, mr, pl, pids) == (oml, omr, opl, opids), "the counts changed: add their replacements"
def rep(o, n):
    global t
    c = t.count(o); assert c == 1, (c, o[:80]); t = t.replace(o, n)
blocks = t.split("```markdown\n")
assert len(blocks) == 3
b1 = blocks[1].split("\n```", 1); b2 = blocks[2].split("\n```", 1)
assert b1[0] == old.MANAGED and b2[0] == old.PROJECT, "the report's blocks are not v3.7's texts"
t = blocks[0] + "```markdown\n" + MANAGED + "\n```" + b1[1] + "```markdown\n" + PROJECT + "\n```" + b2[1]
rep(f"a guard test from the catalogue of {len(old.GUARDS)} (each with a failing fixture that states what the guard observes), the protected runner, the network policy, or review; "
    "every id has a row in one holder table, `docs/rules/holders.md`, and the protected runner compares the guards it executed with an approved manifest.",
    f"a guard test from the catalogue of {len(GUARDS)} (each with a failing fixture that states what the guard observes), the contract gate, the protected runner, the network policy, or review; "
    "every id has a row in one holder table, `docs/rules/holders.md`, and the protected runner's manifest check, a separately required status outside that catalogue, compares the guards it executed with an approved manifest.")
rep("## 7. What the plan took: v3.4, v3.5, v3.6 and v3.7", "## 7. What the plan took: v3.4 to v3.8")
rep("five overstated v3.6 claims corrected | In v3.7 |",
    "five overstated v3.6 claims corrected | In v3.7 |\n"
    "| Codex round 11 on v3.7: the publication record as the launcher's PR status, a full-suite pass reused only for the same tree and suite identity and carried in the release manifest, "
    f"the manifest check as the runner's own required status ({len(GUARDS)} guard tests), the claim and evidence checks on every claimed branch, blocking threads for unresolved hunt findings, "
    "the review decision table printed, the repair count kept across a resume, six places v3.7 left unchanged corrected | In v3.8 |")
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("report updated", len(t), "blocks", t.count("```markdown"), "managed", (ml, mr), "project", (pl, pids), "guards", len(GUARDS))
