"""Build verdicts8.md from the round-8 verification workflow output (argv[1]) and the per-area JSON files; print the overview."""
import json, os, sys
OUT = sys.argv[1]
V8 = r"C:\Users\Mohm4z\AppData\Local\Temp\claude\s\778423701887\scratchpad\verify8"
d = json.load(open(OUT, encoding="utf-8"))
res = d["result"] if isinstance(d, dict) else d
md, over = [], []
tot = conf = part = refd = cr = fr = 0
for g in res:
    p = os.path.join(V8, g["key"] + ".json")
    f = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
    byid = {c["id"]: c for c in (f or {}).get("claims", [])}
    rf = {x["id"]: x for x in (g.get("refute") or [])}
    md.append(f"# {g['key']}\n")
    if g.get("notes"): md.append(f"NOTES: {g['notes']}\n")
    row = []
    for c in g["claims"]:
        tot += 1; v = c["verdict"]; conf += v == "confirmed"; part += v == "partly"; refd += v == "refuted"
        fc = byid.get(c["id"], {}); r = rf.get(c["id"]); tag = ""
        if r:
            if r["claim_refuted"]: tag += "!C"; cr += 1
            if r["fix_refuted"]: tag += "!F"; fr += 1
        row.append(f"{c['id']}:{v[:4]}/{c['size']}{tag}")
        md.append(f"## {c['id']} — {v} / {c['size']}\nEVIDENCE: {fc.get('evidence', '(no file)')}\nFIX: {fc.get('fix', '')}\nSEES: {fc.get('user_sees', '')}\n")
        if r: md.append(f"REFUTER: claim_refuted={r['claim_refuted']} fix_refuted={r['fix_refuted']}\nREASON: {r['reason']}\nBETTER: {r.get('better_fix', '')}\n")
    over.append(f"{g['key']}: " + " ".join(row) + ("" if f else "  [no json file]"))
open(r"C:\Users\Mohm4z\AppData\Local\Temp\claude\s\778423701887\scratchpad\v6\verdicts8.md", "w", encoding="utf-8").write("\n".join(md))
print("\n".join(over))
print(f"claims {tot}: confirmed {conf}, partly {part}, refuted {refd}; refuters: claim refuted {cr}, fix refuted {fr}; md bytes {sum(len(x) for x in md)}")
