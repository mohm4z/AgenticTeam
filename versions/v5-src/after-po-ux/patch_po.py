"""Remove the Product Owner from the model: the BA owns the backlog, the business owner decides and signs."""
import re, json, sys
D = r"F:/ZatProj/ClaudeCode/AgenticTeam/src-v2/data.js"
A = r"F:/ZatProj/ClaudeCode/AgenticTeam/src-v2/app.js"
t = open(D, encoding="utf-8").read(); n0 = len(t)
log = []

def bal_end(s, i):
    """index of the brace that closes the first '{' at or after i"""
    j = s.find("{", i); d = 0; q = None; k = j
    while k < len(s):
        ch = s[k]
        if q:
            if ch == "\\": k += 2; continue
            if ch == q: q = None
        elif ch in "\"'`": q = ch
        elif ch == "{": d += 1
        elif ch == "}":
            d -= 1
            if d == 0: return k
        k += 1
    raise SystemExit("unbalanced at " + str(i))

def drop_entry(s, key):
    i = s.find(key); assert i >= 0, key
    j = bal_end(s, i) + 1
    if s[j] == ",": j += 1
    k = i
    while s[k-1] in " \t": k -= 1
    if s[k-1] == "\n": k -= 1
    log.append(f"dropped {key[:28]} ({j-k} B)")
    return s[:k] + s[j:]

def rep(a, b, n=1):
    global t
    c = t.count(a)
    if c != n: raise SystemExit(f"expected {n} got {c}: {a[:80]}")
    t = t.replace(a, b); log.append(f"rep x{c}: {a[:50]}")

def scan_array(s, i):
    """s[i]=='[' -> index after the matching ']' (string-aware)"""
    d = 0; q = None; k = i
    while k < len(s):
        ch = s[k]
        if q:
            if ch == "\\": k += 2; continue
            if ch == q: q = None
        elif ch in "\"'`": q = ch
        elif ch == "[": d += 1
        elif ch == "]":
            d -= 1
            if d == 0: return k + 1
        k += 1
    raise SystemExit("unbalanced [ at " + str(i))

# 1. the person, the agent definition, the instance
t = drop_entry(t, 'po:{t:"Product Owner"')
t = drop_entry(t, '"po-assistant":{')
rep('poa:{a:"po-assistant",room:"o-ba",owner:"ba"},', '')

# 2. agents arrays: remove "poa"
def fix_agents(m):
    arr = json.loads("[" + m.group(1) + "]")
    arr = [x for x in arr if x != "poa"]
    return "agents:" + json.dumps(arr, ensure_ascii=False, separators=(",", ":"))
t, c = re.subn(r'agents:\[([^\]]*)\]', fix_agents, t); log.append(f"agents arrays scanned {c}")
# then every other "poa" token is the acting instance -> the business-analyst instance
c = t.count('"poa"'); t = t.replace('"poa"', '"bana"'); log.append(f'"poa"->"bana" x{c}')

# 3. act / e arrays of the steps: "po" -> "biz", deduped
def fix_steps(s):
    out = []; pos = 0; n = 0
    for m in re.finditer(r'act:\[', s):
        i = m.start()
        if i < pos: continue
        j = scan_array(s, m.end() - 1)
        act = json.loads(s[m.end()-1:j])
        seg = s[pos:i]; out.append(seg)
        act2 = []
        for x in act:
            x = "biz" if x == "po" else x
            if x not in act2: act2.append(x)
        out.append("act:" + json.dumps(act2, ensure_ascii=False, separators=(",", ":")))
        pos = j
        if s.startswith(",e:[", pos):
            k = scan_array(s, pos + 3)
            e = json.loads(s[pos+3:k]); e2 = []
            for p in e:
                p = ["biz" if x == "po" else x for x in p]
                if p[0] != p[1] and p not in e2: e2.append(p)
            out.append(",e:" + json.dumps(e2, ensure_ascii=False, separators=(",", ":")))
            pos = k
        n += 1
    out.append(s[pos:]); log.append(f"act/e arrays rewritten {n}")
    return "".join(out)
t = fix_steps(t)

# 4. mon objects: po -> biz, merged when biz exists
def fix_mon(s):
    out = []; pos = 0; n = 0; merged = 0
    for m in re.finditer(r'mon:\{', s):
        i = m.start()
        if i < pos: continue
        j = bal_end(s, i)
        body = s[m.end():j]
        # parse key:[...] pairs
        items = []; k = 0
        while k < len(body):
            mm = re.match(r'\s*,?\s*(\w+):', body[k:])
            if not mm: break
            key = mm.group(1); k += mm.end()
            e = scan_array(body, k); arr = json.loads(body[k:e]); k = e
            items.append([key, arr])
        if not items or k < len(body) - 1 and body[k:].strip(" ,"):
            raise SystemExit("mon parse failed near " + body[:80])
        keys = [x[0] for x in items]
        if "po" in keys:
            if "biz" in keys:
                biz = next(x for x in items if x[0] == "biz"); po = next(x for x in items if x[0] == "po")
                biz[1] = biz[1] + [v for v in po[1] if v not in biz[1]]; items = [x for x in items if x[0] != "po"]; merged += 1
            else:
                for x in items:
                    if x[0] == "po": x[0] = "biz"
            n += 1
        out.append(s[pos:i]); out.append("mon:{" + ",".join(f"{k2}:{json.dumps(v, ensure_ascii=False, separators=(',', ':'))}" for k2, v in items) + "}")
        pos = j + 1
    out.append(s[pos:]); log.append(f"mon objects with po: {n} (merged {merged})")
    return "".join(out)
t = fix_mon(t)

# 5. the texts: the specific sentences first, the generic words last
rep('Works in Claude Code with the business-analyst, po-assistant, domain-checker and uat-assistant agents, in a session with no source code access."',
    'Works in Claude Code with the business-analyst, domain-checker and uat-assistant agents, in a session with no source code access. Owns the backlog with the business owner: there is no product owner on this team, so the BA proposes and the business owner decides."')
rep('"Runs outcome-brief on the request and value-sizing with the PO; creates the Feature in Boards."',
    '"Runs outcome-brief on the request and value-sizing; proposes the priority and the non-goals, which the business owner decides (there is no product owner); creates the Feature in Boards."')
rep('sub:"BA + Product Owner"', 'sub:"Business Analyst · no product owner"')
rep('The Product Owner sets the priority and the non-goals, signs the business acceptance at UAT and accepts the result at the end.',
    'There is no product owner on this team: the BA owns the backlog, and the business owner sets the priority and the non-goals on the BA\'s brief, signs the business acceptance at UAT and accepts the result at the end.')
rep('Describes the problem, who has it and why it matters, not a solution. Answers questions, and sends the business users who run UAT."',
    'Describes the problem, who has it and why it matters, not a solution. Answers questions, and sends the business users who run UAT. Decides what a product owner would decide elsewhere: the priority and the non-goals on the BA\'s outcome brief, the business acceptance at UAT on the users\' recorded evidence, and the Feature\'s acceptance at the end."')
rep('"Names the business users who run the UAT scripts and reports what does not match the business; the PO signs on their evidence."],',
    '"Sets the Feature\'s priority and non-goals on the outcome brief the BA drafted; rules on business disputes the argue leaves open, as clarifications before the design is baselined.","Names the business users who run the UAT scripts and reports what does not match the business; signs the business acceptance of a release candidate on their recorded evidence.","Accepts or rejects the Feature after every child is closed and the release is live; a rejection keeps the Feature open with a follow-up item."],')
rep('"business-analyst":{k:"advisory",auth:"D",model:"Sonnet",does:"Drafts the stories and their acceptance criteria from the outcome brief,',
    '"business-analyst":{k:"advisory",auth:"D",model:"Sonnet",does:"Drafts the outcome brief from the raw request (the measurable goal, the value, the non-goals, the risks and a priority suggestion; draft only, the business owner decides), then the stories and their acceptance criteria from the outcome brief,')
rep('in:"Outcome brief, domain pack, glossary, the Figma frames by version",out:"Stories with Given/When/Then acceptance, process map, open questions",skills:["story-writer",',
    'in:"The request text, then the outcome brief, domain pack, glossary, the Figma frames by version",out:"outcome-brief.md on the Feature; stories with Given/When/Then acceptance, process map, open questions",skills:["outcome-brief","value-sizing","story-writer",')
rep('who:"BA · PO · UAT"', 'who:"BA · UAT"')
rep('own:["PO","human"]', 'own:["BA","human"]')
rep('who:"BA → Business Owner, PO"', 'who:"BA → Business Owner"')
rep('+ PO + uat-assistant"', '+ Business Owner + uat-assistant"')
rep('+ GRC officer + PO"', '+ GRC officer + Business Owner"')
rep('· 1 → PO"', '· 1 → business owner"')
rep('→ PO"', '→ Business Owner"')
rep('the business owner or the PO', 'the business owner', 2)
rep('The PO rules on scope; the business owner on meaning.', 'The business owner rules on scope and on meaning; the BA records the ruling on the story.')
rep('for the PO to rank', 'for the BA to rank with the business owner', 3)
rep('"The Business Analyst, with the Product Owner. It becomes a Feature',
    '"The Business Analyst, with the business owner; this team has no product owner, so the BA owns the backlog and the business owner decides the priority, the non-goals and the acceptance. It becomes a Feature')
rep('"The PO decides: fix on release/X.Y (a new RC), or release without the story."',
    '"The business owner decides, advised by the BA: fix on release/X.Y (a new RC), or release without the story."')
rep('"BA + po-assistant → Product Owner"', '"BA + business-analyst → Business Owner"')
c = t.count('po-assistant'); t = t.replace('po-assistant', 'business-analyst'); log.append(f"po-assistant->business-analyst x{c}")
for a, b in [("the Product Owner", "the business owner"), ("The Product Owner", "The business owner"), ("Product Owner", "Business Owner"),
             ("the PO's", "the business owner's"), ("The PO's", "The business owner's")]:
    c = t.count(a); t = t.replace(a, b); log.append(f"{a} x{c}")
t, c = re.subn(r"\bthe PO\b", "the business owner", t); log.append(f"the PO x{c}")
t, c = re.subn(r"\bThe PO\b", "The business owner", t); log.append(f"The PO x{c}")
# the BA's desk moves to the middle of the office
rep('ba:{t:"Business Analyst",room:"o-ba",pos:[-3.2,0]', 'ba:{t:"Business Analyst",room:"o-ba",pos:[0,0]')

left = [m.start() for m in re.finditer(r"\bPO\b|\"po\"|\bpoa\b|po-assistant|Product Owner", t)]
print("\n".join(log))
print("leftovers:", len(left), [t[max(0,i-40):i+30].replace("\n", " ") for i in left[:8]])
open(D, "w", encoding="utf-8", newline="\n").write(t)
print("data.js", n0, "->", len(t))

# app.js: one desk in Analysis, two agents on its shelf
a = open(A, encoding="utf-8").read(); n1 = len(a)
old = '/* analysis: BA + PO, three agents on the shelf, the whiteboard */\nworkstation("ba");workstation("po",{wide:3.6});agentShelf("o-ba",["poa","bana","dchk"],0,-3.3);addBoard("o-ba");'
assert a.count(old) == 1, "app analysis block"
a = a.replace(old, '/* analysis: the BA alone (no product owner on this team), two agents on the shelf, the whiteboard */\nworkstation("ba",{wide:3.6});agentShelf("o-ba",["bana","dchk"],0,-3.3);addBoard("o-ba");')
open(A, "w", encoding="utf-8", newline="\n").write(a)
print("app.js", n1, "->", len(a))
