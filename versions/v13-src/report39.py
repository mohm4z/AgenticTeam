# Aligns the review report with v3.9: the two rules files' text, the manifest sentence, and section 7's record.
import io, sys
sys.path.insert(0, r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v16")
sys.path.insert(1, r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v14")
sys.path.insert(2, r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v12")
import texts38 as old
from texts39 import MANAGED, PROJECT, GUARDS, count, held
P = r"F:/ZatProj/ClaudeCode/AgenticTeam/reports/Bayan practices for the factory.md"
t = io.open(P, encoding="utf-8").read()
assert (count(MANAGED), count(PROJECT)[0], held(PROJECT)[0]) == (count(old.MANAGED), count(old.PROJECT)[0], held(old.PROJECT)[0]), "the counts changed"
def rep(o, n):
    global t
    c = t.count(o); assert c == 1, (c, o[:80]); t = t.replace(o, n)
blocks = t.split("```markdown\n")
assert len(blocks) == 3
b1 = blocks[1].split("\n```", 1); b2 = blocks[2].split("\n```", 1)
assert b1[0] == old.MANAGED and b2[0] == old.PROJECT, "the report's blocks are not v3.8's texts"
t = blocks[0] + "```markdown\n" + MANAGED + "\n```" + b1[1] + "```markdown\n" + PROJECT + "\n```" + b2[1]
rep("compares the guards it executed with an approved manifest.",
    "compares the guards it executed with an approved manifest that carries each guard's applicability predicate, the runner deriving not applicable from the diff itself.")
rep("## 7. What the plan took: v3.4 to v3.8", "## 7. What the plan took: v3.4 to v3.9")
rep("six places v3.7 left unchanged corrected | In v3.8 |",
    "six places v3.7 left unchanged corrected | In v3.8 |\n"
    "| Codex round 12 on v3.8: the publication record frozen at the push and posted after the PR opens, the build manifest and the deployment envelope "
    "with deploy-gate's manifest check at every promotion and a protected rollback mode, the design PR's attestation, each guard's applicability in "
    "the manifest, the decision table in three decisions, research out of the writer, rule-to-holder pairs checked, two misses of v3.8's application "
    "corrected | In v3.9 |")
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("report updated", len(t), "blocks", t.count("```markdown"), "managed", count(MANAGED), "project", count(PROJECT)[0], held(PROJECT)[0], "guards", len(GUARDS))
