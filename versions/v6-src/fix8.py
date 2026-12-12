"""The 8 pairs apply_all could not place: 2 already covered by other areas (skipped), 6 re-anchored on the current text."""
import importlib.util, os
SRC = r"F:/ZatProj/ClaudeCode/AgenticTeam/src-v2"
APPLY = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v6/apply"
def reps_of(area):
    p = os.path.join(APPLY, area + ".py"); spec = importlib.util.spec_from_file_location("m", p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.REPS
F = {f: open(os.path.join(SRC, f), encoding="utf-8").read() for f in ("data.js", "app.js", "shell.html")}
def rep(f, a, b):
    c = F[f].count(a)
    if c != 1: raise SystemExit(f"{f}: expected 1 got {c}: {a[:100]!r}")
    F[f] = F[f].replace(a, b)
# test-hold #9/#10 (target-before SHAs already there from sync-rule): harmonise the sync wording with the fix-only rule (N9/F6)
rep("data.js", '"PR 55 · PR 56 (forward-port) · sync PR 57"', '"PR 55 · PR 56 (forward-port) · fix-only PR 57"')
rep("data.js", 'sync PR 57 main @ 4e21a07 into sprint/08 @ 1f6c2d8 → 6d7e1f3', 'fix-only PR 57: PR 56 (main @ 4e21a07) cherry-picked onto sprint/08 @ 1f6c2d8 → 6d7e1f3')
rep("data.js", '"PR 58 · PR 59 (forward-port) · sync PR 60"', '"PR 58 · PR 59 (forward-port) · fix-only PR 60"')
rep("data.js", 'sync PR 60 main @ 8b3e6c1 into sprint/08 @ 6d7e1f3 → 2c8f0d9', 'fix-only PR 60: PR 59 (main @ 8b3e6c1) cherry-picked onto sprint/08 @ 6d7e1f3 → 2c8f0d9')
rep("data.js", '"PR 61 · PR 62 (forward-port) · PR 63 (sync)"', '"PR 61 · PR 62 (forward-port) · fix-only PR 63"')
# release-artifact-db #18: the step 29 env, whose "env:{" prefix now carries a test entry
old, new = reps_of("release-artifact-db")["data.js"][17]
assert old.startswith("env:{") and new.startswith("env:{")
rep("data.js", old[5:], new[5:])
# app-git-replay #5: the sync event moves the sprint tip (the sync branch was rewritten by sync-rule)
rep("app.js", 'if(b)(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,fp:g.fp,pr:g.pr,base:g.base,into:g.into,k})}',
    'if(b){(b.syncs=b.syncs||[]).push({from:g.from,sha:g.sha,fp:g.fp,pr:g.pr,base:g.base,into:g.into,k});b.tip=g.into}}')
# app-claims-monitors #2: merged with health-incident's SV(k-1)
old, new = reps_of("app-claims-monitors")["app.js"][1]
assert "STEPS[k-1]" in old and "STEPS[k-1]" in new
rep("app.js", old.replace("STEPS[k-1]", "SV(k-1)"), new.replace("STEPS[k-1]", "SV(k-1)"))
# plan-fidelity #1: the UAT room header
rep("data.js", 'sub:"business owner signs",k:"env",x:43', 'sub:"users record · business owner signs",k:"env",x:43')
for f, v in F.items(): open(os.path.join(SRC, f), "w", encoding="utf-8", newline="\n").write(v)
print("fix8 applied:", {f: len(v) for f, v in F.items()}, "| residual 'sync PR':", F["data.js"].count("sync PR"), "| boardCards:", F["app.js"].count("boardCards"))
