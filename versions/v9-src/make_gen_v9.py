# Builds gen_plan_v9.py (the v3.5 plan generator) from gen_plan_v8.py, with exact, counted edits.
import io
S = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad"
src = io.open(S + "/v7/gen_plan_v8.py", encoding="utf-8").read()

V35 = ("Version 3.5 adds the rules files: an organisation rules file every session loads (Claude's managed CLAUDE.md and Codex's "
       "global AGENTS.md), a project AGENTS.md template whose every line names the guard test that holds it, seven path rules, the "
       "19 guard-test templates, the twelve skills cut from that project's pipeline manual, the first ten tools to port, and one "
       "report shape everywhere.")

R10 = ("<tr><td>v3.5: the rules files</td><td>v3.4, against the same project's rules files (99 KB loaded at every start, 259 KB of detail behind them) and its 788-line pipeline manual</td>"
       "<td><b>Not a Codex round.</b> The plan named the rule layers but not their text; twelve team rules sat in the project file though they hold "
       "for every project; two report shapes disagreed (the evidence report and the SubagentStop check); the manual mixed commands, lessons and history "
       "in one skill; and nothing said which of that project's tools to port first</td>"
       "<td>v3.5: a seven-rung ladder that puts each rule on the most mechanical place that can hold it (guard test, hook, CLI step, skill, path rule, "
       "project file, organisation file); the organisation rules file (41 lines, 28 rules) and the project template (39 lines, 24 rules), both far under "
       "the 200-line guidance; seven path rules; 19 guard-test templates; the manual cut into twelve skills, about 40% of it left behind; the first ten "
       "tools to port in Phase 0; one report shape: RESULT · SCOPE · REUSE · CLEANUP · TESTS · MODELS · UNVERIFIED · RISKS</td></tr>")

edits = [
 ("R9 = ", "V35 = " + repr(V35) + "\nR10 = " + repr(R10) + "\nR9 = "),
 ('f"Version 3.4 · 2026-12-09 ·', 'f"Version 3.5 · 2026-12-09 ·'),
 ('and {rounds}. {V34} The model behind sections', 'and {rounds}. {V34} {V35} The model behind sections'),
 ('" " + V34 + "</p>"', '" " + V34 + " " + V35 + "</p>"'),
 ("rep('<tr><td>Round 4: the live map</td>', R9 + ", "rep('<tr><td>Round 4: the live map</td>', R10 + R9 + "),
 ('"Agentic Factory plan v3.4 (', '"Agentic Factory plan v3.5 ('),
 ('ten agents and the built practices; Codex rounds 5', 'ten agents and the built practices, the rules files; Codex rounds 5'),
]
for i, (old, new) in enumerate(edits, 1):
    c = src.count(old)
    assert c == 1, (i, c, old[:80])
    src = src.replace(old, new)
io.open(S + "/v8/gen_plan_v9.py", "w", encoding="utf-8", newline="\n").write(src)
print("gen_plan_v9.py written", len(src))
