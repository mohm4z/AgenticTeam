"""After gen_plan_v6.py: apply the drafters' plan pairs (apply/_report.json) to the generated plan; write only when every OLD occurs exactly once."""
import json, re, sys
APPLYDIR = sys.argv[1] if len(sys.argv) > 1 else "apply"
import os
PLAN = os.environ.get("PLAN_OUT", r"F:/ZatProj/ClaudeCode/AgenticTeam/Agentic-Factory-Plan.html")
REP = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v6/" + APPLYDIR + "/_report.json"
t = open(PLAN, encoding="utf-8").read(); n0 = len(t)
fails, skipped, done = [], [], 0
for area, i, old, new in json.load(open(REP, encoding="utf-8"))["plan_reps"]:
    c = t.count(old)
    if c == 0 and t.count(new) >= 1: skipped.append((area, i, "already in the plan")); continue
    if c == 0:
        m = list(re.finditer(r"\s+".join(re.escape(w) for w in old.split()), t))
        if len(m) == 1: t = t[:m[0].start()] + new + t[m[0].end():]; done += 1; continue
        if area == "plan-fidelity" and i == 5:
            m = list(re.finditer(r"<li><b>Before kickoff:</b>.*?</li>", t, re.S))
            if len(m) == 1: t = t[:m[0].start()] + new + t[m[0].end():]; done += 1; continue
        if area == "plan-fidelity" and i == 3: skipped.append((area, i, "the generator already rewrote the ruling line without the PO")); continue
    if c != 1: fails.append((area, i, c, old[:120])); continue
    t = t.replace(old, new); done += 1
if fails:
    print("post_plan: NOT written;", len(fails), "pairs failed:")
    for f in fails: print("  FAIL", f[0], f"#{f[1]}", "count", f[2], repr(f[3]))
else:
    open(PLAN, "w", encoding="utf-8", newline="\n").write(t)
    print(f"post_plan: {done} pairs applied, {len(skipped)} skipped {skipped}, {n0} -> {len(t)} bytes")
left = {w: t.count(w) for w in ["Product Owner", " PO ", "the PO", "po-assistant", "ROUND7_FIXES", "ROUND8_", "sync PR", "one artifact per tag", "returns-ui", "15 agent", "18 agent", "44 instances", "never an agent file"]}
print("leftovers:", left)
