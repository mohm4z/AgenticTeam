# The kit's check of test_select.py (Lane 795, a work item): python -I test-select.check.py <path to test_select.py>
# The script is run on scratch trees this check builds under $PIPELINE_WORK/checks-work/test-select/ (a few projects with a
# ProjectReference graph, a Project.slnx and a client with feature folders), each case on a change list of its own. T1 to T20 are the spec's
# edge cases, T21 a fix round's, T22 and T23 a work item's (a project under a grouping folder: selected through its references, and in
# the inventory); one line per case, PASS or FAIL; exit 1 when any fails.
import importlib.util, os, shutil, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
script = os.path.abspath(sys.argv[1])
work = os.path.join(os.environ.get("PIPELINE_WORK") or sys.exit("PIPELINE_WORK is not set: the checks keep their scratch folders under it"), "checks-work", "test-select")
shutil.rmtree(work, ignore_errors=True)
os.makedirs(work)
failed = 0
CLIENT = "frontend/project-web"
BT = "tests/Project.Tests"
MT = "tests/M.Tests"


def check(name, ok, detail=""):
    global failed
    print(f"{'PASS' if ok else 'FAIL'} {name}{'' if ok else ' — ' + str(detail)[:600]}")
    failed += 0 if ok else 1


def proj(*refs):
    items = "".join(f'<ProjectReference Include="{r}" />' for r in refs)
    return f'<Project Sdk="Microsoft.NET.Sdk"><ItemGroup>{items}</ItemGroup></Project>'


def slnx(*paths):
    return "<Solution>" + "".join(f'<Project Path="{p}" />' for p in paths) + "</Solution>"


# the scratch tree: M (and its test project M.Tests) references K; N stands alone; Project.Tests references all three
ALL_SLNX = ["backend/M/M.csproj", "backend/K/K.csproj", "backend/N/N.csproj", "tests/Project.Tests/Project.Tests.csproj", "tests/M.Tests/M.Tests.csproj"]
BASE = {
    "backend/M/M.csproj": proj("..\\K\\K.csproj"),
    "backend/K/K.csproj": proj(),
    "backend/N/N.csproj": proj(),
    "tests/Project.Tests/Project.Tests.csproj": proj("..\\..\\backend\\M\\M.csproj", "..\\..\\backend\\K\\K.csproj", "..\\..\\backend\\N\\N.csproj"),
    "tests/M.Tests/M.Tests.csproj": proj("../../backend/M/M.csproj"),
    "Project.slnx": slnx(*ALL_SLNX),
    CLIENT + "/src/pages/quality/X.tsx": "export const X = 1\n",
    CLIENT + "/src/pages/quality/X.test.tsx": "import { X } from './X'\n",
    CLIENT + "/src/pages/registration/R.tsx": "export const R = 1\n",
    CLIENT + "/src/pages/work/W.tsx": "import { R } from '../registration/R'\nexport const W = R\n",
    CLIENT + "/src/pages/other/O.tsx": "export const O = 1\n",
    CLIENT + "/src/shared/a.guard.test.ts": "export {}\n",
    CLIENT + "/src/app/r.test.ts": "import fs from 'node:fs'\n",
    CLIENT + "/src/app/screens.a11y.test.tsx": "export const all = import.meta.glob('../pages/*/*.tsx')\n",
}
READERS = ["src/app/r.test.ts"]
FIXED = ["src/app/r.test.ts", "src/app/screens.a11y.test.tsx", "src/shared/a.guard.test.ts"]
counter = 0


def tree(extra=None, drop=()):
    """a scratch repository: BASE with <extra> written over it and <drop> left out; extra values may be bytes."""
    global counter
    counter += 1
    root = os.path.join(work, f"t{counter}")
    files = {k: v for k, v in BASE.items() if k not in drop}
    files.update(extra or {})
    for rel, text in files.items():
        path = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as file:
            file.write(text if isinstance(text, bytes) else text.encode("utf-8"))
    return root


def select(root, changes, readers=READERS, raw=None, readers_missing=False):
    """test_select.py on <changes> [(status, path)]: (exit code, the parsed select.txt, its text)."""
    change_file, readers_file, out = (os.path.join(root, n) for n in ("change.z", "readers.z", "out"))
    if raw is not False:
        with open(change_file, "wb") as file:
            file.write(raw if raw is not None else b"".join(s.encode() + b"\0" + p.encode() + b"\0" for s, p in changes))
    with open(readers_file, "wb") as file:
        file.write(b"".join(r.encode() + b"\0" for r in readers))
    if readers_missing:
        os.remove(readers_file)
    done = subprocess.run([sys.executable, "-I", script, root, change_file, readers_file, out], capture_output=True, text=True, encoding="utf-8")
    try:
        with open(os.path.join(out, "select.txt"), encoding="utf-8") as file:
            text = file.read()
    except OSError:
        return done.returncode, None, done.stdout + done.stderr
    lines = text.splitlines()
    parsed = {"server": next((l.split(" ")[1] for l in lines if l.startswith("server: ")), None),
              "client": next((l.split(" ")[1] for l in lines if l.startswith("client: ")), None),
              "projects": [l.split(": ", 1)[1] for l in lines if l.startswith("server-project: ")],
              "filters": [l.split(": ", 1)[1] for l in lines if l.startswith("client-filter: ")],
              "doubts": [l for l in lines if l.startswith("selection-doubt: ")],
              "unregistered": [l.split(": ", 1)[1] for l in lines if l.startswith("unregistered: ")]}
    return done.returncode, parsed, text


def doubt(parsed, scope, *words):
    return any(d.startswith(f"selection-doubt: {scope} — ") and all(w in d for w in words) for d in parsed["doubts"])


def run(name, root, changes, **kw):
    rc, parsed, text = select(root, changes, **kw)
    if parsed is None:
        check(name, False, f"no select.txt, exit {rc}: {text}")
    return parsed, text, rc


# T1: a change list that cannot be read is doubt: everything, the file named
root = tree()
parsed, text, rc = run("T1", root, [], raw=False)
check("T1 a missing change list: server all, client whole, a doubt line for each naming the file, every test project listed",
      parsed and rc == 0 and parsed["server"] == "all" and parsed["client"] == "whole" and parsed["projects"] == [BT, MT] and doubt(parsed, "server", "change.z") and doubt(parsed, "client", "change.z") and not parsed["filters"], text)
parsed, text, rc = run("T1b", root, [], raw=b"M\0backend/M/x.cs\0M\0")
check("T1b a truncated pair: the same doubt", parsed and parsed["server"] == "all" and parsed["client"] == "whole" and doubt(parsed, "server", "change.z"), text)

# T2 (C5): a change under tests/Project.Tests, which is the one test project
root = tree(drop=("tests/M.Tests/M.Tests.csproj",), extra={"Project.slnx": slnx(*ALL_SLNX[:4])})
parsed, text, rc = run("T2", root, [("M", BT + "/a.cs")])
check("T2 only tests/Project.Tests exists and a path under it changed: server selected, the one project", parsed and parsed["server"] == "selected" and parsed["projects"] == [BT] and not parsed["doubts"], text)

# T3 to T6: the module graph
root = tree()
parsed, text, rc = run("T3", root, [("M", "backend/M/x.cs")])
check("T3 a change in a module that has a test project: Project.Tests and M.Tests", parsed and parsed["server"] == "selected" and parsed["projects"] == [BT, MT], text)
parsed, text, rc = run("T4", root, [("M", "backend/K/y.cs")])
check("T4 a change in a project the module depends on: Project.Tests and M.Tests (the closure)", parsed and parsed["server"] == "selected" and parsed["projects"] == [BT, MT], text)
parsed, text, rc = run("T5", root, [("M", "backend/N/z.cs")])
check("T5 a change in another module that M.Tests does not reach: Project.Tests only", parsed and parsed["server"] == "selected" and parsed["projects"] == [BT], text)
parsed, text, rc = run("T6", root, [("A", MT + "/a.cs")])
check("T6 a change in the test project itself: Project.Tests and M.Tests", parsed and parsed["projects"] == [BT, MT], text)

# T7: paths that belong to no project and no server test
bad = []
for path in ("frontend/x.txt", "docs/a/b.md", ".claude/skills/s/SKILL.md", "tools/pipeline/gate_check.sh", "tools/postman/c.json", "README.md"):
    parsed, text, rc = run("T7", root, [("M", path)])
    if not (parsed and parsed["server"] == "selected" and parsed["projects"] == [BT]):
        bad.append(f"{path}: {text}")
check("T7 a client, document, skill, kit, collection or root-note path: no module test project from it", not bad, bad)

# T8: any other path in no project
bad = []
for path in ("Project.slnx", "Directory.Build.props", "global.json", "deploy/oracle/a.sql", "tools/Add-Migration.ps1"):
    parsed, text, rc = run("T8", root, [("M", path)])
    if not (parsed and parsed["server"] == "all" and parsed["projects"] == [BT, MT] and not parsed["doubts"]):
        bad.append(f"{path}: {text}")
check("T8 a path in no project that is not server-neutral: server all, every test project, no doubt (a mapped change)", not bad, bad)

# T9: a project file that cannot be read, or a reference to a file that is not there
root9 = tree({"backend/K/K.csproj": "<Project><not xml"})
parsed, text, rc = run("T9", root9, [("M", "backend/N/z.cs")])
check("T9 a malformed project file: server all, a doubt line naming it, every test project", parsed and parsed["server"] == "all" and parsed["projects"] == [BT, MT] and doubt(parsed, "server", "backend/K/K.csproj"), text)
root9 = tree({"backend/M/M.csproj": proj("..\\Missing\\Missing.csproj")})
parsed, text, rc = run("T9b", root9, [("M", "backend/N/z.cs")])
check("T9b a reference to a project that is not there: server all, the reference named", parsed and parsed["server"] == "all" and doubt(parsed, "server", "Missing.csproj"), text)

# T10: no client path changed
root = tree()
parsed, text, rc = run("T10", root, [("M", "backend/M/x.cs")])
check("T10 a backend-only change: client guards, the filters are the guards, the readers and the import.meta.glob test file, no folder",
      parsed and parsed["client"] == "guards" and parsed["filters"] == FIXED and not parsed["doubts"], text)

# T11: one feature folder
parsed, text, rc = run("T11", root, [("M", CLIENT + "/src/pages/quality/X.tsx")])
check("T11 a change inside one feature folder: client folders, that folder's filter and the fixed ones, no other feature", parsed and parsed["client"] == "folders" and parsed["filters"] == ["src/pages/quality/"] + FIXED, text)

# T12: a feature imported by another, by four routes
WORK = CLIENT + "/src/pages/work/W.tsx"
cases = {
    "T12a a side-effect import": {WORK: "import '../registration/R'\n"},
    "T12b a re-export through a file under shared": {WORK: "import { R } from '../../shared/reexport'\nexport const W = R\n", CLIENT + "/src/shared/reexport.ts": "export * from '../pages/registration/R'\n"},
    "T12c a literal dynamic import": {WORK: "export const load = () => import('../registration/R')\n"},
    "T12d an import in the base tree (named import)": {},
}
for name, extra in cases.items():
    parsed, text, rc = run(name, tree(extra), [("M", CLIENT + "/src/pages/registration/R.tsx")])
    check(name + ": registration and work, repeated to a fixed point, not quality or other",
          parsed and parsed["client"] == "folders" and parsed["filters"] == ["src/pages/registration/", "src/pages/work/"] + FIXED, text)
parsed, text, rc = run("T12e", tree({WORK: "import { Z } from '../registration/Missing'\n"}), [("M", CLIENT + "/src/pages/registration/R.tsx")])
check("T12e a relative import that resolves to no file: client whole, the importing file and the specifier named, no filter",
      parsed and parsed["client"] == "whole" and not parsed["filters"] and doubt(parsed, "client", "pages/work/W.tsx", "../registration/Missing"), text)
parsed, text, rc = run("T12f", tree({CLIENT + "/src/pages/other/O.tsx": "import { R } from 'pages/registration/R'\n"}), [("M", CLIENT + "/src/pages/registration/R.tsx")])
check("T12f an alias import that names a folder under src: resolved, the feature that uses it is selected",
      parsed and parsed["client"] == "folders" and "src/pages/other/" in parsed["filters"] and "src/pages/work/" in parsed["filters"], text)
parsed, text, rc = run("T12g", tree({WORK: "export const load = (name: string) => import('../registration/' + name)\n"}), [("M", CLIENT + "/src/pages/registration/R.tsx")])
check("T12g an import() that starts with a literal and adds to it: client whole, a doubt line naming the file, no filter",
      parsed and parsed["client"] == "whole" and not parsed["filters"] and doubt(parsed, "client", "pages/work/W.tsx"), text)

# T13: shared, shell, root, configuration, and a reference an MSBuild props file carries
bad = []
for path in ("src/shared/ui/A.tsx", "src/app/x.ts", "src/main.tsx", "src/ll150.test-setup.ts", "package.json", "vite.config.ts", "tsconfig.json", "public/a.svg", "index.html"):
    parsed, text, rc = run("T13", root, [("M", CLIENT + "/" + path)])
    if not (parsed and parsed["client"] == "whole" and not parsed["filters"] and not any(d.startswith("selection-doubt: client") for d in parsed["doubts"])):
        bad.append(f"{path}: {text}")
check("T13 a shared, shell, root, configuration or public path: client whole, no filter, no doubt (a mapped change)", not bad, bad)
root13 = tree({"Directory.Build.props": '<Project><ItemGroup><ProjectReference Include="backend/K/K.csproj" /></ItemGroup></Project>'})
parsed, text, rc = run("T13b", root13, [("M", "backend/N/z.cs")])
check("T13b a ProjectReference in Directory.Build.props: server all, a doubt line naming the file", parsed and parsed["server"] == "all" and doubt(parsed, "server", "Directory.Build.props"), text)
root13 = tree({"backend/M/Directory.Build.props": '<Project><ItemGroup><ProjectReference Include="../K/K.csproj" /></ItemGroup></Project>'})
parsed, text, rc = run("T13c", root13, [("M", "backend/K/y.cs")])
check("T13c a ProjectReference in a project folder's own Directory.Build.props: server all, both test projects, a doubt line naming the file",
      parsed and parsed["server"] == "all" and parsed["projects"] == [BT, MT] and doubt(parsed, "server", "backend/M/Directory.Build.props"), text)

# T14, T15: a deleted client file, a file directly in pages
parsed, text, rc = run("T14", root, [("D", CLIENT + "/src/pages/quality/X.tsx")])
check("T14 a deleted client file: client whole", parsed and parsed["client"] == "whole" and not parsed["filters"], text)
parsed, text, rc = run("T15", root, [("M", CLIENT + "/src/pages/x.ts")])
check("T15 a file directly in pages: client whole", parsed and parsed["client"] == "whole" and not parsed["filters"], text)

# T16: a page file the import scan cannot read
root16 = tree({CLIENT + "/src/pages/other/Bad.tsx": b"export const a = '\xff\xfe'\n"})
parsed, text, rc = run("T16", root16, [("M", CLIENT + "/src/pages/quality/X.tsx")])
check("T16 a source file that is not UTF-8: client whole, a doubt line naming it", parsed and parsed["client"] == "whole" and not parsed["filters"] and doubt(parsed, "client", "pages/other/Bad.tsx"), text)
parsed, text, rc = run("T16b", root, [("M", CLIENT + "/src/pages/quality/X.tsx")], readers_missing=True)
check("T16b a readers list that is not there: client whole, a doubt line naming it", parsed and parsed["client"] == "whole" and doubt(parsed, "client", "readers.z"), text)

# T17: the inventory — a test project Project.slnx does not list
root17 = tree({"Project.slnx": slnx(*ALL_SLNX[:4])})
parsed, text, rc = run("T17", root17, [("M", "backend/N/z.cs")])
check("T17 a test project missing from Project.slnx: an «unregistered: tests/M.Tests» line, exit 0", parsed and rc == 0 and parsed["unregistered"] == [MT], text)
done = subprocess.run([sys.executable, "-I", script, "--check-inventory", root17], capture_output=True, text=True, encoding="utf-8")
check("T17b --check-inventory on it: exit 1, M.Tests named", done.returncode == 1 and "unregistered: " + MT in done.stdout and done.stdout.splitlines()[0] == BT, done.stdout + done.stderr)
done = subprocess.run([sys.executable, "-I", script, "--check-inventory", root], capture_output=True, text=True, encoding="utf-8")
check("T17c --check-inventory with both registered: exit 0, Project.Tests then M.Tests listed and nothing else", done.returncode == 0 and done.stdout.split() == [BT, MT], done.stdout + done.stderr)
root17 = tree(drop=("Project.slnx",))
done = subprocess.run([sys.executable, "-I", script, "--check-inventory", root17], capture_output=True, text=True, encoding="utf-8")
check("T17d --check-inventory with no Project.slnx: exit 1, the file named", done.returncode == 1 and "Project.slnx" in done.stdout, done.stdout + done.stderr)
root17 = tree({"tests/M.Tests/Other.csproj": proj()})
done = subprocess.run([sys.executable, "-I", script, "--check-inventory", root17], capture_output=True, text=True, encoding="utf-8")
check("T17e --check-inventory on a test folder it cannot place (two project files): exit 1, the folder named",
      done.returncode == 1 and "error: " in done.stdout and MT in done.stdout, done.stdout + done.stderr)

# T18: an MSBuild Import hides a reference
root18 = tree({"backend/M/M.csproj": '<Project Sdk="Microsoft.NET.Sdk"><Import Project="refs.props" /></Project>',
               "backend/M/refs.props": proj("..\\K\\K.csproj")})
parsed, text, rc = run("T18", root18, [("M", "backend/K/y.cs")])
check("T18 an Import carries the only M to K reference: server all, a doubt line naming M.csproj and refs.props, both test projects listed",
      parsed and parsed["server"] == "all" and parsed["projects"] == [BT, MT] and doubt(parsed, "server", "M.csproj", "refs.props"), text)

# T19: import.meta.glob in a source file that is not a test
root19 = tree({CLIENT + "/src/pages/work/registry.ts": "export const all = import.meta.glob('../registration/*.tsx')\n"})
parsed, text, rc = run("T19", root19, [("M", CLIENT + "/src/pages/registration/R.tsx")])
check("T19 import.meta.glob in a non-test file: client whole, a doubt line naming registry.ts, no client-filter line",
      parsed and parsed["client"] == "whole" and not parsed["filters"] and doubt(parsed, "client", "registry.ts"), text)

# T20: a support project under tests/ is a node, never a test project
root20 = tree({"tests/Shared.TestSupport/Shared.TestSupport.csproj": proj(), "tests/M.Tests/M.Tests.csproj": proj("../../backend/M/M.csproj", "../Shared.TestSupport/Shared.TestSupport.csproj"),
               "Project.slnx": slnx(*ALL_SLNX, "tests/Shared.TestSupport/Shared.TestSupport.csproj")})
parsed, text, rc = run("T20", root20, [("M", "tests/Shared.TestSupport/h.cs")])
check("T20 a change in a support project: Project.Tests and M.Tests, the support project is not a test project", parsed and parsed["server"] == "selected" and parsed["projects"] == [BT, MT], text)
done = subprocess.run([sys.executable, "-I", script, "--check-inventory", root20], capture_output=True, text=True, encoding="utf-8")
check("T20b the inventory does not ask for it", done.returncode == 0 and done.stdout.split() == [BT, MT], done.stdout + done.stderr)

# T21 (fix round 2): a client folder the import scan cannot list is doubt, never a folder left out of the graph
root21 = tree()
locked = os.path.join(root21, *CLIENT.split("/"), "src", "pages", "other")
lock = (["icacls", locked, "/deny", "*S-1-1-0:(RD)"], ["icacls", locked, "/remove:d", "*S-1-1-0"]) if os.name == "nt" else None
try:
    if lock:
        subprocess.run(lock[0], capture_output=True, check=True)
    else:
        os.chmod(locked, 0)
    parsed, text, rc = run("T21", root21, [("M", CLIENT + "/src/pages/quality/X.tsx")])
finally:
    if lock:
        subprocess.run(lock[1], capture_output=True)
    else:
        os.chmod(locked, 0o755)
check("T21 a client folder that cannot be listed: client whole, a doubt line naming it, no client-filter line",
      parsed and parsed["client"] == "whole" and not parsed["filters"] and doubt(parsed, "client", "src/pages/other"), text)

# T22: a project under grouping folders - backend/Modules/<Module>/ and tests/Modules/<Module>/ - is found, owns its changes
# and selects the test projects that reach it, a nested one included
WT = "tests/Modules/Workflow/Project.Workflow.Tests"
WF = "backend/Modules/Workflow/Project.Workflow"
root22 = tree({WF + "/Project.Workflow.csproj": proj(),
               BT + "/Project.Tests.csproj": proj("..\\..\\backend\\M\\M.csproj", "..\\..\\backend\\Modules\\Workflow\\Project.Workflow\\Project.Workflow.csproj"),
               WT + "/Project.Workflow.Tests.csproj": proj("../../../../backend/Modules/Workflow/Project.Workflow/Project.Workflow.csproj"),
               "Project.slnx": slnx(*ALL_SLNX, WF + "/Project.Workflow.csproj", WT + "/Project.Workflow.Tests.csproj")})
parsed, text, rc = run("T22", root22, [("M", WF + "/X.cs")])
check("T22 a change in a module's project under backend/Modules/: Project.Tests and the nested Project.Workflow.Tests, not all",
      parsed and parsed["server"] == "selected" and parsed["projects"] == [BT, WT], text)

# T23: the inventory lists a test project under tests/Modules/<Module>/ and asks Project.slnx for it; nothing in build output,
# packages, test data, a hidden folder, deeper than three levels or inside another project is a project; a folder with two project files
# is no test project and no doubt, and a folder named like a project file is no project file
T23_SLNX = ["backend/M/M.csproj", "backend/K/K.csproj", "backend/N/N.csproj", BT + "/Project.Tests.csproj"]
T23_EXTRA = {WT + "/Project.Workflow.Tests.csproj": proj(), "Project.slnx": slnx(*T23_SLNX, WT + "/Project.Workflow.Tests.csproj")}
for rel in ("bin/Bin.Tests", "obj/Obj.Tests", "node_modules/Deps.Tests", "testdata/Data.Tests", ".scratch/Hidden.Tests",
            "Modules/Workflow/Extra/Deep.Tests", "Modules/Workflow/Project.Workflow.Tests/Inner.Tests",
            "Project.Tests.Support", "Project.Tests.Support/Inner.Tests"):   # the last inside a project two levels down: only the stop at a project leaves it out
    T23_EXTRA[f"tests/{rel}/{rel.rsplit('/', 1)[-1]}.csproj"] = proj()
for name in ("Two.Tests.csproj", "Other.csproj"):   # a folder with two project files, present for both inventories
    T23_EXTRA[f"tests/Two.Tests/{name}"] = proj()
T23_EXTRA["tests/Phantom.Tests/Phantom.Tests.csproj/readme.txt"] = "a folder named like a project file is none"
root23 = tree(T23_EXTRA, drop=(MT + "/M.Tests.csproj",))
done = subprocess.run([sys.executable, "-I", script, "--check-inventory", root23], capture_output=True, text=True, encoding="utf-8")
listed = done.returncode == 0 and done.stdout.split() == [BT, WT]
details = done.stdout + done.stderr
with open(os.path.join(root23, "Project.slnx"), "w", encoding="utf-8") as file:
    file.write(slnx(*T23_SLNX))
done = subprocess.run([sys.executable, "-I", script, "--check-inventory", root23], capture_output=True, text=True, encoding="utf-8")
unlisted = done.returncode == 1 and "unregistered: " + WT in done.stdout
details += done.stdout + done.stderr
os.remove(os.path.join(root23, *BT.split("/"), "Project.Tests.csproj"))
sys.dont_write_bytecode = True   # the kit keeps no __pycache__ (session-guard R8)
spec = importlib.util.spec_from_file_location("test_select", script)
selector = importlib.util.module_from_spec(spec)
spec.loader.exec_module(selector)
found = selector.test_projects(selector.discover(root23, []))
check("T23 the inventory: listed - exit 0, Project.Tests and the nested project only; unlisted - exit 1 naming it; without Project.Tests's file, the nested project alone",
      listed and unlisted and found == [WT], details + " found=" + str(found))

sys.exit(1 if failed else 0)
