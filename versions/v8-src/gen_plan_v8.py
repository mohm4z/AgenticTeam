import json, re, sys, html, shutil, os
V = r"C:/Users/Mohm4z/AppData/Local/Temp/claude/s/778423701887/scratchpad/v4"
ROOT = r"F:/ZatProj/ClaudeCode/AgenticTeam"
P = os.environ.get("PLAN_OUT", ROOT + "/Agentic-Factory-Plan.html")
BASE = ROOT + "/codex/plan-v1.2-backup.html"          # the pristine v1.2: read only, never written
ROUND6 = sys.argv[1] if len(sys.argv) > 1 else None   # optional: a sentence about Codex round 6
ROUND7 = sys.argv[2] if len(sys.argv) > 2 else None   # optional: a sentence about Codex round 7
ROUND8 = sys.argv[3] if len(sys.argv) > 3 else None   # a sentence about Codex round 8, or @file
if ROUND8 and ROUND8.startswith("@"): ROUND8 = open(ROUND8[1:], encoding="utf-8").read().strip()
V34 = "Version 3.4 is not a Codex round: it compares v3.3 with a working project's own pipeline, skills, hooks and guard tests; seven of the 17 agents carried one or two skills each and become skills (10 agents, 36 on the map), and six practices that project runs every day join the factory."
R9 = "<tr><td>v3.4: ten agents, the built practices</td><td>v3.3, compared with a working project's own pipeline, skills, hooks and guard tests</td><td><b>Not a Codex round.</b> Seven of the 17 agents carried one or two skills each; the same skills sat in two packs (dependency-check and secrets-scan, contract-first, go-no-go-brief and rollback-plan); the tools were described but not built; and six practices that project runs every day were missing: rules as tests from the start, a hunt with a refuter after the coder, the coder's report checked against the disk, test selection, guard hooks with their own tests, and a scout, a spec linter and resumable run state</td><td>v3.4: domain-checker and uat-assistant become the business-analyst's skills, test-case-writer the QA engineer's own skills, researcher a skill run in a session with no repository, scrum-master a scheduled CLI job with no model, release-assistant part of lead-assistant and vuln-triager part of security-reviewer (10 agents, 36 on the map); each skill sits in one pack; every rule a machine can check is a guard test from the design on; after the coder the critic hunts the task's real files and the pr-reviewer refutes each finding; the qa-verifier checks the coder's evidence report against the disk; test-select picks the affected tests and the whole suite runs once on the integration PR; the two guard hooks are ported from a tested project guard; a Sonnet scout precedes the spec, spec-check lints it, the launcher's state lines make a stopped session resumable, and the factory CLI tests its own scripts</td></tr>"
M = json.load(open(V + "/model.json", encoding="utf-8"))
if os.path.exists(P) and not os.path.exists(ROOT + "/codex/plan-v2.0-backup.html"):
    shutil.copy(P, ROOT + "/codex/plan-v2.0-backup.html")
t = open(BASE, encoding="utf-8").read()
old = t
E = lambda s: html.escape(str(s), quote=True)
KC = {"human": "#8FB3FF", "writer": "#4C86FF", "judge": "#B48CFF", "advisory": "#FFB020", "enforce": "#FF7A6B", "system": "#5FD3C6", "env": "#4CD08A"}
KN = {"human": "Human", "writer": "Writer", "judge": "Judge", "advisory": "Advisory", "enforce": "Enforcement", "system": "Azure DevOps", "env": "Environment"}
AUTH = M["AUTH"]
def pill(k):
    return f'<span class="pill k-{k}">{KN[k]}</span>' if k in ("human", "writer", "judge", "advisory", "enforce") else f'<span class="pill" style="color:{KC[k]}">{KN[k]}</span>'
def chips(a):
    return '<div class="skills">' + "".join(f"<code>{E(x)}</code>" for x in a) + "</div>" if a else '<span style="color:var(--muted)">none</span>'
def sec(a, b):
    i = t.find(a); j = t.find(b, i); assert i > 0 and j > i, (a, b); return i, j
def rep(a, b, n=1):
    global t
    assert t.count(a) == n, (a[:70], t.count(a)); t = t.replace(a, b)

# ---------- header + toc ----------
rep("<h1>Agentic Factory: how a 3–4 PC team works with AI agents</h1>", "<h1>Agentic Factory: how a 4–5 developer team works with AI agents, from the business request to production</h1>")
rep("<p>A project-neutral plan for role agents, skills, hooks, rules, plugins and the delivery pipeline. Each developer has their own PC with Claude Code and Codex.", "<p>A project-neutral plan for the whole delivery cycle: the business request, analysis, design, the team lead's split, the developers' PCs, the test environment, SIT and QA, UAT, pre-production, GRC, the change record and production, with the people, their skills, the agents that serve them, what each agent may do, the tools and the branches. Each developer has their own PC with Claude Code and Codex.")
rounds = "eight rounds of argument with Codex: the fifth a full review of the v2.0 set (25 findings), the sixth a full review of v3.0 against the owner's delivery cycle (20 new findings and 8 cycle gaps), the seventh a full review of v3.1 (18 new findings, 40 partly-fixed rows and 7 cycle gaps) and the eighth a full review of v3.2 (20 new findings, 14 High; 59 rows still partly fixed; 7 cycle gaps), applied in this version where two independent readers confirmed them against the sources: 85 of its 87 points, 2 rejected with their reasons in the record" + (". " + ROUND8 if ROUND8 else "")
rep("Version 1.2 · 2026-12-08 · Sources: four research tracks (Claude Code mechanics, role and debate patterns, Azure DevOps team flow, guardrails and cost) and two rounds of argument with Codex.", f"Version 3.4 · 2026-12-09 · Sources: four research tracks (Claude Code mechanics, role and debate patterns, Azure DevOps team flow, guardrails and cost) and {rounds}. {V34} The model behind sections 1, 2, 4, 5, 6 and 8 is the same file that drives the 3D offices map (<code>src/data.js</code>).")
rep('<li><a href="#live"><b>Live map (animated)</b></a></li>', '<li><a href="#live"><b>The cycle, step by step</b></a></li>')
rep('<li><a href="#roster">Agent roster</a></li>', '<li><a href="#roster">People and their skills</a></li>')
rep('<li><a href="#pipeline">The pipeline, idea → main</a></li>', '<li><a href="#pipeline">The agents and what each may do</a></li>')
rep('<li><a href="#team">Multi-PC team flow</a></li>', '<li><a href="#team">Branches, environments, team flow</a></li>')

ROOMS = M["ROOMS"]; PEOPLE = M["PEOPLE"]; AGENTS = M["AGENTS"]; INST = M["INST"]; HATS = M["HATS"]; STEPS = M["STEPS"]
RT = {r["id"]: r for r in ROOMS}
order = ["o-biz", "o-ba", "o-sa", "o-lead", "floor", "devops", "test", "qa", "uat", "pre", "grc", "prod"]

# ---------- section 1 ----------
def floorplan():
    X0, X1, Z0, Z1 = -44, 51, -31, 31; sc = 10; W = (X1 - X0) * sc; H = (Z1 - Z0) * sc
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="fpT fpD" style="width:100%;height:auto;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius)"><title id="fpT">The offices, top-down</title><desc id="fpD">Top row: Business, Analysis, Architecture, Team Lead, Scrum Master. Middle: the Azure DevOps row with Boards, the branch board and Pipelines. Bottom: the developer floor with five PCs. Right column: Test, SIT and QA, UAT, pre-production, GRC and production. The dashed arrow follows the cycle from the business request to production.</desc>']
    out.append('<defs><marker id="fpa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--accent)"/></marker></defs>')
    px = lambda x: (x - X0) * sc; pz = lambda z: (z - Z0) * sc
    for r in ROOMS:
        c = KC[r["k"]]; x = px(r["x"] - r["w"] / 2); y = pz(r["z"] - r["d"] / 2)
        out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{r["w"]*sc}" height="{r["d"]*sc}" rx="8" fill="{c}" fill-opacity=".10" stroke="{c}" stroke-width="2"/>')
        out.append(f'<text x="{x+8:.0f}" y="{y+18:.0f}" font-size="14" font-weight="700" fill="var(--text)">{E(r["t"])}</text><text x="{x+8:.0f}" y="{y+33:.0f}" font-size="11" fill="var(--muted)">{E(r["sub"])}</text>')
    for pid, p in PEOPLE.items():
        r = RT[p["room"]]; cx = px(r["x"] + p["pos"][0]); cy = pz(r["z"] + p["pos"][1]); ini = {"biz": "BO", "ba": "BA", "sa": "SA", "lead": "TL", "pm": "SM", "qae": "QA", "u1": "U", "u2": "U", "grco": "GRC"}.get(pid, pid.upper())
        out.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="11" fill="{KC["human"]}" stroke="var(--bg)" stroke-width="2"/><text x="{cx:.0f}" y="{cy+4:.0f}" font-size="9" font-weight="700" text-anchor="middle" fill="#101216">{ini}</text>')
    for iid, I in INST.items():
        r = RT[I["room"]]; k = AGENTS[I["a"]]["k"]; c = KC[k]
        if I["room"] == "floor":
            base = PEOPLE[I["owner"]]["pos"]; idx = ["code", "spec", "rev", "ver", "crit"].index(iid[2:]); cx = px(r["x"] + base[0] - 2.4 + idx * 1.2); cy = pz(r["z"] - 3.4)
        else:
            ids = [i for i in INST if INST[i]["room"] == I["room"]]; idx = ids.index(iid)
            if r.get("open") == "s": cx = px(r["x"] - 1.5 * (len(ids) - 1) / 2 + idx * 1.5); cy = pz(r["z"] - 3.0)
            else: cx = px(r["x"] - 3 + idx * 1.6); cy = pz(r["z"] - 2.6)
        out.append(f'<rect x="{cx-5:.0f}" y="{cy-5:.0f}" width="10" height="10" transform="rotate(45 {cx:.0f} {cy:.0f})" fill="{c}"><title>{E(I.get("t", I["a"]))}</title></rect>')
    pts = [(px(RT[rid]["x"]), pz(RT[rid]["z"])) for rid in order]
    d = "M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    out.append(f'<path d="{d}" fill="none" stroke="var(--accent)" stroke-width="2.5" stroke-dasharray="7 5" marker-end="url(#fpa)" opacity=".85"/>')
    out.append("</svg>"); return "".join(out)
hum = [("Business Owner", "the request, the answers, the priority and the non-goals, the UAT users, the business acceptance (there is no product owner)"), ("Business Analyst", "stories, acceptance, the glossary, the UAT scripts"), ("Solution Architect", "ADR, contracts, the consumer matrix, the workload and budget, the argue"), ("Team Lead", "triage, split, the sprint branch, the merge queue, the release cut, the production stage"), ("Scrum Master / PM", "digest, metrics, retro, the change authority"), ("Developers ×4–5", "one task each, one session, one branch, one PR; a deputy merger, a platform delegate"), ("QA Engineer", "SIT with engineering, the test plan, the clearance or the block"), ("UAT users", "the UAT scripts, each step recorded; the business owner signs on their evidence"), ("GRC officer", "scans, triage, the attestation per digest, the exception register")]
flow = ["1 Request", "2 Analysis", "3 Design + argue", "4 Baseline on main", "5 Split + plan", "6 Claim + build", "7 PR + review", "8 Merge → Test", "9 Proof on Test", "10 Sprint end → main", "11 Release branch + RC", "12 SIT + QA", "13 UAT", "14 Pre-prod", "15 GRC", "16 Change record", "17 Production", "18 Health window", "19 Hotfix path", "20 Retro"]
s1 = f'''<!-- 1 -->
<section id="picture">
  <h2>1 · The whole picture</h2>
  <p class="lede">One change travels through twenty phases, each with a human owner, a gate and the agents that serve that owner, worked in {len(ROOMS)} offices. Humans hold authority. Agents draft, write and judge; the <b>coder</b> is the one agent that writes source code, under the skill bundle the task needs. Every agent has an authority class: W writes code and tests, D writes drafts only, R judges and never edits or approves, T runs tests and writes only its scratch output. Enforcement lives in hooks, policies and the sandbox, not in prompts. Azure DevOps is the only shared control plane.</p>
  <div class="stack" role="list">
    <div class="layer" role="listitem"><div class="lab k-human">Humans: authority</div><div class="body">{"".join(f'<span class="chip"><b>{E(a)}</b>{E(b)}</span>' for a,b in hum)}</div></div>
    <div class="layer" role="listitem"><div class="lab" style="background:var(--surface2)">The cycle</div><div class="body flow" aria-label="The cycle">{'<span class="ar">→</span>'.join(f'<span class="st">{E(x)}</span>' for x in flow)}</div></div>
    <div class="layer" role="listitem"><div class="lab k-advisory">Advisory agents: draft only (D)</div><div class="body">{"".join(f'<span class="chip">{E(a)}</span>' for a,v in AGENTS.items() if v["k"]=="advisory")}</div></div>
    <div class="layer" role="listitem"><div class="lab k-writer">Writer agent: one session writes (W)</div><div class="body"><span class="chip">coder — bundles: {E(", ".join(HATS))}</span><span style="color:var(--muted);font-size:13px">The coder runs inside the developer's one Claude Code session on the claimed branch and is the only agent that edits source; the spec-writer beside it writes documents only (D).</span></div></div>
    <div class="layer" role="listitem"><div class="lab k-judge">Judge agents: clean context, read-only (R), the test runner (T)</div><div class="body">{"".join(f'<span class="chip">{E(a)} · {E(v["auth"])}</span>' for a,v in AGENTS.items() if v["k"]=="judge")}</div></div>
    <div class="layer" role="listitem"><div class="lab k-enforce">Enforcement: holds even if a model ignores its prompt</div><div class="body"><span class="chip">Permission profiles (deny › ask › allow)</span><span class="chip">Hooks: {E(" · ".join(h[0] for h in M["HOOKS"]))}</span><span class="chip">Managed settings on each PC</span><span class="chip">Branch policies on main, sprint/NN and release/X.Y</span><span class="chip">PR validation, one artifact per rc tag, an approval per stage</span><span class="chip">Credential separation</span></div></div>
    <div class="layer" role="listitem"><div class="lab" style="background:var(--main);color:#fff">Control plane and tools</div><div class="body">{"".join(f'<span class="chip"><b>{E(a)}</b>{E(b)}</span>' for a,b in M["TOOLS"])}</div></div>
  </div>
  <h3 style="margin-top:18px">The offices, top-down</h3>
  <p>The same map the 3D page draws: one office per owner (the developers share one floor) with its walls, the people at their desks (circles), their agents on a shelf (diamonds), and the cycle as the dashed arrow. Open <a href="Agentic-Factory-Live-3D.html">Agentic-Factory-Live-3D.html</a> to walk it: every office opens, every person and agent explains itself, and the branch board replays every branch, PR, merge and tag.</p>
  <div class="svgwrap">{floorplan()}</div>
</section>

'''
i, j = sec("<!-- 1 -->", "<!-- 2 live map -->"); t = t[:i] + s1 + t[j:]

# ---------- section 2: the cycle ----------
def git_line(k):
    s = STEPS[k]
    if not s.get("git"): return ""
    def name(id_):
        for i in range(k, -1, -1):
            for g in STEPS[i].get("git", []):
                if g["op"] == "branch" and g["id"] == id_: return g["name"]
        return "main" if id_ == "main" else id_
    out = []
    for g in s["git"]:
        if g["op"] == "branch": out.append(f'branch {g["name"]} from {name(g["from"])}' + (f' at {g["tag"]}' if g.get("tag") else ""))
        elif g["op"] == "pr": out.append(f'PR {g["pr"]} from {name(g["id"])}')
        elif g["op"] == "merge": out.append(f'PR {g["pr"]} merged into {name(g["into"])} @ {g["sha"]}' + (" · branch deleted" if re.match(r"^(f|doc|fp|hot)", g["id"]) else ""))
        elif g["op"] == "tag": out.append(f'tag {g["name"]} on {g["sha"]}')
        elif g["op"] == "carry": out.append(f'{name(g["id"])} carried to the next sprint')
        elif g["op"] == "rebase": out.append(f'{name(g["id"])} rebased onto {name(g["from"])}')
        elif g["op"] == "sync": out.append(f'fix-only PR {g["pr"]}: PR {g.get("fp", "?")} ({name(g["from"])} @ {g["sha"]}) cherry-picked onto {name(g["id"])} @ {g.get("base", "?")} → {g["into"]}')
    return " · ".join(out)
rows = "".join(f'<tr><td>{k+1}</td><td><b>{E(s["t"])}</b>{(' <span style="font-size:11px;color:var(--enforce)">the incident branch: a later production incident after the release was kept</span>') if s.get("alt") else ""}<br><span style="color:var(--muted);font-size:13px">{E(s["what"])}</span>{("<br><span style=\"font-size:12px\"><b>Without the incident:</b> "+E(s["noinc"]["what"])+"</span>") if s.get("noinc") else ""}{("<br><span style=\"font-size:12px\"><b>Repos:</b> "+E(git_line(k))+"</span>") if git_line(k) else ""}{("<br><span style=\"font-size:12px\"><b>Candidate:</b> "+E(s["rc"]["ver"])+(" · "+E(s["rc"]["digest"]) if s["rc"].get("digest") else "")+"</span>") if s.get("rc",{}).get("ver") else ""}</td><td>{E(s["who"])}</td><td class="gate">{E(s["gate"])}</td><td>{E(s["out"])}</td></tr>' for k, s in enumerate(STEPS))
s2 = f'''<!-- 2 -->
<section id="live">
  <h2>2 · The cycle, step by step</h2>
  <p class="lede">One change, <i>"customers can cancel an order before it ships"</i>, from the business request to production in {len(STEPS)} steps, with a prerelease fix, a GRC finding and a hotfix on the way. Each step names who acts, the gate it must pass, what it leaves behind and what happens in Repos. The animated version is the 3D offices page, <a href="Agentic-Factory-Live-3D.html">Agentic-Factory-Live-3D.html</a>: press Play there and the request, the design, the tasks, the build, the candidate and the Bugs move through the offices while the Boards pane, the release train and the branch board follow. The ids, SHAs and digests are samples.</p>
  <div class="tablewrap"><table><thead><tr><th>#</th><th>Step</th><th>Who</th><th>Gate</th><th>Leaves</th></tr></thead><tbody>{rows}</tbody></table></div>
  <div class="note"><b>Where humans must approve:</b> the outcome, priority and non-goals (step 2); every clarification (4); the design's argue rulings (6) and its baseline PR (7); the split and the sprint plan (8–9); each claim (10, 18, 20, 26, 29, 33); every PR review and merge (15–16, 19, 21, 26, 29, 33); the integration PR into main (22); the release cut (23); the SIT record (24); the QA block or clearance (25, 27); the UAT sign-off by the business owner on the users' evidence (27); the go/no-go (28); the GRC attestation per digest (29); the change record (30); the production stage (31); the keep-or-rollback decision (32); the hotfix's own change record (33); the fix-only PRs onto the open sprint's tip (26, 29, 33), each completed by a non-author. A merge is never a release; an approval is for a digest, and a new digest needs it again.</div>
  <h3>What if</h3>
  <div class="grid g3">{"".join(f'<div class="card"><h4 style="margin:0 0 4px">{E(w["t"])}</h4><p class="what" style="color:var(--muted);font-size:13px">{E(w["s"])} · step {w["step"]}</p><ul class="tight">{"".join(f"<li>{E(h)}</li>" for h in w["how"])}</ul></div>' for w in M["WHATIF"])}</div>
</section>

'''
i, j = sec("<!-- 2 live map -->", "<!-- 3"); t = t[:i] + s2 + t[j:]

# ---------- section 4: people ----------
def person_card(ids, title):
    p = PEOPLE[ids[0]]; ag = []
    for i in ids:
        for a in PEOPLE[i]["agents"]:
            n = INST[a]["a"] + (" (" + INST[a]["hat"] + ")" if INST[a].get("hat") else "") + " · " + AGENTS[INST[a]["a"]]["auth"]
            if n not in ag: ag.append(n)
    sk = []; [sk.append(s) for i in ids for s in PEOPLE[i]["skills"] if s not in sk]
    hats = sorted({PEOPLE[i]["hat"] for i in ids if PEOPLE[i].get("hat")})
    subs = "; ".join(f'{PEOPLE[i]["t"]}: {PEOPLE[i]["sub"]}' for i in ids if PEOPLE[i].get("sub")) if len(ids) > 1 else ""
    return f'''<div class="card"><h3 style="margin:0 0 6px">{E(title)} {pill("human")}</h3><p class="what">{E(p["role"])}</p>{("<p style=\"font-size:13px;color:var(--muted)\">"+E(subs)+"</p>") if subs else ""}
  {("<b>What they do</b><ol class=\"tight\">"+"".join(f"<li>{E(h)}</li>" for h in p["does"])+"</ol>") if p["does"] else ""}
  <b>Skills they run</b>{chips(sk)}
  <b style="display:block;margin-top:6px">Their agents, and what each may do</b>{chips(ag) if ag else '<span style="color:var(--muted)">none</span>'}
  {("<b style=\"display:block;margin-top:6px\">The coder's bundles on this floor (chosen per task, never fixed to a seat)</b>"+chips(hats)) if hats else ""}
  <dl style="margin:8px 0 0"><dt><b>Tools</b></dt><dd>{E(p.get("tools") or "-")}</dd>{("<dt><b>Hooks</b></dt><dd>"+E("; ".join(p["hooks"]))+"</dd>") if p.get("hooks") else ""}<dt><b>Never</b></dt><dd>{E(p.get("never") or "-")}</dd></dl></div>'''
groups = [(["biz"], "Business Owner"), (["ba"], "Business Analyst"), (["sa"], "Solution Architect"), (["lead"], "Team Lead"), (["pm"], "Scrum Master / PM · the change authority"), (["d1", "d2", "d3", "d4", "d5"], "Developers ×4–5"), (["qae"], "QA Engineer (SIT + QA)"), (["u1", "u2"], "UAT business users"), (["grco"], "GRC officer")]
s4 = f'''<!-- 4 -->
<section id="roster">
  <h2>4 · People and their skills</h2>
  <p class="lede">Everyone on the delivery side works with Claude Code daily, so every such role has its own skills (one <code>SKILL.md</code> each, in the factory packs of section 8) and its own agents; the Business Owner and the UAT users work in Boards, email and the UAT environment and run no Claude Code. There is no product owner on this team: the BA owns the backlog and proposes, the business owner decides the priority and the non-goals and signs the business acceptance. The sample has {len(PEOPLE)} people: the Business Owner, the Business Analyst, the Solution Architect, the Team Lead, the Scrum Master, Developers 1 to 5, the QA engineer, two UAT business users and the GRC officer. A human decides, checks and signs; an agent drafts, writes in its sandbox, judges or runs tests, and its authority class says which. The kind of each agent sets its permission profile (section 5); calling an agent never widens a session's permissions. Approvals are recorded by the person whose authority it is: the users record UAT, the business owner signs the business acceptance, QA and GRC attest, the change authority authorizes, the lead executes.</p>
  <div class="grid g3">{"".join(person_card(ids, tt) for ids, tt in groups)}</div>
  <div class="note"><b>Four or five developers:</b> the sample shows five PCs. With four, one lane is fewer and the Returns work moves out by a sprint; Developer 1 stays the deputy merger and Developer 4 becomes the platform delegate and runs the Returns lane alone; nothing else in the cycle changes.</div>
</section>

'''
i, j = sec("<!-- 4 -->", "<!-- 5 -->"); t = t[:i] + s4 + t[j:]

# ---------- section 5: the agents ----------
a = old.find('<div class="tablewrap" style="margin-bottom:12px">', old.find("<!-- 4 -->")); b = old.find('<div class="filters"', a)
kinds = old[a:b]
_k1 = "plus approved checks in disposable scratch pinned to the reviewed revision. No Edit/Write, no vote, no MCP, web or shell egress."
_k2 = "<b>Draft</b>: returns text only. The writer session or a human applies it. No source or Azure writes, posts or state changes."
assert kinds.count(_k1) == 1 and kinds.count(_k2) == 1, "kinds table changed"
kinds = kinds.replace(_k1, "plus, for pr-reviewer only, the repository's lint and test-listing commands in a disposable scratch copy pinned to the reviewed revision. No Edit/Write, no vote, no MCP, web or shell egress.")
kinds = kinds.replace(_k2, "<b>Draft</b>: writes only under its named docs folder (the spec, the ADR, the brief; for the solution-architect also <code>contracts/</code>, only on the design-baseline docs PR); the writer session or a human applies anything else. No source or Azure writes, posts or state changes.")
def where(a):
    rs = []; [rs.append(RT[INST[i]["room"]]["t"]) for i in INST if INST[i]["a"] == a and RT[INST[i]["room"]]["t"] not in rs]; return ", ".join(rs)
def agent_card(n, v):
    sk = v["skills"] if n != "coder" else [f"{h}: {', '.join(HATS[h])}" for h in HATS]
    return f'''<div class="card"><h3 style="margin:0 0 6px"><code>{E(n)}</code> {pill(v["k"])} <span class="pill" style="color:var(--muted)">{E(v["auth"])}</span></h3><p class="what">{E(v["does"])}</p>
  <dl style="margin:0"><dt><b>May</b></dt><dd>{E(AUTH[v["auth"]])}</dd><dt><b>Model</b></dt><dd>{E(v["model"])}</dd><dt><b>Inputs</b></dt><dd>{E(v["in"])}</dd><dt><b>Outputs</b></dt><dd>{E(v["out"])}</dd><dt><b>Tools</b></dt><dd>{E(v["tools"])}</dd><dt><b>Never</b></dt><dd>{E(v["never"])}</dd><dt><b>Sits in</b></dt><dd>{E(where(n))}</dd></dl>
  <b>Skills</b>{chips(sk)}</div>'''
auth_rows = "".join(f'<tr><td><b>{E(k)}</b></td><td>{E(v)}</td><td>{E(", ".join(n for n, a in AGENTS.items() if a["auth"] == k))}</td></tr>' for k, v in AUTH.items())
n_floor = sum(1 for v in INST.values() if v.get("room") == "floor")
s5 = f'''<!-- 5 -->
<section id="pipeline">
  <h2>5 · The agents: the catalogue, and what each may do</h2>
  <p class="lede">{len(AGENTS)} agent definitions ({len(INST)} instances on the offices map: {n_floor} on the developer floor, {n_floor // 5} per PC, and {len(INST) - n_floor} in the other rooms, the Test room's qa-verifier of whichever developer proves among them), each a Claude Code subagent (<code>.claude/agents/*.md</code>) or a Codex run, each of one of four kinds (what it is) and one of four authority classes (what it may do). The kind sets its permission profile; the authority class is enforced by the hooks and the sandbox, never by the prompt. The <b>coder</b> is the only writer of source code; it works in one session on the claimed branch and wears the skill bundle the task needs (dotnet, react, data, integration). The <b>critic</b> is always the other model family: Codex when Claude wrote the work, one pinned model, with a per-item cap. The <b>qa-verifier</b> is the one test runner (T): the checkout read-only, writable only in its own <code>.verify/&lt;run-id&gt;/</code>, its services disposable, so a test can never become an edit. The humans publish, vote and approve; no agent does.</p>
  <div class="tablewrap" style="margin-bottom:12px"><table><thead><tr><th>Class</th><th>May</th><th>Agents</th></tr></thead><tbody>{auth_rows}</tbody></table></div>
  {kinds}
  <div class="grid g3">{"".join(agent_card(n, v) for n, v in AGENTS.items())}</div>
</section>

'''
i, j = sec("<!-- 5 -->", "<!-- 6 -->"); t = t[:i] + s5 + t[j:]

# ---------- section 6: branches, environments, the team flow (the legacy four-PC drawing is gone) ----------
def branch_svg():
    W, H = 1100, 440
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-labelledby="brT brD" style="width:100%;height:auto;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius)"><title id="brT">The branch strategy</title><desc id="brD">main at the top, protected. sprint/07 branches from main on the sprint\'s first day; one feature or bugfix branch per work item branches from sprint/07 and merges back by pull request; at the sprint\'s end one integration pull request, PR 52, carries sprint/07 into main, and sprint/08 starts from main. release/1.8 is cut from a vetted SHA of main and tagged v1.8-rc.1; bugfix/1230 on release/1.8 makes rc.2 and bugfix/1255 makes rc.3; the final tag v1.8.0 is an alias on rc.3\'s SHA; each fix is forward-ported to main by its own pull request (56, 59) and reaches sprint/08 by a sync pull request from main (57, 60); hotfix/1260 branches from the tag v1.8.0, makes v1.8.1-rc.1 then v1.8.1, and is forward-ported the same way (62, 63). No environment branches.</desc>']
    def line(x1, y1, x2, y2, c, w=4, dash=""): o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"{(" stroke-dasharray="+chr(34)+dash+chr(34)) if dash else ""}/>')
    def txt(x, y, s, c="var(--text)", sz=13, w=600, anc="start"): o.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{w}" fill="{c}" text-anchor="{anc}">{E(s)}</text>')
    def dot(x, y, c): o.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{c}" stroke="var(--bg)" stroke-width="2"/>')
    def flag(x, y, s, c, dy=0): o.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y-26}" stroke="#F2F4F8" stroke-width="2"/><polygon points="{x},{y-26} {x},{y-12} {x+16},{y-19}" fill="{c}"/>'); txt(x + 20, y - 15 + dy, s, sz=11, w=600)
    line(40, 70, 1060, 70, "#2F6BFF"); txt(44, 56, "main (protected · the one trunk · pull requests only · a validation build, never the release artifact)")
    line(130, 70, 160, 130, "#5FD3C6"); line(160, 130, 560, 130, "#5FD3C6"); line(560, 130, 600, 70, "#5FD3C6"); txt(164, 118, "sprint/07 · from origin/main on day 1 · every task PR targets it · the lead squash-merges · each merge deploys the sprint build to Test, held until the owner proves it", sz=11)
    dot(600, 70, "#FFB020"); txt(520, 56, "PR 52: one integration PR at the sprint's end", sz=11, c="var(--muted)")
    line(630, 70, 660, 130, "#5FD3C6"); line(660, 130, 1060, 130, "#5FD3C6", 4, "10 6"); txt(664, 118, "sprint/08 · from origin/main after PR 52 · the carried Returns branches rebased onto it · fix-only PRs onto its tip", sz=11)
    names = ["feature/1212-db-expand", "feature/1211-cancel-ui", "feature/1210-cancel-api", "bugfix/1220-cancel-reason", "feature/1240-returns-api (carried → sprint/08)", "feature/1241-returns-job (carried → sprint/08)"]
    cols = ["#FFB020", "#5FD3C6", "#4C86FF", "#FF7A6B", "#B48CFF", "#8FB3FF"]
    for i, nm in enumerate(names):
        y = 165 + i * 24; x0 = 185 + i * 22; x1 = 350 + i * 28; c = cols[i]
        line(x0 - 22, 130, x0, y, c, 3); line(x0, y, x1, y, c, 3)
        if i < 4: line(x1, y, x1 + 22, 130, c, 3); dot(x1 + 22, 130, "#FFB020")
        else: line(x1, y, 640, y, c, 3, "6 5"); line(640, y, 660, 130, c, 2, "3 4")
        txt(x0 + 6, y - 6, nm + ("" if i >= 4 else "  → PR into sprint/07"), sz=11, w=500)
    txt(40, 330, "one branch per work item, from origin/sprint/NN, by the developer it is assigned to; squash-merged by the lead (the deputy for the lead's own) and deleted; the review approves the exact source and target SHAs", c="var(--muted)", sz=12, w=400)
    line(700, 70, 730, 250, "#B48CFF"); line(730, 250, 1060, 250, "#B48CFF"); txt(734, 238, "release/1.8 · cut from a vetted SHA of main · fixes by PR only · one artifact per rc tag", sz=12)
    flag(740, 250, "v1.8-rc.1", "#FFB020"); flag(840, 250, "v1.8-rc.2", "#FFB020"); flag(940, 250, "v1.8-rc.3 = v1.8.0", "#4CD08A"); flag(1040, 250, "v1.8.1", "#4CD08A", -14)
    line(755, 250, 770, 290, "#FF7A6B", 3); line(770, 290, 820, 290, "#FF7A6B", 3); line(820, 290, 835, 250, "#FF7A6B", 3); txt(752, 306, "bugfix/1230 → rc.2 (PR 55)", sz=11, c="#FF7A6B")
    line(855, 250, 870, 290, "#FF7A6B", 3); line(870, 290, 920, 290, "#FF7A6B", 3); line(920, 290, 935, 250, "#FF7A6B", 3); txt(852, 306, "bugfix/1255 → rc.3 (PR 58)", sz=11, c="#FF7A6B")
    line(950, 250, 965, 335, "#FF7A6B", 3); line(965, 335, 1015, 335, "#FF7A6B", 3); line(1015, 335, 1035, 250, "#FF7A6B", 3); txt(905, 352, "hotfix/1260 from the tag v1.8.0 → v1.8.1-rc.1 → v1.8.1 (PR 61)", sz=11, c="#FF7A6B")
    for xf, xm, pr in ((835, 862, 56), (935, 955, 59), (1035, 1048, 62)): line(xf, 250, xm, 70, "#8FB3FF", 2, "5 4"); txt(xm + 3, 100, f"PR {pr}", sz=10, c="#8FB3FF")
    for xs, pr in ((874, 57), (967, 60), (1056, 63)): line(xs, 72, xs, 128, "#2F6BFF", 2, "4 4"); txt(xs - 3, 150, f"fix {pr}", sz=10, c="#2F6BFF", anc="end")
    txt(40, 385, "dashed up: a forward-port PR (56, 59, 62) carries each release fix into main · dashed down: a fix-only PR (57, 60, 63), the forward-port cherry-picked onto the open sprint's tip, completed by a non-author · the final tag is an alias on the shipped SHA and never builds", c="var(--muted)", sz=12, w=400)
    txt(40, 410, "the sprint build deploys to Test on every merge; one artifact per rc tag, identified by its digest, promoted SIT/QA → UAT → pre-production → GRC → production; an approval is for a digest, and a new digest needs every approval again", c="var(--muted)", sz=12, w=400)
    o.append("</svg>"); return "".join(o)
br = M["BRANCHES"]; envs = M["ENVS"]
legacy_a = old.find('<div class="grid g2" style="margin-top:12px">', old.find("<!-- 6 -->")); legacy_b = old.find("</section>", legacy_a)
legacy = old[legacy_a:legacy_b]
L = [("work/AB-1234-short-slug", "feature/&lt;id&gt;-&lt;slug&gt;"),
     ("<h3 style=\"margin-top:0\">Branch policies on <code>main</code></h3>", "<h3 style=\"margin-top:0\">Branch policies on <code>main</code>, <code>sprint/NN</code> and <code>release/X.Y</code></h3>"),
     ("after main CI and dev verification.", "after the proof on Test."),
     ("<b>Backup merger:</b> named and tested before kickoff. The backup uses their own identity when the lead is absent or wrote the PR, and rechecks every gate.", "<b>Deputy merger:</b> Developer 1, named and tested before kickoff. The deputy completes, under their own identity, every PR the lead authored and any PR while the lead is absent, and rechecks every gate; the owners of protected paths are required reviewers on their paths."),
     ("the lead or the backup contacts the owner", "the lead or the deputy contacts the owner"),
     ("expiration set to <b>Immediately</b> when <code>main</code> updates.", "expiration set to <b>Immediately</b> when the target branch updates."),
     ("The merger waits for main CI, then revalidates the next candidate.", "The merger waits for the sprint build and its Test deployment, then revalidates the next candidate."),
     ("If main turns red, merging pauses until main is restored.", "If the sprint build turns red, merging pauses until it is restored; main moves only by the integration PR and the forward-ports."),
     ("<h3 style=\"margin-top:0\">Merging: the lead is the merge queue</h3>", "<h3 style=\"margin-top:0\">Merging: the lead is the merge queue (the deputy for the lead's own PRs)</h3>"),
     ("The designated lead, or the acting backup, must approve as a non-author.", "The designated lead, or the acting deputy, must approve as a non-author."),
     ("<code>main</code> permissions let ordinary contributors push work branches and open PRs, but not complete a green PR into <code>main</code>. This is <code>UNVERIFIED</code> until it is tested as a developer, a reviewer, the merger and the agent identity.", "Permissions on <code>main</code>, <code>sprint/NN</code> and <code>release/X.Y</code> let ordinary contributors push work branches and open PRs; only the lead and the deputy may complete a green PR into any of the three, and the completion is checked against the target SHA the review saw. This is <code>UNVERIFIED</code> until it is tested as a developer, a reviewer, the merger and the agent identity."),
     ("Otherwise the build runs again against the current main.", "Otherwise the build runs again against the current tip of the PR's target branch, and a changed squash diff re-opens the review slot."),
     ("The merger waits for the sprint build and its Test deployment, then revalidates the next candidate.", "The merger waits for the sprint build, its Test deployment and the owner's proof on that deployment, then revalidates the next candidate."),
     ("If the sprint build turns red, merging pauses until it is restored; main moves only by the integration PR and the forward-ports.", "If the sprint build turns red, merging pauses until a repair turn, recorded like a merge turn, restores it; main moves only by the integration PR and the forward-ports."),
     # round 7 (2026-12-09): the hold's repair route, the completer, the protected folders, the protected check, the lease generation, the contract seam
     ("If the sprint build turns red, merging pauses until a repair turn, recorded like a merge turn, restores it; main moves only by the integration PR and the forward-ports.", "If the sprint build turns red or a held proof or walkthrough fails on Test, merging pauses; only a repair turn (a reviewed bugfix PR) or a reviewed revert of the failing merge's application code, each recorded like a merge turn with its SHA pair, may land and redeploy; an applied migration is never reverted (the expansion stays; undoing it is a later contract task); the hold stays until the re-proof passes; main moves only by the integration PR and the forward-ports."),
     ("rechecks every gate; the owners of protected paths are required reviewers on their paths.", "rechecks every gate; the owners of protected paths are required reviewers on their paths. The completer never wrote any part of the PR that was not already reviewed at a recorded merge turn."),
     ("<h3 style=\"margin-top:0\">Branch policies on <code>main</code>, <code>sprint/NN</code> and <code>release/X.Y</code></h3>", "<h3 style=\"margin-top:0\">Branch policies on <code>main</code>, <code>sprint/NN</code>, <code>release/X.Y</code> and <code>patch/X.Y.Z</code></h3>"),
     ("and the completion is checked against the target SHA the review saw.", "and the completion is checked against the target SHA the review saw. The policies and permissions are set on the <code>sprint/</code>, <code>release/</code> and <code>patch/</code> folders before kickoff, so every new ref is protected when it is cut."),
     ("A PR that changes its own <code>verify.ps1</code> cannot skip the protected checks.", "A PR that changes its own <code>verify.ps1</code> cannot skip the protected checks. For a <code>feature/*</code> or <code>bugfix/*</code> source, that check fails the validation when the evidence report's tree hash differs from the tree of the PR's source commit, or when the PR author or the latest pusher is not the item's current Assigned To."),
     ("One JSON Patch sends <code>test /rev</code> first, then sets Assigned To and the in-progress state.", "One JSON Patch sends <code>test /rev</code> first, then sets Assigned To, the in-progress state and the next Claim generation, which the launcher binds the session to and rechecks before every allowed write and the push."),
     ("The old owner's tooling stops when the claim no longer matches. No PC steals an item automatically.", "The lead's <code>factory reassign</code> revokes the old lease before the reassignment PATCH and increments the Claim generation; the old session's launcher stops its process tree when its generation no longer matches, the successor starts from the last pushed SHA or <code>origin/sprint/NN</code>, and salvaged local work lands as its own reviewed commit. No PC steals an item automatically."),
     ("Before merge, the changed seam is tested against the supported consumer contract", "Before the implementing PR merges, the changed seam is tested against the supported consumer contract")]
for a_, b_ in L:
    assert legacy.count(a_) == 1, ("legacy patch", a_[:60], legacy.count(a_))
    legacy = legacy.replace(a_, b_)
s6 = f'''<!-- 6 -->
<section id="team">
  <h2>6 · Branches, environments and the team flow through Azure DevOps</h2>
  <p class="lede">The PCs never talk to each other. They read and write the same Boards and Repos, and every PC runs the same pinned factory release. The branch strategy is one trunk, one integration branch per sprint, one short branch per work item, a release branch cut from a vetted SHA, and one artifact per rc tag promoted through the environments by its digest; a final tag is an alias on the shipped SHA and never builds. There are no environment branches.</p>
  <div class="svgwrap">{branch_svg()}</div>
  <div class="tablewrap" style="margin:12px 0"><table><thead><tr><th>Branch</th><th>Who</th><th>Rule</th><th>From</th><th>Into</th></tr></thead><tbody>{"".join(f'<tr><td><code>{E(b["t"])}</code></td><td>{E(b["who"])}</td><td>{E(b["rule"])}</td><td>{E(b["from"])}</td><td>{E(b["into"])}</td></tr>' for b in br)}</tbody></table></div>
  <div class="note"><b>Not a branch:</b> {E(M["BRANCHES_REMOVED"])}</div>
  <div class="note" style="border-left-color:var(--accent)"><b>A decision for a project that runs environment branches today.</b> A project whose rules name four long-lived branches (main, development, testing and qa, each a pull-request target at the sprint's end) does not run this strategy yet. Adopting it means: the three environment branches development, testing and qa are retired and main stays the one trunk; Test is deployed from the sprint build on every merge; SIT, QA, UAT, pre-production and production are deployed from one release candidate's artifact by its digest; prerelease fixes land on release/X.Y and are forward-ported; the rule files, the delivery skill and the pipeline definitions change accordingly. Until the project's owner decides, the project keeps its own rules and this plan describes the target.</div>
  <h3>The environments</h3>
  <div class="tablewrap" style="margin:12px 0"><table><thead><tr><th>Environment</th><th>Deployed from</th><th>Who tests</th><th>What runs</th><th>Leaves as</th></tr></thead><tbody>{"".join(f'<tr><td><b>{E(e["t"])}</b></td><td>{E(e["src"])}</td><td>{E(e["who"])}</td><td>{E(e["test"])}</td><td>{E(e["out"])}</td></tr>' for e in envs)}</tbody></table></div>
  <div class="note"><b>How the work flows from the lead to the developers and back:</b> the lead publishes the tasks and assigns them by name in sprint planning; each developer opens their saved query and claims one task (Boards is the lock; the launcher holds the lease and rechecks it before every write and before the push); the launcher makes <code>feature/&lt;id&gt;-&lt;slug&gt;</code> from <code>origin/sprint/NN</code>; the developer's one session builds it with the coder, the spec-writer, the reviewers, the verifier and the Codex critic; the PR goes into <code>sprint/NN</code> with its evidence, reviewed by the lead (the deputy for the lead's own) and, on a risk-tagged diff, by the critic in the one review slot; the lead squash-merges in the recorded order and the pipeline deploys the sprint build to Test, one deployment at a time, each slice's deployment held until its owner's proof passes (a story's last slice until its walkthrough passes), a failed proof keeping the hold for the one repair turn, and the next merge waits for that proof; at the sprint's end one integration PR carries <code>sprint/NN</code> into <code>main</code>; the lead cuts <code>release/X.Y</code> from a vetted SHA and tags the first candidate; SIT, QA, UAT, pre-production and GRC test that one artifact; the change authority authorizes; the lead executes the production stage; a health window decides keep or rollback; a hotfix comes from the production tag, goes back to main by its own PR and into the open sprint by a fix-only PR onto its tip.</div>
  {legacy}
</section>

'''
i, j = sec("<!-- 6 -->", "<!-- 7 -->"); t = t[:i] + s6 + t[j:]

# ---------- section 7: the review policy ----------
rep('<li><b>Always</b> on the Feature baseline (spec, plan and tasks) before the lead approves that exact revision.</li>', '<li><b>Always</b> on the Feature baseline (the design PR: ADR, contract, consumer matrix, workload and budget, and the plan; the tasks are sliced from the merged baseline at step 8 and carry its SHA) before the lead approves that exact revision: a cross-family critic, blind, at most two rounds.</li>')
rep('<li><b>On the exact revision of a PR</b> tagged <code>contract</code>, <code>auth</code>, <code>migration</code>, <code>concurrency</code> or <code>data-loss</code>. This <b>is</b> the item\'s one independent review slot, not an extra one. The author proposes the tags, and the human reviewer confirms or corrects them before the slot runs.</li>', '<li><b>On a lane spec</b> when the task is risk-tagged (<code>contract</code>, <code>auth</code>, <code>migration</code>, <code>concurrency</code>, <code>data-loss</code>) or the spec changed materially since the baseline; otherwise the developer rules on the spec alone.</li>\n        <li><b>On the exact revision of a PR</b> with those tags: the Codex critic replaces the standard pr-reviewer pass as the item\'s one independent review slot, bound to that revision; a push after it invalidates it. The author proposes the tags, and the human reviewer confirms or corrects them before the slot runs.</li>')
rep('<li>Never on routine low-risk edits. The human PR vote still applies there. Before a PR, the writer only self-checks in its own session.</li>', '<li>Never on routine low-risk edits. The human PR vote still applies there. Before a PR, the developer\'s own session self-reviews (pr-reviewer, qa-verifier); that pass is same-family and never fills the independent slot. A same-family fallback (a Claude critic on Claude\'s work, when Codex is unavailable) is recorded as such and never counts as the cross-family pass.</li>')

# ---------- section 9: the hooks ----------
rep('The <b>Pilot</b> column shows what ships in Phase 0. The rest waits for a measured need.</p>', 'The launcher binds the session to its claim (the item id, its paths, its branch, the calling agent\'s class: W the item\'s paths, D its docs folder, R nothing, T only <code>.verify/&lt;run-id&gt;/</code>), and every PreToolUse guard reads that binding: a write outside the actor\'s paths is denied whichever tool carries it (Edit, a shell command or an MCP file tool); an unknown agent, tool or matcher is denied; a guard that cannot read the binding denies; a skill ships no injected shell command, so no skill widens what the guard allows. The <b>Pilot</b> column shows what ships in Phase 0. The rest waits for a measured need.</p>')
rep('<td>Denies writes outside the claimed checkout. It also denies writes to protected surfaces:', '<td>Denies writes outside the claimed item\'s paths, whether through Edit, Write, a shell redirection or an MCP file tool, fail closed across all three. It also denies writes to protected surfaces:')
rep('<td>Formats the changed file and marks earlier test evidence stale. In the pilot, formatting runs inside the verify command instead.</td>', '<td>Phase 2: formats the changed file. The evidence is bound another way: verify records the worktree\'s tree hash and the Stop check refuses evidence whose hash differs from the current tree, whichever tool made the change; in the pilot, formatting runs inside the verify command.</td>')

# ---------- section 10: Done ----------
rep("Done:</b> merged, CI green on main, acceptance mapped to executed checks, docs and contracts updated, verified on the dev environment, then closed by the item's owner (never by PR completion).", "Done:</b> merged into sprint/NN with its PR validation green, acceptance mapped to executed checks, docs and contracts updated, proved on Test by the owner, then closed by the owner (never by PR completion). The release has its own Done: the change record closed after the health window.")

# ---------- section 13: Codex ----------
rep("Independent critic and second reviewer when Claude wrote the work. Write-capable only if a developer chooses it as their writer.", "Independent critic and second reviewer when Claude wrote the work: a read-only judge on a bounded packet, one pinned model, a per-item cap. Never a writer in the factory.")

# ---------- section 16: the argue record ----------
rep("In round 3, Codex reviewed the finished plan and returned 25 findings (11 High). Claude accepted all 25, with three amended, and this version carries the fixes.</p>", "In round 3, Codex reviewed the finished plan and returned 25 findings (11 High); Claude accepted all 25, with three amended. Round 4 reviewed the first live map. Round 5 reviewed the whole v2.0 set (the plan, the 3D offices and their data) and returned 25 findings again, 11 of them on the delivery cycle itself; v3.1 applied every one, and the table's last rows record them." + (" " + ROUND8 + "." if ROUND8 else "") + " " + V34 + "</p>")
r5 = '''<tr><td>Round 5: the cycle</td><td>v2.0: the whole set</td><td><b>Not ready:</b> the design merged into a sprint branch that did not exist yet; the BA found an end-to-end bug before the API and UI existed; four sprint-end PRs into environment branches; a QA bug fixed on the next sprint while UAT tested a tag; a GRC fix changed a signed artifact without a new digest; approvals muddled (the PO "approving" UAT, the lead approving pre-production); a performance budget with no workload; migrations gated only at Test; the hotfix cut from a branch, not the production tag; the lead the only merger with no deputy for the lead's own PRs</td><td>A docs-only baseline PR to main (step 7); the DB slice proved at step 17 and the walkthrough after the API and UI merge (step 20); one integration PR into main, a release branch cut from a vetted SHA, one artifact per tag by digest, SIT before QA; prerelease fixes on release/X.Y as a new RC, forward-ported by PR; a new digest re-scanned and re-attested; the users record, the PO signs the business acceptance, QA and GRC attest, the named change authority authorizes, the lead executes; the workload and the data shape named by the SA and the result recorded; the migration bundle gated at every DB-bearing deployment; the hotfix from the production tag with a health and rollback checkpoint; a tested deputy and path owners</td></tr>
<tr><td>Round 5: the map and the model</td><td>v2.0: the 3D offices</td><td><b>Not ready:</b> the review policy contradicted itself (always-on versus tagged-only); the e2e-runner wrote test code; the coder was one session among several writers; hooks were advisory where they had to block; no owner for the verifier on Test; duplicate object ids (rooms and people); two navigation rules and two label rules; the branch board did not replay creation, base, merge, deletion or tags; the boards ignored the iteration and the scope change; the floor whiteboard cut its text; a desk could be dragged out of its room; no low-GPU mode; the text UI died with WebGL; duplicate element ids and a focus that went nowhere</td><td>One review policy (section 7); the e2e-runner removed, the qa-verifier the one test runner (T); the coder the one writer (W), the spec-writer drafts (D), judges read (R); fail-closed PreToolUse across Edit, shell and MCP with the claim bound by the launcher; the Test verifier follows the developer proving there; every id unique and checked by a validator; one navigation path and one label rule; the branch board replays every git event from the steps; the boards pane filters by iteration, shows the scope change and a release-only view; the whiteboard wraps and counts its overflow; a drag stays inside the office; a Low GPU toggle and an automatic fallback; the steps, the boards and the inspector work without WebGL; unique ids and a focus that lands on the step heading</td></tr>
'''
r6 = '''<tr><td>Round 6: the cycle, again</td><td>v3.0: the whole set, read against the owner's delivery cycle</td><td><b>Not ready:</b> 21 of the 25 round-5 rows only partly fixed, 20 new findings (13 High) and 8 gaps in the cycle: the claim was a check at resume, not a lease; authority lived in prompts where a hook, an unknown tool or a shell write could slip past; the final tag built a second artifact; production ran on the candidate's own YAML; rc.3 kept rc.2's attestations; a PR completion ignored the target SHA the review saw; the hotfix assumed the release tip; main reached the open sprint by a merge nobody reviewed; Test took the next merge before the owner proved the last; contract tests ran before any provider existed; the review slot was filled twice; the health window had no thresholds; on the map the branch board overshot its slots, the burndown counted the wrong Feature, and the monitors, racks, drag bounds, focus, contrast and the dead canvas had defects</td><td>A lease held by the launcher, rechecked before every write and revoked before a reassignment; the actor's class bound in every guard, unknown tools denied, migrations only by the pinned generator, evidence bound to the worktree's tree hash; one artifact per rc tag and the final tag an alias; the production check on the environment, five attestations and the configuration revision on the change record; every rc.3 approval redone on its own deployment; completion checked against the reviewed target SHA; the hotfix from the release tip only when it equals the change record's SHA, else a patch branch; sync PRs from main into the open sprint; Test held until the owner's proof; the consumer tests in the implementing task's acceptance; one independent slot, the self-review never counts; thresholds and a minimum sample for the health window; the board, the burndown, the monitors, the racks, the drag bounds, the focus, the contrast and the no-WebGL path fixed on the map</td></tr>
'''
r8 = '''<tr><td>Round 8: the generation, the receipt, the live base</td><td>v3.2: the whole set, read again against the owner's cycle</td><td><b>Not ready:</b> 59 of the 65 earlier rows only partly fixed, 20 new findings (14 High) and 7 cycle gaps: the Claim generation did not fence a write already in flight or a detached child, and the protected check compared a tree hash without authenticating the evidence or its generation; Playwright and the MCP allowlists did not follow the agent's class, and the generator had no input digest; the SA wrote contracts/ outside the baseline PR; a revert could not pass the slice it removed; a fix after the freeze could reach the integration landing unqualified; a tag event did not prove its object was the vetted tip; the Test records lacked bundle, schema, run and data results; the production check did not compare the bundle, the window had no date and nothing recorded what was live; the hotfix started from a tag, not from the live deployment; the health percentages were impossible from whole calls; the second story had no evidence of its own; on the map the Feature card still routed to the removed owner, the fix-only connector started at the wrong slot, declutter hid names Show agents promised, labels caught pointer input and an active agent appeared twice. Two points were rejected: N9 (a fix-only PR is a PR into sprint/NN, so the merge-turn rules already bind its verdict to the exact source and target pair) and R12 (the ports already record their tag decision and the verdict that covers them)</td><td>v3.3: the launcher reads the Claim generation with an uncached GET and stops every process under the session's agent identity, the generation rides in the evidence report and the protected check compares it, and a successor starts from the SHA the lead recorded, a later push being salvage; Playwright runs per process into each class's own output folder, the MCP allowlists and the catch-all follow the calling agent's class, and the migration generator runs credential-free on a read-only copy, only its pair and snapshot imported; the SA writes contracts/ only on the design-baseline branch, the Codex verdict is an attestation the lead checks against the head and target, and every port names its source and target SHA, its reviewer, its validation run and its Test deployment; a failed revert is terminal and returns the item to Ready, and Test needs a release condition after it; fix-only picks are serialised on the sprint tip, a moved or conflicted pick re-reviewed, a late forward-port qualified through the integration landing, sprint refs archived, and the two fix-carrying branches have their row; a tag's object is checked against the vetted tip and only the release job creates tags; every DB-bearing deployment records its bundle, schema, run and data result and the partial-apply decision; the production check compares the bundle, the window carries its day in UTC, and deployment receipt DR-0412 is the record of what is live; the hotfix starts from the production tag whose SHA equals the live receipt's source, CR-0413 has its own window and signer, and rc.3's UAT is an equivalence record under flags r14; the health window counts whole calls (1 of 612), and the keep decision, a later incident, the restoration and the hotfix's own window are four records; the model carries one story, AB#1200, with its own walkthrough and acceptance; on the map the Feature card routes to the BA, the fix-only connector starts at the forward-port commit, Show agents keeps every name, labels take no pointer input, each agent has one key and the room returns by id</td></tr>
'''
r7 = '''<tr><td>Round 7: the lease, the hold, the binding</td><td>v3.1: the whole set, read again against the owner's cycle</td><td><b>Not ready:</b> 40 of the 50 round-6 rows only partly fixed, 18 new findings (12 High) and 7 cycle gaps: two PCs could hold a lease for the same claim, and expiry stood in for proof that the old writer had stopped; a role label was not isolation, and the pinned migration generator kept a writable output; a tracked ARGUE.md could not hold its own head SHA; the Test hold could block its own repair; whole-main squash syncs did not advance the common ancestor; the hotfix tip rule read a SHA step 30 never recorded; the production check sat on the environment, not on the connection that deploys; the health rule had no sample, deadline or owner, and the incident was mandatory; on the map the sync connector overshot Now, two step-33 tags shared a pole, closed claims survived, the composer leaked its passes and focus could land on a heading that takes none</td><td>v3.2: the claim carries a Claim generation that the lead's reassign increments and the launcher reads before every write and the push, so the old writer stops by proof, not by a timer; the PreToolUse binding reads each agent's class from the launcher and denies any unlisted tool, Migrations/ is read-only in the writer's sandbox, and the launcher runs the pinned dotnet-ef credential-free on a read-only copy and imports only the migration pair and the snapshot after a lease recheck; the final argue verdict is posted in the PR thread with the head SHA Codex read, which the lead checks before approving, so ARGUE.md never names its own commit, and a lane's ARGUE.md under specs/ lies inside the task's tree hash; the protected check compares the evidence report's tree hash with the source commit's tree and the pusher with the item's Assigned To; a held proof that fails lets only a repair turn or a reviewed revert land, and an applied migration is never reverted; the sync from main becomes a fix-only PR that cherry-picks the forward-port onto the sprint's tip; a build runs only for an rc tag on a protected release or patch ref, and a final tag is an alias; the production stage checks the service connection, the digest, the bundle and the flags against the change record; the hotfix starts from the production tag on release/X.Y, and a required status at PR completion checks that the tip equals the final tag's shipped SHA, else patch/X.Y.Z is cut from that SHA; the health rule names its sample, its deadline and its owner, and the incident is an alternate path; the map keeps the sync connector left of Now, gives each tag its pole, drops closed claims from the wall, disposes the composer's passes and keeps focus on a control; the plan's counts (34 steps, 14 people, 17 agent definitions, 43 instances), roster and UAT roles follow the model, and the Product Owner role is removed: the BA owns the backlog and the business owner decides</td></tr>
'''
rep('<tr><td>Round 4: the live map</td>', R9 + (r8 if ROUND8 else "") + (r7 if ROUND7 else "") + (r6 if ROUND6 else "") + r5 + '<tr><td>Round 4: the live map</td>')
rep("<code>codex/codex-review3.md</code> and <code>codex/codex-review4.md</code>.</p>", "<code>codex/codex-review3.md</code>, <code>codex/codex-review4.md</code>, <code>codex/codex-argue3.md</code> (round 5)" + (", <code>codex/codex-argue4.md</code> (round 6)" if ROUND6 else "") + (", <code>codex/codex-argue5.md</code> (round 7)" if ROUND7 else "") + (" and <code>codex/codex-argue6.md</code> (round 8)" if ROUND8 else "") + ".</p>")

# ---------- the deputy in the failure modes and the rollout; the dead live-map CSS ----------
rep("A backup merger named and tested before kickoff, a merge turn recorded in Boards", "A deputy merger (Developer 1) named and tested before kickoff, a merge turn recorded in Boards")
rep("the backup merger named and tested", "the deputy merger and the path owners named and tested")
ado = [nm for nm, v in AGENTS.items() if "Azure DevOps MCP" in v["tools"] or "Boards" in v["tools"]]
rep("<td>Only named sessions that need it: the writer reading its own item, splitter, scrum-master, lead-assistant. Never critics.</td>", "<td>Only named sessions that need it, each read-only: " + E(", ".join(ado)) + ". Never critics, never the coder.</td>")
rep("<tr><td>Playwright MCP</td><td>react-engineer, qa-verifier</td>", "<tr><td>Playwright MCP</td><td>the coder (every bundle), qa-verifier</td>")
rep("MCP servers and hooks run outside it, so keep them trusted and pinned.</li>", "MCP servers and hooks run outside it, so keep them trusted and pinned.</li>\n        <li><b>No host Docker:</b> the agent identity has no access to the host Docker daemon; Testcontainers and the disposable services run in the sandbox\'s own rootless Podman or dev-container engine.</li>")
rep("The lead or the backup owns recovery.</li>", "The lead or the deputy owns recovery.</li>")
rep("the lead or backup owns recovery", "the lead or the deputy owns recovery")
rep("and migration files unless the item is a human-approved <code>migration</code> item for the owning service's paths.</td>", "and migration files: only the pinned generator command may create one, under the owning service's <code>Migrations/</code> folder, on a human-approved <code>migration</code> item, and an Edit on a migration is refused. A write by a shell command is confined by the sandbox mount and, if it slips through, caught by the tree-hash check at Stop.</td>")
rep("<td>Independent critic and second reviewer when Claude wrote the work: a read-only judge on a bounded packet, one pinned model, a per-item cap. Never a writer in the factory.</td>", "<td>Independent critic when Claude wrote the work; on a risk-tagged PR the one independent review slot, replacing the standard pass: a read-only judge on a bounded packet, one pinned model, a per-item cap. Never a writer in the factory.</td>")
rep("completion only while the validated source/target SHAs still match; pause on a red main</td>", "completion only while the validated source/target SHAs still match; pause on a red sprint build</td>")
rep("<td>After one working day with no checkpoint, the owner is contacted; the takeover is recorded with a fresh revision check, and the old owner stops on mismatch</td>", "<td>After one working day with no checkpoint, the owner is contacted; the lead\'s reassign revokes the lease before the Boards PATCH, the old session\'s launcher stops its process tree and unmounts the worktree, and the new owner\'s launcher mounts only after the lease is released or expired</td>")
rep("<li><b>The trusted launcher:</b> starts agent sessions in WSL2 or a dev container under a separate identity, verifies the Boards claim and mounts only the claimed checkout as writable.</li>", "<li><b>The trusted launcher:</b> starts agent sessions in WSL2 or a dev container under a separate identity, holds one lease per claim (the item, the assignee, the Boards revision) outside the worktree, mounts only the claimed checkout as writable and rechecks the lease before every allowed write and before the human push.</li>")
rep("<li><b>Authority:</b> the writer cannot leave its checkout, and judge and draft sessions cannot change source or Azure state. Each actor is tested on a green PR: only the lead or backup can complete it.</li>", "<li><b>Authority:</b> the writer cannot leave its item\'s paths, and judge and draft sessions cannot change source or Azure state; the negative cases include a hook missing, a hook timing out, an unknown tool and a file changed by a shell command. Each actor is tested on a green PR: only the lead or the deputy can complete it.</li>")
si = t.find("<style>"); sj = t.find("</style>")
css = t[si:sj]
_i = css.find("/* live map */"); _k = css.find("[hidden]{display:none!important}")
assert 0 < _i < _k, ("live map css block", _i, _k)
css2 = css[:_i] + css[_k:]
assert css2.count("{") == css2.count("}"), "css braces"
assert not [l for l in css2.split("\n") if "lm-" in l or "lmSvg" in l or "lmCount" in l], "live map css left"
t = t[:si] + css2 + t[sj:]

# ---------- section 8: skills ----------
SK = M["SKILLS"]
s8 = f'''<!-- 8 -->
<section id="skills">
  <h2>8 · Skills catalog</h2>
  <p class="lede">A skill is a procedure loaded on demand (<code>SKILL.md</code>): when to use it, what it reads, what it produces, what it must never do, and when to stop and escalate. The packs below are the factory plugins; each names who runs it. Codex installs the same skills in <code>.agents/skills/&lt;name&gt;/SKILL.md</code>. The kind label is for orientation: permissions come from the session's profile, never from a plugin label or <code>allowed-tools</code>. Project-specific knowledge, such as the domain pack, lives in the project repo. The coder's four bundles (section 5) are sets of these skills, chosen per task.</p>
  <div class="grid g3">{"".join(f'<div class="card"><h4 style="margin:0 0 2px"><code>{E(p["p"])}</code></h4><p style="margin:0 0 6px;color:var(--muted);font-size:13px">runs: {E(p["who"])}</p><ul class="tight">{"".join(f"<li>{E(s)}</li>" for s in p["s"])}</ul></div>' for p in SK)}</div>
</section>

'''
i, j = sec("<!-- 8 -->", "<!-- 9"); t = t[:i] + s8 + t[j:]

# ---------- no product owner on this team (2026-12-09) ----------
rep("the lead decides technical questions, and the PO or domain expert decides business ones.", "the lead decides technical questions, and the business owner, advised by the BA, or the domain expert decides business ones (there is no product owner).")
rep("(Spec Kit style)</td><td>Lead + PO</td>", "(Spec Kit style)</td><td>Lead + BA</td>")
rep("factory-business/    po-assistant, business-analyst,", "factory-business/    business-analyst,")
rep("managed settings, the sandbox and the session's identity, never an agent file. Plugin subagents", "managed settings, the sandbox and the session's identity set the ceiling; inside the writer's session a subagent is narrowed by its agent file's explicit <code>tools</code> list (no Bash and no MCP for the D and R kinds) and by the PreToolUse class binding, and the sandbox mount is shared. Plugin subagents")
# ---------- footer, scripts ----------
rep("Agentic Factory plan v1.2 (live map added, reviewed by Codex round 4)", "Agentic Factory plan v3.4 (the cycle to production, release branches, authority classes, the lease generation, the tree hash, fix-only PRs, no product owner, the agents layer, ten agents and the built practices; Codex rounds 5" + (", 6" if ROUND6 else "") + (", 7" if ROUND7 else "") + (" and 8" if ROUND8 else "") + " applied)")
i = t.find("<script>"); j = t.rfind("</script>") + len("</script>")
theme = '''<script>
(function(){const btn=document.getElementById("themeBtn");function setTheme(t){document.documentElement.dataset.theme=t;btn.textContent=t==="dark"?"Light theme":"Dark theme";try{localStorage.setItem("af-theme",t)}catch(e){}}let saved=null;try{saved=localStorage.getItem("af-theme")}catch(e){}setTheme(saved||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"));btn.addEventListener("click",()=>setTheme(document.documentElement.dataset.theme==="dark"?"light":"dark"))})();
</script>'''
t = t[:i] + theme + t[j:]
open(P, "w", encoding="utf-8", newline="\n").write(t)
left = {w: t.count(w) for w in ["domain-checker", "uat-assistant", "test-case-writer", "release-assistant", "vuln-triager", "scrum-master agent", "1 1 In round", "3–4", "lm-", "backup", "Round 6", "Round 7", "Round 8", "ROUND8_", "Product Owner", " PO ", "the PO", "po-assistant", "ROUND7_FIXES", "sync PR", "stations", "work/AB-", "PC 1: Developer A", "e2e-runner", "Backup merger", "29 steps", "four PCs", "Four PCs", "Three developer PCs", "development, testing and qa", "Contracts between microservices"]}
print("plan written", len(t), left)
