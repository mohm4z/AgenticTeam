// After patch39: each new phrase sits in the step it names, and in no other; prvL is lit only in step 21.
global.window = {};
const src = require("fs").readFileSync(process.argv[2], "utf8");
const M = new Function(src + ";return {STEPS};")();
const where = w => M.STEPS.map((s, i) => JSON.stringify(s).includes(w) ? i + 1 : 0).filter(Boolean).join(",");
const want = {"prvL": "21", "baseline specs/<feature>/SPEC.md.": "5", "design attestation as its required status": "7",
  "first protected PASS on PR 44's reviewed revision": "8", "protected runner runs the pinned entry point directly": "13",
  "status-only publisher posts the journaled": "14", "compares the hunt journal": "16", "records the guard's first protected PASS": "19",
  "immutable build manifest: the source commit 1f6c2d8": "23", "writes rc.2's build manifest": "26", "promoted to UAT": "27",
  "protected rollback mode under the recorded": "28", "its row-4 hunt by the Codex critic": "29", "the deployment envelope written after CR-0412": "31",
  "1210 with the guard's receipt": "32", "DR-0412 for the deployment live at the failure": "33", "migration tag": "15"};
let bad = 0;
for (const [w, s] of Object.entries(want)) { const got = where(w); if (!got.split(",").includes(s)) { bad++; console.log("MISS", w, "want", s, "got", got); } else console.log("ok", s, got === s ? "" : "(also " + got + ")", w.slice(0, 40)); }
console.log("landing misses", bad);
