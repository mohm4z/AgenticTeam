import os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
# project_names.py <tree> <file>... — stage «hunt» (the boundary of CLAUDE.md «The pipeline»), run by free_hunt.sh: the list of
# Project's names (every class, interface, enum, record, struct and TypeScript type of four letters or more across backend/ and
# frontend/project-web/src of <tree>, plus every CREATE TABLE name under deploy/ — every one, not only the first 300) matched
# against each file as whole tokens. Prints per file the matches; exit 1 if any. With STRIP=1 in the environment, every line
# naming one is deleted whole (never rewritten) and the file keeps at most 50 lines.
if len(sys.argv) < 3:
    sys.exit("usage: python project_names.py <tree> <file>...  (STRIP=1 deletes the lines naming one)")
repo, files = sys.argv[1], sys.argv[2:]
names, seen = [], set()
def add(n):
    if len(n) >= 4 and n not in seen: seen.add(n); names.append(n)
decl = re.compile(r"\b(?:class|interface|enum|record|struct)\s+([A-Z]\w+)")
tdecl = re.compile(r"\b(?:type|interface|enum|class)\s+([A-Z]\w+)")
table = re.compile(r"(?i)CREATE\s+TABLE\s+(?:\[?\w+\]?\.)?\[?\"?(\w+)")
for root, sub, pat in [("backend", decl, (".cs",)), ("frontend/project-web/src", tdecl, (".ts", ".tsx")), ("deploy", table, (".sql",))]:
    for d, dirs, fs in os.walk(os.path.join(repo, root)):
        dirs[:] = sorted(x for x in dirs if x not in ("bin", "obj", "node_modules", "Migrations"))
        for f in sorted(fs):
            if f.endswith(pat):
                for m in sub.finditer(open(os.path.join(d, f), encoding="utf-8", errors="ignore").read()): add(m.group(1))
rx = re.compile(r"\b(" + "|".join(map(re.escape, sorted(names, key=len, reverse=True))) + r")\b")
bad = 0
for f in files:
    text = open(f, encoding="utf-8").read()
    hits = sorted(set(rx.findall(text)))
    if os.environ.get("STRIP") and hits:   # delete every line naming one, whole — never rewrite an identifier
        kept = [l for l in text.splitlines() if not rx.search(l)]
        open(f, "w", encoding="utf-8", newline="\n").write("\n".join(kept[:50]) + "\n")
        print(f"  stripped {len(text.splitlines()) - len(kept)} lines, {min(len(kept), 50)} left")
    print(f"{os.path.basename(os.path.dirname(f))}/{os.path.basename(f)}: {len(hits)} names{': ' + ', '.join(hits[:12]) if hits else ''}")
    bad += bool(hits)
print(f"list: {len(names)} names"); sys.exit(1 if bad else 0)
