# Builds gen_plan_v8.py (the v3.4 plan generator) from gen_plan_v7.py, with exact, counted edits.
import io
S = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad"
src = io.open(S + "/v6/gen_plan_v7.py", encoding="utf-8").read()

V34 = ("Version 3.4 is not a Codex round: it compares v3.3 with a working project's own pipeline, skills, hooks and guard tests; "
       "seven of the 17 agents carried one or two skills each and become skills (10 agents, 36 on the map), and six practices "
       "that project runs every day join the factory.")

R9 = ("<tr><td>v3.4: ten agents, the built practices</td><td>v3.3, compared with a working project's own pipeline, skills, hooks and guard tests</td>"
      "<td><b>Not a Codex round.</b> Seven of the 17 agents carried one or two skills each; the same skills sat in two packs (dependency-check and secrets-scan, "
      "contract-first, go-no-go-brief and rollback-plan); the tools were described but not built; and six practices that project runs every day were missing: "
      "rules as tests from the start, a hunt with a refuter after the coder, the coder's report checked against the disk, test selection, guard hooks with "
      "their own tests, and a scout, a spec linter and resumable run state</td>"
      "<td>v3.4: domain-checker and uat-assistant become the business-analyst's skills, test-case-writer the QA engineer's own skills, researcher a skill run "
      "in a session with no repository, scrum-master a scheduled CLI job with no model, release-assistant part of lead-assistant and vuln-triager part of "
      "security-reviewer (10 agents, 36 on the map); each skill sits in one pack; every rule a machine can check is a guard test from the design on; after "
      "the coder the critic hunts the task's real files and the pr-reviewer refutes each finding; the qa-verifier checks the coder's evidence report against "
      "the disk; test-select picks the affected tests and the whole suite runs once on the integration PR; the two guard hooks are ported from a tested "
      "project guard; a Sonnet scout precedes the spec, spec-check lints it, the launcher's state lines make a stopped session resumable, and the factory "
      "CLI tests its own scripts</td></tr>")

edits = [
 ('P = ROOT + "/Agentic-Factory-Plan.html"', 'P = os.environ.get("PLAN_OUT", ROOT + "/Agentic-Factory-Plan.html")'),
 ('ROUND8 = sys.argv[3] if len(sys.argv) > 3 else None   # optional: a sentence about Codex round 8 (this version)',
  'ROUND8 = sys.argv[3] if len(sys.argv) > 3 else None   # a sentence about Codex round 8, or @file\n'
  'if ROUND8 and ROUND8.startswith("@"): ROUND8 = open(ROUND8[1:], encoding="utf-8").read().strip()\n'
  'V34 = ' + repr(V34) + '\n'
  'R9 = ' + repr(R9)),
 ('f"Version 3.3 · 2026-12-09 ·', 'f"Version 3.4 · 2026-12-09 ·'),
 ('and {rounds}. The model behind sections', 'and {rounds}. {V34} The model behind sections'),
 ('(" " + ROUND6 if ROUND6 else "") + (" " + ROUND7 if ROUND7 else "") + (" " + ROUND8 if ROUND8 else "") + "</p>"',
  '(" " + ROUND8 + "." if ROUND8 else "") + " " + V34 + "</p>"'),
 ('("; " + ROUND8 if ROUND8 else "")', '(". " + ROUND8 if ROUND8 else "")'),
 ("rep('<tr><td>Round 4: the live map</td>', (r8 if ROUND8 else \"\")",
  "rep('<tr><td>Round 4: the live map</td>', R9 + (r8 if ROUND8 else \"\")"),
 ('"Agentic Factory plan v3.3 (the cycle to production, release branches, authority classes, the lease generation, the tree hash, fix-only PRs, no product owner, the agents layer; Codex rounds 5"',
  '"Agentic Factory plan v3.4 (the cycle to production, release branches, authority classes, the lease generation, the tree hash, fix-only PRs, no product owner, the agents layer, ten agents and the built practices; Codex rounds 5"'),
 ('left = {w: t.count(w) for w in [', 'left = {w: t.count(w) for w in ["domain-checker", "uat-assistant", "test-case-writer", "release-assistant", "vuln-triager", "scrum-master agent", "1 1 In round", '),
]
for i, (old, new) in enumerate(edits, 1):
    c = src.count(old)
    assert c == 1, (i, c, old[:80])
    src = src.replace(old, new)
io.open(S + "/v7/gen_plan_v8.py", "w", encoding="utf-8", newline="\n").write(src)
print("gen_plan_v8.py written", len(src))

# post_plan2: post_plan.py with the plan path from PLAN_OUT
pp = io.open(S + "/v6/post_plan.py", encoding="utf-8").read()
old = 'PLAN = r"F:/ZatProj/ClaudeCode/AgenticTeam/Agentic-Factory-Plan.html"'
assert pp.count(old) == 1
pp = pp.replace(old, 'import os\nPLAN = os.environ.get("PLAN_OUT", r"F:/ZatProj/ClaudeCode/AgenticTeam/Agentic-Factory-Plan.html")')
io.open(S + "/v7/post_plan2.py", "w", encoding="utf-8", newline="\n").write(pp)
print("post_plan2.py written")

# the round-8 sentence as v3.3 carried it
t = io.open(r"F:/ZatProj/ClaudeCode/AgenticTeam/Agentic-Factory-Plan.html", encoding="utf-8").read()
i = t.find("In round 8 Codex read v3.2", t.find("rows record them.")); j = t.find("</p>", i)
assert i > 0 and j > i
io.open(S + "/v7/round8.txt", "w", encoding="utf-8", newline="\n").write(t[i:j])
print("round8.txt", j - i)
