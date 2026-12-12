# Aligns the review report with v3.10: the organisation rules file's text, the manifest sentence, and section 7's record.
import io, sys
for d in ("v17", "v16", "v14", "v12"): sys.path.append(r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/" + d)
import texts39 as old
from texts310 import MANAGED, PROJECT, GUARDS, count, held
P = r"F:/ZatProj/ClaudeCode/AgenticTeam/reports/Bayan practices for the factory.md"
t = io.open(P, encoding="utf-8").read()
assert (count(MANAGED), count(PROJECT)[0], held(PROJECT)[0]) == (count(old.MANAGED), count(old.PROJECT)[0], held(old.PROJECT)[0]), "the counts changed"
def rep(o, n):
    global t
    c = t.count(o); assert c == 1, (c, o[:80]); t = t.replace(o, n)
blocks = t.split("```markdown\n")
assert len(blocks) == 3
b1 = blocks[1].split("\n```", 1); b2 = blocks[2].split("\n```", 1)
assert b1[0] == old.MANAGED and b2[0] == old.PROJECT, "the report's blocks are not v3.9's texts"
t = blocks[0] + "```markdown\n" + MANAGED + "\n```" + b1[1] + "```markdown\n" + PROJECT + "\n```" + b2[1]
rep("the runner deriving not applicable from the diff itself.",
    "the runner deriving not applicable from the diff itself, the migration guards applying whenever the owning model, its mapping or its configuration changes.")
rep("## 7. What the plan took: v3.4 to v3.9", "## 7. What the plan took: v3.4 to v3.10")
rep("corrected | In v3.9 |",
    "corrected | In v3.9 |\n"
    "| Codex round 13 on v3.9: the protected completer as the only completion route and the record authoritative over the PR description, the "
    "protected publisher and a pinned status, quota on the stage the routing selects, the build manifest's schema with each field's authority and "
    "the envelope by a protected release job, the receipt written at cutover, the rollback target qualified, a hunt per port, the Learn MCP only in "
    "the research profile, fail-first evidence and the generated-file inventory in the rules, an Azure rehearsal before the pilot's go | In v3.10 |")
io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("report updated", len(t), "blocks", t.count("```markdown"), "managed", count(MANAGED), "project", count(PROJECT)[0], held(PROJECT)[0], "guards", len(GUARDS))
