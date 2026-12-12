#!/bin/bash
# v3.10: patch the model, validate, build and render the map, generate and render the plan, align the report, save the set.
set -e -o pipefail
S=/c/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad
A=/f/ZatProj/ClaudeCode/AgenticTeam
echo "== 1 patch the model"; python $S/v17/patch310.py $A/src
echo "== 2 validate"; cd $S/v4 && node $S/v4/check.js $A/src/data.js $S/v4/model.json | tail -3
node $S/v17/land310.js $A/src/data.js | tail -1
echo "== 3 build the map"; cd $A/src && python build.py three-bundle.js | tail -2; stat -c 'map bytes %s' $A/Agentic-Factory-Live-3D.html
echo "== 4 render the map"; cp $S/v4/shots/report.json $S/v17/report.v39.json
cd $S/v4 && python $S/v4/check_render.py > $S/v17/render_out.txt 2>&1
python - <<'EOF'
import json
S = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/"
def flat(d, pre=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict): out.update(flat(v, pre + k + "."))
        elif isinstance(v, list): out[pre + k] = ("list", len(v), v if k == "errors" else None)
        else: out[pre + k] = v
    return out
a = flat(json.load(open(S + "v17/report.v39.json", encoding="utf-8"))); b = flat(json.load(open(S + "v4/shots/report.json", encoding="utf-8")))
diff = {k: (a.get(k), b.get(k)) for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k) and not k.endswith(".walk") and not k.endswith(".pick")}
print("map render: agents", b.get("gl.agents_list"), "beacons", b.get("gl.agents_on.beacons"), "steps", b.get("gl.f3.steps"),
      "gl errors", b.get("gl.errors")[1], "nogl errors", b.get("nogl.errors")[1], "differences from v3.9:", diff or "none")
EOF
echo "== 5 the plan"; export PLAN_OUT=$S/v17/plan310.html
cd $S && python $S/v17/gen_plan_v14.py 1 1 "@$S/v7/round8.txt" | tail -c 120; echo
cd $S/v7
for a in apply apply8 apply8x; do python $S/v7/post_plan2.py $a | tail -1 | cut -c1-100; done
python $S/v7/post34.py | tail -1 | cut -c1-100
python $S/v8/post35.py | tail -1 | cut -c1-100
python $S/v12/post36.py | tail -1 | cut -c1-120
python $S/v12/post37.py | tail -1 | cut -c1-120
python $S/v14/post38.py | tail -1 | cut -c1-120
python $S/v17/post39b.py | tail -1 | cut -c1-120
python $S/v17/post310.py | tail -1
python - <<'EOF'
import io, re
t = io.open(r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v17/plan310.html", encoding="utf-8").read()
bad = {g: (len(re.findall(f"<{g}[ >]", t)), t.count(f"</{g}>")) for g in ["div", "table", "thead", "tbody", "tr", "td", "th", "ul", "ol", "li", "pre", "p", "h2", "h3", "code"]}
bad = {g: v for g, v in bad.items() if v[0] != v[1]}
print("plan bytes", len(t.encode("utf-8")), "sections", t.count("<h2"), "unbalanced tags", bad or "none",
      "v3.10 label", t.count("v3.10"), "leftovers", {w: t.count(w) for w in ["verify.ps1", "spec.md", "but a small one", "cannot exclude it", "Checks the hand-off shape", "tagged data"]})
EOF
cp $PLAN_OUT $A/Agentic-Factory-Plan.html
echo "== 6 render the plan"; python $S/v17/shot310.py
echo "== 7 the report"; python $S/v17/report310.py
echo "== 8 save the set"; V=$A/versions/v14-src; mkdir -p $V
cp $A/src/data.js $A/src/app.js $A/src/shell.html "$A/reports/Bayan practices for the factory.md" $V/
cp $A/Agentic-Factory-Plan.html $V/Agentic-Factory-Plan.v3.10.html
cp $S/v17/texts310.py $S/v17/patch310.py $S/v17/land310.js $S/v17/make_gen_v14.py $S/v17/gen_plan_v14.py $S/v17/post39b.py $S/v17/post310.py $S/v17/report310.py $S/v17/shot310.py $S/v17/run310.sh $V/
ls $V | wc -l
echo "== done"
