# The kit's check of the one-month retention (Lane 225, TSK-29): python -I retention.check.py <path to tools/pipeline>
# retention.py (with lane_state.py and common.sh) is copied into a scratch repository under $PIPELINE_WORK/checks-work/retention/
# and run there: a tool finds its primary checkout from its own place, so no real worktree, work folder or package is read or
# deleted. The scratch holds a primary checkout with three package files, a lanes folder of real git worktrees and plain
# folders — the packages linked into them by a junction (a symbolic link where the system has no junction) — and two CR-<n>
# work folders whose state files are written here with their times moved back, the way lane_state.py writes a line.
# The run without --apply comes first and must leave every folder where it was; then --apply. The last case replaces one
# step by one that removes a package file, to see the script stop with exit 3.
# One line per case, PASS or FAIL; exit 1 when any fails.
import datetime, json, os, shutil, stat, subprocess, sys, time

sys.stdout.reconfigure(encoding="utf-8")
kit = os.path.abspath(sys.argv[1])
work = os.path.join(os.environ.get("PIPELINE_WORK") or sys.exit("PIPELINE_WORK is not set: the checks keep their scratch folders under it"), "checks-work", "retention")
work = os.path.normpath(work)   # one kind of separator: the system's own link command takes no other
main, lanes, root, elsewhere = (os.path.join(work, name) for name in ("main", "lanes", "pipeline", "elsewhere"))
packages = os.path.join(main, "frontend", "project-web", "node_modules")
failed = 0
IDENTITY = {"GIT_AUTHOR_NAME": "kit-check", "GIT_AUTHOR_EMAIL": "kit-check", "GIT_COMMITTER_NAME": "kit-check", "GIT_COMMITTER_EMAIL": "kit-check"}
ENV = {**os.environ, **IDENTITY, "KIT_LANES": lanes, "PIPELINE_WORK": os.path.join(root, "the change request")}


def check(name, ok, detail=""):
    global failed
    print(f"{'PASS' if ok else 'FAIL'} {name}{'' if ok else ' — ' + str(detail)[:900]}")
    failed += 0 if ok else 1


def is_link(path):
    return os.path.islink(path) or bool(getattr(os.lstat(path), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def unlink(path):
    """A link's own removal — a junction is a folder to the system, a symbolic link a file."""
    os.rmdir(path) if os.name == "nt" else os.unlink(path)


def clear(folder):
    """The scratch of a run: its links first, removed as links, then every file (git's are read-only) and folder."""
    for base, names, _ in os.walk(folder):
        for name in [name for name in names if is_link(os.path.join(base, name))]:
            unlink(os.path.join(base, name)); names.remove(name)
    for base, names, files in os.walk(folder, topdown=False):
        for name in files:
            os.chmod(os.path.join(base, name), stat.S_IWRITE | stat.S_IREAD); os.remove(os.path.join(base, name))
        for name in names: os.rmdir(os.path.join(base, name))
    if os.path.isdir(folder): os.rmdir(folder)


def git(*args, given=None):
    ran = subprocess.run(["git", "-C", main, *args], capture_output=True, text=True, encoding="utf-8", env=ENV, input=given)
    if ran.returncode != 0: sys.exit(f"FAIL setup — git {' '.join(args)}: {ran.stderr.strip()}")
    return ran.stdout.strip()


def put(path, text="x\n"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as out: out.write(text)


def link(path, target):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    made = subprocess.run(["cmd", "/c", "mklink", "/J", path, target], capture_output=True, text=True) if os.name == "nt" else None
    if made is None: os.symlink(target, path)
    elif made.returncode != 0: sys.exit(f"FAIL setup — the junction {path} could not be made: {made.stdout} {made.stderr}")


def aged(path, days):
    then = time.time() - days * 86400
    os.utime(path, (then, then))


def worktree(name, days=None, linked=True, real=True):
    """A worktree of the lanes folder: a real git worktree, or a plain folder holding the .git file a worktree has."""
    path = os.path.join(lanes, name)
    if real: git("worktree", "add", "--detach", path, "HEAD")
    else: put(os.path.join(path, ".git"), "gitdir: nowhere\n")
    put(os.path.join(path, "keep.txt"))
    if linked: link(os.path.join(path, "frontend", "project-web", "node_modules"), packages)
    if days is not None: aged(os.path.join(path, ".git"), days)
    return path


def state(cr, name, days, stages, names=None):
    """A lane's work folder with a state: one line per stage, the last written <days> days ago, the private-git line naming the pair."""
    folder = os.path.join(root, cr, name)
    at = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    pair = names or {"worktree": os.path.join(lanes, name).replace(os.sep, "/"), "work": folder.replace(os.sep, "/")}
    put(os.path.join(folder, "SPEC.md"), "a spec\n"); put(os.path.join(folder, "logs", "code-r0.md"), "a report\n")
    put(os.path.join(folder, "STATE.jsonl"), "".join(json.dumps({"at": at, "stage": stage, "round": 0, "data": pair if stage == "private-git" else None}) + "\n" for stage in stages))
    return folder


def tool(*args, env=ENV):
    ran = subprocess.run([sys.executable, "-I", os.path.join(main, "tools", "pipeline", "retention.py"), *args], capture_output=True, text=True, encoding="utf-8", env=env)
    return ran.returncode, ran.stdout.replace("\r", ""), ran.stderr.strip()


def rows(out):
    """The run's lines by unit: name → the words after it."""
    found = {}
    for row in out.splitlines():
        cells = row.split()
        if len(cells) >= 4 and cells[2] == "days" and not row.startswith(" "): found[cells[0]] = " ".join(cells[1:])
    return found


def everything():
    """Every path under the scratch but git's own folder and the kit's copy, links named and not entered."""
    seen = []
    for top in (lanes, root, elsewhere, packages):
        for base, names, files in os.walk(top):
            for name in [name for name in names if is_link(os.path.join(base, name))]:
                names.remove(name); seen.append(os.path.join(base, name) + " (link)")
            seen += [os.path.join(base, name) for name in files]
    return sorted(seen)


def tail(out):
    """A run's last line, or nothing when it printed none."""
    return (out.strip().splitlines() or [""])[-1]


def package_files():
    return sorted(os.path.relpath(os.path.join(base, name), packages) for base, _, files in os.walk(packages) for name in files)


MERGED = ["private-git", "code", "verify", "hunt", "refute", "merge-in-gate"]
UNMERGED = MERGED[:-1]

# ---- the scratch: a primary checkout, its packages, the kit's copy
clear(work)
os.makedirs(os.path.join(main, "tools", "pipeline")); os.makedirs(lanes); os.makedirs(os.path.join(root, "the change request")); os.makedirs(os.path.join(root, "the change request"))
for name in ("common.sh", "lane_state.py", "retention.py"):
    if os.path.exists(os.path.join(kit, name)): shutil.copy(os.path.join(kit, name), os.path.join(main, "tools", "pipeline", name))
for name in ("vitest/index.js", "a.js", "deep/b.js"): put(os.path.join(packages, *name.split("/")), "module.exports = {}\n")
subprocess.run(["git", "init", "-q", main], check=True, env=ENV)
git("update-ref", "HEAD", git("commit-tree", "-m", "base", git("mktree", given="")))   # git's plumbing only: one commit of an empty tree

# ---- the lanes with a state
worktree("L301"); state("the change request", "L301", 31, MERGED)                                    # merged, 31 days: DELETE
worktree("L302"); state("the change request", "L302", 29, MERGED)                                    # merged, 29 days: KEEP
worktree("L303"); state("the change request", "L303", 40, UNMERGED)                                  # not merged, 40 days: KEEP, listed
worktree("L304"); state("the change request", "L304", 31, UNMERGED)                                  # its merge failed — no merge-in-gate line: KEEP
worktree("L305"); state("the change request", "L305", 35, MERGED); put(os.path.join(root, "the change request", "L305", "SPEC.md"))   # the same name in two CR folders, the state naming one
put(os.path.join(elsewhere, "L306", "keep.txt"))
state("the change request", "L306", 35, MERGED, {"worktree": os.path.join(elsewhere, "L306").replace(os.sep, "/"), "work": os.path.join(root, "the change request", "L306").replace(os.sep, "/")})   # a worktree outside the lanes folder
worktree("L308", real=False, linked=False)
state("the change request", "L307", 35, MERGED, {"worktree": os.path.join(lanes, "L308").replace(os.sep, "/"), "work": os.path.join(root, "the change request", "L307").replace(os.sep, "/")})      # another lane's number
worktree("L309"); state("the change request", "L309", 35, MERGED); state("the change request", "L309", 35, MERGED)                                                                          # two states, one worktree
state("the change request", "L311", 35, MERGED, {"worktree": os.path.join(lanes, "L311").replace(os.sep, "/"), "work": os.path.join(root, "the change request", "L311").replace(os.sep, "/")})      # another work folder
state("the change request", "L312", 35, MERGED)                                                      # merged, its worktree already gone: the work folder alone
stray = worktree("L300"); state("the change request", "L300", 35, MERGED); link(os.path.join(stray, "stray"), elsewhere)   # a second link inside: its removal fails
put(os.path.join(root, "the change request", "L313", "STATE.jsonl"), '{"at": "2026-01-01T00:00:00Z", "stage": "merge-in-gate", "rou\n'); aged(os.path.join(root, "the change request", "L313"), 40)   # no line that parses
# ---- the worktrees no state names
worktree("L200", 40, real=False)            # a folder git does not know, numbered 224 or below, 40 days: DELETE, the folder itself
worktree("L201", 10, real=False)            # 10 days: KEEP
worktree("L12-old-name", 40, real=False)    # the old names end with a word
worktree("L230", 40, real=False)            # above 224 with no state: not merged, KEEP, listed
worktree("GATE60", 40)                      # a gate, 66 or below: DELETE through git
worktree("GATE70", 40)                      # above 66: KEEP, listed
put(os.path.join(lanes, "L99-SPEC.md")); put(os.path.join(lanes, "notes", "keep.txt")); aged(os.path.join(lanes, "notes"), 90)   # no worktree: a file, and a folder with another name

held = package_files()
before = everything()
code, out, err = tool()
got = rows(out)
want = {"the change request/L301": "merged DELETE", "the change request/L302": "merged KEEP", "the change request/L303": "not merged KEEP", "the change request/L304": "not merged KEEP", "the change request/L305": "merged DELETE", "the change request/L305": "not merged KEEP",
        "the change request/L306": "merged KEEP", "the change request/L307": "merged KEEP", "the change request/L309": "merged KEEP", "the change request/L309": "merged KEEP", "the change request/L311": "merged KEEP", "the change request/L312": "merged DELETE", "the change request/L300": "merged DELETE",
        "the change request/L313": "not merged KEEP", "L200": "merged DELETE", "L201": "merged KEEP", "L12-old-name": "merged DELETE", "L230": "not merged KEEP", "GATE60": "merged DELETE", "GATE70": "not merged KEEP", "L308": "not merged KEEP"}   # 21 lines: 7 DELETE, 14 KEEP
verdicts = {name: " ".join(text.split()[2:]).split(" —")[0] for name, text in got.items()}
check("N1 one line per lane and gate — name, age in days, merged or not, DELETE or KEEP: a merged lane of 31 days is DELETE and of 29 days KEEP, an unmerged one of 40 days KEEP, and so is a lane of 31 days whose merge failed (no merge-in-gate line); a worktree no state names is judged by its number (224 and 66) and its own age",
      code == 0 and verdicts == want and got.get("the change request/L301", "").startswith("31 days") and got.get("the change request/L302", "").startswith("29 days") and got.get("L200", "").startswith("40 days"), f"exit {code} {err} missing/wrong: { {k: (verdicts.get(k), v) for k, v in want.items() if verdicts.get(k) != v} } extra: {sorted(set(verdicts) - set(want))}")

why = {name: text.split(" — ", 1)[1] if " — " in text else "" for name, text in got.items()}
check("N2 a pair that is not a valid one is KEEP with its reason: a worktree outside the lanes folder, another lane's number (and the worktree it names, kept too), another work folder, two states naming one worktree, a work folder with no state",
      "not an L<n> folder of the lanes folder" in why.get("the change request/L306", "") and "another lane's number" in why.get("the change request/L307", "") and "another work folder" in why.get("the change request/L311", "")
      and "two states" in why.get("the change request/L309", "") and "two states" in why.get("the change request/L309", "") and "no state" in why.get("the change request/L305", "") and "no state" in why.get("the change request/L313", "")
      and "not its pair" in why.get("L308", ""), why)

listed = out.split("older than a month, not merged — tell the lead:", 1)
names = [row.split()[0] for row in listed[1].splitlines() if row.startswith("  ")] if len(listed) == 2 else None
check("N3 every KEEP older than a month is printed again in the closing list «older than a month, not merged — tell the lead», and nothing younger and no DELETE is",
      names is not None and sorted(names) == sorted(["the change request/L303", "the change request/L304", "the change request/L306", "the change request/L307", "the change request/L309", "the change request/L309", "the change request/L311", "the change request/L313", "L230", "GATE70"]), names)

check("N4 without --apply nothing is touched: every file, folder and link of the scratch is where it was, git knows the same worktrees, and the last line says so",
      everything() == before and tail(out).startswith("would delete 7, keep 14") and "L301" in git("worktree", "list"), tail(out))

code, out, err = tool("--apply")
gone = lambda *paths: [path for path in paths if os.path.lexists(path)]
there = lambda *paths: [path for path in paths if not os.path.exists(path)]
left = gone(os.path.join(lanes, "L301"), os.path.join(root, "the change request", "L301"), os.path.join(lanes, "L305"), os.path.join(root, "the change request", "L305"), os.path.join(root, "the change request", "L312"),
            os.path.join(lanes, "L200"), os.path.join(lanes, "L12-old-name"), os.path.join(lanes, "GATE60"))
check("N5 with --apply each DELETE is gone — the worktree and its work folder as one pair, the folder itself where git does not know the worktree, a work folder alone where the worktree was gone already — and git lists none of them",
      not left and not any(name in git("worktree", "list") for name in ("L301", "L305", "GATE60")), f"left: {left}; git: {git('worktree', 'list')}; out: {out[-600:]} {err}")

lost = there(os.path.join(lanes, "L302", "keep.txt"), os.path.join(root, "the change request", "L302", "SPEC.md"), os.path.join(lanes, "L303"), os.path.join(lanes, "L304"), os.path.join(root, "the change request", "L304", "STATE.jsonl"),
             os.path.join(root, "the change request", "L305", "SPEC.md"), os.path.join(elsewhere, "L306", "keep.txt"), os.path.join(root, "the change request", "L306", "SPEC.md"), os.path.join(lanes, "L308", "keep.txt"), os.path.join(root, "the change request", "L307"),
             os.path.join(lanes, "L309", "keep.txt"), os.path.join(root, "the change request", "L309"), os.path.join(root, "the change request", "L309"), os.path.join(root, "the change request", "L311"), os.path.join(root, "the change request", "L313"),
             os.path.join(lanes, "L201"), os.path.join(lanes, "L230"), os.path.join(lanes, "GATE70", "keep.txt"), os.path.join(lanes, "L99-SPEC.md"), os.path.join(lanes, "notes", "keep.txt"))
check("N6 every KEEP is whole: the same name's folder in the other CR folder, the pair with a path outside the two roots (the folder outside too), the lane whose merge failed, the younger ones, and what is no worktree at all", not lost, f"lost: {lost}")

check("N7 the junction is removed as a link, never followed: the primary checkout's node_modules holds every file it held, and both counts are printed and equal",
      package_files() == held and len(held) == 3 and "node_modules before: 3 files" in out and "node_modules after: 3 files" in out, f"{package_files()} / {out[-400:]}")

check("N8 a lane whose removal fails does not stop the next: the worktree with a second link inside is reported FAILED and left whole with its work folder, the link's target untouched, and the lanes after it are deleted; the last line is the numbers — deleted 6, kept 14, failed 1 — and the exit code 1",
      code == 1 and "FAILED the change request/L300: a link is left inside" in out and tail(out) == "deleted 6, kept 14, failed 1" and os.path.isfile(os.path.join(lanes, "L300", "keep.txt"))
      and os.path.exists(os.path.join(root, "the change request", "L300", "STATE.jsonl")) and os.path.exists(os.path.join(elsewhere, "L306", "keep.txt")) and not os.path.lexists(os.path.join(lanes, "L300", "frontend", "project-web", "node_modules")),
      f"exit {code}; last: {tail(out)}; {out[-500:]}")

code, out, err = tool("--apply")
check("N9 run again, nothing merged and old is left but the lane that failed: it fails again, alone, and nothing else changes", code == 1 and tail(out) == "deleted 0, kept 14, failed 1", tail(out))

# ---- a step that damages the primary checkout's packages stops the script with exit 3
unlink(os.path.join(lanes, "L300", "stray")); worktree("L201b", 45, real=False)
probe = ("import os, sys; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1]); sys.argv = ['retention.py', '--apply']; import retention\n"
         "def damage(unit, main, known): os.remove(os.path.join(main, 'frontend', 'project-web', 'node_modules', 'a.js'))\n"
         "retention.remove = damage; retention.main()")
ran = subprocess.run([sys.executable, "-I", "-c", probe, os.path.join(main, "tools", "pipeline")], capture_output=True, text=True, encoding="utf-8", env=ENV)
check("N10 when a deletion changes the primary checkout's node_modules the script stops at once with exit 3 and says so — the lanes after it are not touched",
      ran.returncode == 3 and "STOP: the primary checkout's node_modules changed" in ran.stdout and ran.stdout.count("deleted CR-") + ran.stdout.count("deleted L") <= 1 and os.path.isdir(os.path.join(lanes, "L201b")), f"exit {ran.returncode} {ran.stdout[-400:]} {ran.stderr[-300:]}")

code, out, err = tool("--now")
check("N11 an argument that is not --apply: the usage line, a refusal, nothing run", code != 0 and "usage: python retention.py [--apply]" in err, f"exit {code} {err}")

source = open(os.path.join(kit, "retention.py"), encoding="utf-8").read() if os.path.exists(os.path.join(kit, "retention.py")) else ""
check("N12 the two numbers of the lanes delivered before a state file existed are named constants, 224 and 66, with their sentence beside them",
      "LEGACY_MERGED_LANE = 224" in source and "LEGACY_MERGED_GATE = 66" in source and "delivered by the change request" in source and "shutil.rmtree" not in source, "not in retention.py")

# N13: a sprint-NN work folder is kept exactly as a CR-<n> one — a lane of 40 days, merged, in sprint-01 is deleted with its worktree
os.makedirs(os.path.join(root, "sprint-01")); worktree("L5"); state("sprint-01", "L5", 40, MERGED)
code, out, err = tool("--apply")
check("N13 sprint folders: a merged lane of 40 days in a sprint-01 folder is deleted as one of a CR-<n> folder is — the worktree and its work folder",
      "sprint-01/L5" in out and not os.path.lexists(os.path.join(lanes, "L5")) and not os.path.lexists(os.path.join(root, "sprint-01", "L5")), f"exit {code} {out[-500:]} {err}")

# N14 (verify r3): only the shape sprint-NN, two or three ASCII digits, is a sprint folder — as the kit's bash and C# readers read it; a
# merged lane of 40 days in a folder of another shape is left as it is, and the folder pattern ends at the name's very end
odd = {"sprint-١٢": "L3001", "sprint-1": "L3002", "sprint-0001": "L3003"}
for folder, lane in odd.items():
    worktree(lane); state(folder, lane, 40, MERGED)
code, out, err = tool("--apply")
sys.dont_write_bytecode = True   # the module is read from the kit's source: no __pycache__ is left in the kit (session-guard R8)
sys.path.insert(0, kit)
import retention
check("N14 sprint folder shape: Arabic-Indic digits, one digit and four digits are no sprint folder, and a final line break is no part of the shape",
      all(os.path.isdir(os.path.join(root, folder, lane)) and os.path.isdir(os.path.join(lanes, lane)) for folder, lane in odd.items())
      and not retention.CR.match("sprint-01\n") and retention.CR.match("sprint-01") and retention.CR.match("the change request"),
      f"exit {code}; work folder and worktree left: {[(folder, os.path.isdir(os.path.join(root, folder, lane)), os.path.isdir(os.path.join(lanes, lane))) for folder, lane in odd.items()]}; "
      f"«sprint-01\\n» read as a sprint folder: {bool(retention.CR.match('sprint-01' + chr(10)))}; {tail(out)} {err}")

clear(work)
print("all checks passed" if not failed else f"{failed} check(s) failed")
sys.exit(1 if failed else 0)
