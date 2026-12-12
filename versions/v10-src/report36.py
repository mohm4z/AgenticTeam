# Aligns the review report with v3.6: the two rules files' text and counts, and section 7's record.
import io, sys
sys.path.insert(0, r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v10")
from texts36 import MANAGED, PROJECT, GUARDS, count, held
P = r"F:/ZatProj/ClaudeCode/AgenticTeam/reports/Bayan practices for the factory.md"
t = io.open(P, encoding="utf-8").read()
ml, mr = count(MANAGED); pl, pr = count(PROJECT); pids, _ = held(PROJECT)
def rep(o, n):
    global t
    c = t.count(o); assert c == 1, (c, o[:80]); t = t.replace(o, n)
blocks = t.split("```markdown\n")
assert len(blocks) == 3
b1 = blocks[1].split("\n```", 1); b2 = blocks[2].split("\n```", 1)
t = blocks[0] + "```markdown\n" + MANAGED + "\n```" + b1[1] + "```markdown\n" + PROJECT + "\n```" + b2[1]
rep("a managed one of 41 lines (28 rules) and a project one of 39 lines (24 rules)",
    f"a managed one of {ml} lines ({mr} rules) and a project one of {pl} lines ({pids} rules, each with an id and its holder)")
rep("every role) — 41 lines, 28 rules", f"every role) — {ml} lines, {mr} rules")
rep("one per repository) — 39 lines, 24 rules", f"one per repository) — {pl} lines, {pids} rules")
rep("Each line names the guard test that holds it. A line with no test is marked so, and is a candidate for one.",
    f"Each rule has a stable id and names its holder: a guard test from the catalogue of {len(GUARDS)} (each with a failing fixture), "
    "the launcher, the network policy, or review. A rule held only by review is a candidate for a guard. The v3.5 text claimed a guard on "
    "every line; Codex's round 9 counted 14 of 24, and this text replaces it.")
rep("## 7. What the plan took: v3.4 and v3.5", "## 7. What the plan took: v3.4, v3.5 and v3.6")
rep("| The `icode` split into twelve skills (section 4), the first-ten porting list, the 19 guard-test templates | In v3.5 |",
    "| The `icode` split into twelve skills (section 4), the first-ten porting list, the 19 guard-test templates | In v3.5 |\n"
    f"| Codex round 9 on v3.4 and v3.5: the rules files rewritten (ids and holders, scoped staging, one PR per landing, fix-round cap), {len(GUARDS)} guards with fixtures, "
    "the verifier bound to the final report, three outcomes for a hunt finding, a resume journal, the read-only domain check, one `./verify` | In v3.6 |")
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("report updated", len(t), "blocks", t.count("```markdown"), "managed", (ml, mr), "project", (pl, pids))
