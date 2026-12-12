// After patch310: each new phrase sits exactly in the steps it names; the critics and refuters are lit in steps 29 and 33.
global.window = {};
const src = require("fs").readFileSync(process.argv[2], "utf8");
const M = new Function(src + ";return {STEPS};")();
const where = w => M.STEPS.map((s, i) => JSON.stringify(s).includes(w) ? i + 1 : 0).filter(Boolean).join(",");
const want = {
  "a small item's included": "6", "the guard id GRD-CANCEL-NO-SHIP": "7", "names GRD-CANCEL-NO-SHIP": "8", "neither duplicated nor erased": "8",
  "the hunt list's digests": "13", "posted by Dev 3 as a blocking thread": "13", "pinned context factory/publication": "14",
  "the record binds (the PR description is a display copy": "14", "the only completion route for the lead and the deputy": "16",
  "argue when the decision table requires it": "18", "protected run #G44": "19", "GRD-CANCEL-NO-SHIP's receipt (run #G44": "21",
  "qualified and retained with their compatibility": "28", "before QA deployment #137": "29", "naming #139's checked deployment": "29",
  "PR 59 and PR 60 are routed on their own diffs": "29", "a protected release job publishes the deployment envelope ENV-0412": "30",
  "the protected release job published after CR-0412": "31", "its qualification QR-0412 against DR-0412": "31",
  "approved superseding disposition": "32", "the PM's new authorization and its own rollback envelope": "32",
  "envelope ENV-0413, live at 17:45 by receipt DR-0413": "33", "each port is routed on its own diff": "33"};
const lit = {29: ["d3crit", "d3rev"], 33: ["d1crit", "d1rev"]};
let bad = 0;
for (const [w, s] of Object.entries(want)) { const got = where(w); if (got !== s) { bad++; console.log("MISS", w, "want", s, "got", got || "none"); } }
for (const [n, ids] of Object.entries(lit)) { const st = M.STEPS[n - 1];
  for (const id of ids) if (!st.act.includes(id) || !st.e.some(e => e.includes(id))) { bad++; console.log("MISS lit", n, id); } }
console.log("landing misses", bad, "of", Object.keys(want).length + 4);
