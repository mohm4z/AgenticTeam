"""Apply the drafters' patch files in order; report every OLD that is not found exactly once; collect the plan reps."""
import importlib.util, glob, os, sys, json
SRC = r"F:/ZatProj/ClaudeCode/AgenticTeam/src-v2"
APPLY = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v6/apply"
ORDER = ["lease-claim", "isolation-generator", "baseline-review", "test-hold", "sync-rule", "release-artifact-db",
         "prod-auth-hotfix", "health-incident", "app-git-replay", "app-claims-monitors", "app-gpu-focus-board", "plan-fidelity"]
only = sys.argv[1:]  # optional: a subset of areas
files = {f: open(os.path.join(SRC, f), encoding="utf-8").read() for f in ("data.js", "app.js", "shell.html")}
sizes0 = {f: len(v) for f, v in files.items()}
plan_reps, failures, applied = [], [], []
for area in ORDER:
    if only and area not in only: continue
    p = os.path.join(APPLY, area + ".py")
    if not os.path.exists(p): failures.append((area, "-", "NO PATCH FILE")); continue
    spec = importlib.util.spec_from_file_location("m_" + area.replace("-", "_"), p); m = importlib.util.module_from_spec(spec)
    try: spec.loader.exec_module(m)
    except Exception as e: failures.append((area, "-", f"IMPORT ERROR {e!r}")); continue
    reps = getattr(m, "REPS", {})
    for f in ("data.js", "app.js", "shell.html"):
        for i, (old, new) in enumerate(reps.get(f, [])):
            c = files[f].count(old)
            if c != 1: failures.append((area, f"{f}#{i+1}", f"found {c}: {old[:110]!r}")); continue
            files[f] = files[f].replace(old, new); applied.append((area, f, i + 1, len(new) - len(old)))
    for i, (old, new) in enumerate(reps.get("plan", [])): plan_reps.append((area, i + 1, old, new))
for f, v in files.items():
    open(os.path.join(SRC, f), "w", encoding="utf-8", newline="\n").write(v)
json.dump({"plan_reps": plan_reps, "failures": failures, "applied": applied}, open(os.path.join(APPLY, "_report.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("applied:", len(applied), {f: f"{sizes0[f]}->{len(files[f])}" for f in files})
print("plan reps:", len(plan_reps))
print("failures:", len(failures))
for x in failures: print("  FAIL", x[0], x[1], x[2][:160])
