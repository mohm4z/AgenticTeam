#!/bin/bash
# vuln_check.sh Local <output folder> — the gate's vulnerable-package check (ML86, Mohammad 2026-10-10), run by Haiku from
# Claude's brief on the developer's PC. It is the ONE approved exception to CLAUDE.md «Nothing needs the internet»: its two
# commands read the public advisory databases (the NuGet source's and the npm registry's), so it runs on Local only and
# refuses anything else with exit 2 before a command is sent — the first argument must be Local (the environment is named to
# the tool, as deploy/publish.ps1 is told its server), and ASPNETCORE_ENVIRONMENT, when the shell carries one (a server's
# does), must be Local too. No key or token is involved; nothing is installed, fixed or changed in the repository.
# Runs `dotnet list Bayan.slnx package --vulnerable --include-transitive` (as JSON) and, in frontend/bayan-web, `npm audit`
# (as JSON); writes both outputs under <output folder> (vuln-dotnet.json, vuln-npm.json, a .err beside one that wrote to
# stderr) and the packages they name to vuln-packages.txt; prints one summary line per side — the vulnerable packages counted
# by severity — and exits 0 when neither side names one, 1 when one does or a side gave no answer.
source "$(dirname "${BASH_SOURCE[0]}")/common.sh"
[ $# -eq 2 ] || { echo "usage: vuln_check.sh Local <output folder>  (Local only: the check reads the public advisory databases)" >&2; exit 2; }
[ "$1" = Local ] || { echo "refused: the vulnerable-package check runs on Local only, never on a server (asked for: $1); nothing was sent" >&2; exit 2; }
[ -z "$ASPNETCORE_ENVIRONMENT" ] || [ "$ASPNETCORE_ENVIRONMENT" = Local ] \
  || { echo "refused: this shell's ASPNETCORE_ENVIRONMENT is $ASPNETCORE_ENVIRONMENT, not Local; nothing was sent" >&2; exit 2; }
mkdir -p "$2" && OUT="$(cd "$2" && pwd)" || { echo "no output folder $2" >&2; exit 1; }
cd "$REPO_DIR" || exit 1
DOTNET_CLI_UI_LANGUAGE=en dotnet list Bayan.slnx package --vulnerable --include-transitive --format json > "$OUT/vuln-dotnet.json" 2> "$OUT/vuln-dotnet.err"
(cd frontend/bayan-web && npm audit --json > "$OUT/vuln-npm.json" 2> "$OUT/vuln-npm.err")
for e in "$OUT/vuln-dotnet.err" "$OUT/vuln-npm.err"; do [ -s "$e" ] || rm -f "$e"; done
python -I - "$(winpath "$OUT")" <<'PY'
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
out = sys.argv[1]
SEVERITIES = ["critical", "high", "moderate", "low"]   # the two advisory databases' own words, worst first


def read(name):
    """The JSON document a command printed, or None when it printed none (the source was not reached, or the tool failed)."""
    text = open(f"{out}/{name}", encoding="utf-8", errors="replace").read()
    start = text.find("{")
    try:
        return json.JSONDecoder().raw_decode(text[start:])[0] if start >= 0 else None
    except ValueError:
        return None


def worst(severities):
    known = [s for s in severities if s in SEVERITIES]
    return min(known, key=SEVERITIES.index) if known else "other"


def dotnet(doc):
    """NuGet's side: (the vulnerable packages, the projects it could not read), or None when there is no answer."""
    if doc is None or "projects" not in doc:
        return None
    found = {}
    for project in doc["projects"]:
        for framework in project.get("frameworks", []):
            for package in framework.get("topLevelPackages", []) + framework.get("transitivePackages", []):
                for v in package.get("vulnerabilities", []):
                    entry = found.setdefault((package["id"], package.get("resolvedVersion", "")), {"severities": [], "advisories": set()})
                    entry["severities"].append(str(v.get("severity", "")).lower())
                    entry["advisories"].add(v.get("advisoryurl", ""))
    packages = [(f"{name} {version}", worst(e["severities"]), " ".join(sorted(e["advisories"]))) for (name, version), e in sorted(found.items())]
    # The client's project file holds no NuGet package (npm audit reads its packages), so only a C# project left unread counts.
    unread = sorted({p.get("project", "") for p in doc.get("problems", []) if p.get("level") == "error" and p.get("project", "").endswith(".csproj")})
    return packages, unread


def npm(doc):
    """npm's side: the vulnerable packages, or None when the answer is not an audit report."""
    if doc is None or "vulnerabilities" not in doc or "error" in doc:
        return None
    def detail(v):   # whether the client names the package itself, then the advisories behind it
        return " ".join(["direct" if v.get("isDirect") else "transitive"] + sorted({via["url"] for via in v.get("via", []) if isinstance(via, dict) and via.get("url")}))
    return [(f"{name} {v.get('range', '')}".strip(), worst([str(v.get("severity", "")).lower()]), detail(v)) for name, v in sorted(doc["vulnerabilities"].items())], []


def line(side, answer, file):
    if answer is None:
        return f"{side}: NO ANSWER — the advisory source was not reached or the output is not a report — {out}/{file}"
    packages, unread = answer
    counts = ", ".join(f"{s} {sum(1 for p in packages if p[1] == s)}" for s in SEVERITIES + ["other"])
    return f"{side}: {len(packages)} vulnerable package(s) — {counts}" + (f" — {len(unread)} project(s) NOT READ: {', '.join(unread)}" if unread else "") + f" — {out}/{file}"


sides = [("dotnet", dotnet(read("vuln-dotnet.json")), "vuln-dotnet.json"), ("npm", npm(read("vuln-npm.json")), "vuln-npm.json")]
with open(f"{out}/vuln-packages.txt", "w", encoding="utf-8", newline="\n") as names:
    for side, answer, _ in sides:
        for package, severity, detail in (answer[0] if answer else []):
            names.write(f"{side}\t{package}\t{severity}\t{detail}\n")
for side, answer, file in sides:
    print(line(side, answer, file))
sys.exit(0 if all(answer is not None and not answer[0] and not answer[1] for _, answer, _ in sides) else 1)
PY
