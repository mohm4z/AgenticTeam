# Aligns the review report with v3.7: the two rules files' text and counts, the holder sentence, and section 7's record.
import io, sys
sys.path.insert(0, r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v12")
sys.path.insert(1, r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v10")
import texts36 as old
from texts37 import MANAGED, PROJECT, GUARDS, PATHRULES, count, held
P = r"F:/ZatProj/ClaudeCode/AgenticTeam/reports/Bayan practices for the factory.md"
t = io.open(P, encoding="utf-8").read()
ml, mr = count(MANAGED); pl, pr = count(PROJECT); pids, _ = held(PROJECT)
oml, omr = count(old.MANAGED); opl, _ = count(old.PROJECT); opids, _ = old.held(old.PROJECT)
def rep(o, n):
    global t
    c = t.count(o); assert c == 1, (c, o[:80]); t = t.replace(o, n)
blocks = t.split("```markdown\n")
assert len(blocks) == 3
b1 = blocks[1].split("\n```", 1); b2 = blocks[2].split("\n```", 1)
assert b1[0] == old.MANAGED and b2[0] == old.PROJECT, "the report's blocks are not v3.6's texts"
t = blocks[0] + "```markdown\n" + MANAGED + "\n```" + b1[1] + "```markdown\n" + PROJECT + "\n```" + b2[1]
rep(f"a managed one of {oml} lines ({omr} rules) and a project one of {opl} lines ({opids} rules, each with an id and its holder)",
    f"a managed one of {ml} lines ({mr} rules) and a project one of {pl} lines ({pids} rules, each with an id and its holder)")
rep(f"every role) — {oml} lines, {omr} rules", f"every role) — {ml} lines, {mr} rules")
rep(f"one per repository) — {opl} lines, {opids} rules", f"one per repository) — {pl} lines, {pids} rules")
rep(f"a guard test from the catalogue of {len(old.GUARDS)} (each with a failing fixture), the launcher, the network policy, or review. A rule held only by review is a candidate for a guard.",
    f"a guard test from the catalogue of {len(GUARDS)} (each with a failing fixture that states what the guard observes), the protected runner, the network policy, or review; "
    "every id has a row in one holder table, `docs/rules/holders.md`, and the protected runner compares the guards it executed with an approved manifest. "
    f"The {len(PATHRULES)} path rules are listed with their patterns, owners, rule ids and a matching and a non-matching path. A rule held only by review is a candidate for a guard.")
rep("## 7. What the plan took: v3.4, v3.5 and v3.6", "## 7. What the plan took: v3.4, v3.5, v3.6 and v3.7")
rep("the read-only domain check, one `./verify` | In v3.6 |",
    "the read-only domain check, one `./verify` | In v3.6 |\n"
    "| Codex round 10 on v3.6: the frozen evidence report and a separate publication record, the lead's blind review packet, one decision table for the reviews, "
    f"the protected full suite required on the integration PR and every release promotion, {len(GUARDS)} guards run against an approved manifest, "
    f"{pids} rule ids in one holder table, the one-active-item exception and the staged-path checks in the managed file, the job and outside-call rules restored, "
    "a `SPEC.md` per lane, five overstated v3.6 claims corrected | In v3.7 |")
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("report updated", len(t), "blocks", t.count("```markdown"), "managed", (ml, mr), "project", (pl, pids))
