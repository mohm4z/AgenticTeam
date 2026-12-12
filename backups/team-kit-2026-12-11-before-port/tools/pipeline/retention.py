"""retention.py [--apply] — the one-month retention (CLAUDE.md «Parallel lanes, one gate»), run by Haiku on Claude's word at
the start of every CR: a merged lane older than one month is deleted — its private worktree and its work folder — and an
unmerged one is kept and listed for the lead. The folders come from common.sh (lane_state.folders): the lanes folder, and
every CR-<n> and sprint-NN folder beside the work folder.

One line per lane and gate: its name, its age in days, merged or not, DELETE or KEEP (with the reason when a rule keeps it).
- A lane with a state (<CR-n>/L<n>/STATE.jsonl holding a line that parses — lane_state.py): its worktree and its work folder
  are the pair its private-git line names, never a pair guessed from a name. Age: since the state's last line. Merged: the
  state holds a merge-in-gate line. The pair is kept, with the reason, when the worktree is not a direct L<n> child of the
  lanes folder, the work folder is not the L<n> folder the state lies in, the two numbers differ, or two states name one
  worktree.
- A worktree no state names (L<n>… or GATE<n>… in the lanes folder): judged by its number — LEGACY_MERGED_LANE,
  LEGACY_MERGED_GATE — and its own age, the time its .git file was last written, else the folder's own; no work folder is
  looked for or deleted for it. A gate has no work folder.
- A work folder with no state is kept.
DELETE = merged and older than KEEP_DAYS days; everything else is KEEP, and a KEEP older than that is listed again at the end.
Without --apply nothing is touched. With it each DELETE goes in this order, its first failure ending that lane and not the
run: the worktree's frontend/project-web/node_modules is removed as a link (a junction to the primary checkout's packages —
never followed); the worktree through «git worktree remove --force» when git knows it, else the folder itself; then the work
folder. No folder that still holds a link is deleted. The regular files under the primary checkout's node_modules (links not
followed) are counted before the first deletion and after the last, and its entries after every lane: a difference stops the
script with exit 3. The last line is the numbers. Exit 0, or 1 when a lane failed.
"""
import datetime, os, re, stat, subprocess, sys
sys.dont_write_bytecode = True   # the shared module is loaded from source: no __pycache__ is left in the kit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # found beside this file, however python was started
import lane_state as state

KEEP_DAYS = 30
# Every lane numbered 224 or below, and every gate numbered 66 or below, was delivered by the change request, before a lane kept a state
# file: each counts as merged.
LEGACY_MERGED_LANE = 224
LEGACY_MERGED_GATE = 66
PACKAGES = os.path.join("frontend", "project-web", "node_modules")
WORKTREE = re.compile(r"^(L|GATE)(\d+)(-.+)?$")
WORK = re.compile(r"^L(\d+)$")
# a sprint folder is kept exactly as a CR folder: sprint-NN, two or three ASCII digits to the name's very end, as the
# kit's bash and C# readers read it
CR = re.compile(r"^(?:CR-\d+$|sprint-[0-9]{2,3}\Z)")


class Failed(Exception):
    """A step of one lane's deletion that did not succeed."""


def key(path):
    return os.path.normcase(os.path.abspath(path))


def is_link(path):
    """A symbolic link or a junction — anything a delete could be led through."""
    try:
        found = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISLNK(found.st_mode) or bool(getattr(found, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def walk(folder):
    """Every entry under the folder, as (path, kind) with kind link, folder or file — a link is named and never entered."""
    for entry in os.scandir(folder):
        if is_link(entry.path): yield entry.path, "link"
        elif entry.is_dir(follow_symlinks=False):
            yield entry.path, "folder"
            yield from walk(entry.path)
        else: yield entry.path, "file"


def files_in(folder):
    return sum(1 for _, kind in walk(folder) if kind == "file") if os.path.isdir(folder) else 0


def delete_tree(folder):
    """The folder and everything in it; refused while it holds a link, so nothing outside it is ever reached."""
    link = next((path for path, kind in walk(folder) if kind == "link"), None)
    if link: raise Failed(f"a link is left inside: {link}")
    for path, kind in sorted(walk(folder), key=lambda found: len(found[0]), reverse=True):
        try:
            if kind == "folder": os.rmdir(path)
            else:
                os.chmod(path, stat.S_IWRITE | stat.S_IREAD)   # git's object files are read-only
                os.remove(path)
        except OSError as error:
            raise Failed(f"{path}: {error}")
    try:
        os.rmdir(folder)
    except OSError as error:
        raise Failed(f"{folder}: {error}")


def age_of(moment, now):
    return now - datetime.datetime.fromtimestamp(moment, datetime.timezone.utc)


def lone(name, path, now):
    """A worktree no state names: merged by its number, its age its own."""
    kind, number = WORKTREE.match(name).group(1, 2)
    made = os.path.join(path, ".git")
    return {"name": name, "worktree": path, "work": None, "why": None,
            "merged": int(number) <= (LEGACY_MERGED_LANE if kind == "L" else LEGACY_MERGED_GATE),
            "age": age_of(os.path.getmtime(made if os.path.isfile(made) else path), now)}


def stated(cr, name, folder, found, lanes, now):
    """A lane with a state: the pair its private-git line names, and why the pair is kept when it is not a valid one."""
    cut = next((line.get("data") for line in reversed(found) if line["stage"] == "private-git"), None)
    worktree = cut.get("worktree") if isinstance(cut, dict) else None
    work = cut.get("work") if isinstance(cut, dict) else None
    why = None
    if not isinstance(worktree, str) or not isinstance(work, str): worktree, why = None, "its state names no worktree and no work folder"
    elif key(work) != key(folder): why = "its state names another work folder"
    elif key(os.path.dirname(worktree)) != key(lanes) or not WORK.match(os.path.basename(worktree)): why = "its state names a worktree that is not an L<n> folder of the lanes folder"
    elif os.path.basename(worktree) != name: why = "its state names another lane's number"
    return {"name": f"{cr}/{name}", "worktree": worktree, "work": folder, "why": why, "merged": state.merged(found),
            "age": now - state.when(found[-1])}


def survey(lanes, root, now):
    """Every unit the retention judges: the stated lanes, the worktrees no state names, the work folders with no state."""
    units = []
    for cr in sorted(name for name in os.listdir(root) if CR.match(name) and os.path.isdir(os.path.join(root, name))):
        for name in sorted(os.listdir(os.path.join(root, cr)), key=lambda text: (len(text), text)):
            folder = os.path.join(root, cr, name)
            if not WORK.match(name) or not os.path.isdir(folder) or is_link(folder): continue
            found = state.lines(folder)
            if found: units.append(stated(cr, name, folder, found, lanes, now))
            else: units.append({"name": f"{cr}/{name}", "worktree": None, "work": folder, "why": "no state: paired with no worktree", "merged": False, "age": age_of(os.path.getmtime(folder), now)})
    claimed = [key(unit["worktree"]) for unit in units if unit["worktree"] and not unit["why"]]
    misnamed = {key(unit["worktree"]) for unit in units if unit["worktree"] and unit["why"]}
    for unit in units:
        if unit["worktree"] and not unit["why"] and claimed.count(key(unit["worktree"])) > 1: unit["why"] = "two states name its worktree"
    for name in sorted(os.listdir(lanes), key=lambda text: (len(text), text)):
        path = os.path.join(lanes, name)
        if not WORKTREE.match(name) or not os.path.isdir(path) or is_link(path) or key(path) in claimed: continue
        units.append(lone(name, path, now))
        if key(path) in misnamed: units[-1]["why"] = "a state that is not its pair names it"
    for unit in units:
        unit["delete"] = unit["merged"] and not unit["why"] and unit["age"] > datetime.timedelta(days=KEEP_DAYS)
    return units


def remove(unit, main, known):
    """One DELETE, in the order the first lines give; raises Failed at its first step that did not succeed."""
    worktree = unit["worktree"]
    if worktree and os.path.isdir(worktree):
        packages = os.path.join(worktree, PACKAGES)
        if is_link(packages):
            try:
                os.rmdir(packages) if os.path.isdir(packages) else os.unlink(packages)   # the link itself, never what it points at
            except OSError as error:
                raise Failed(f"the packages link was not removed: {error}")
        link = next((path for path, kind in walk(worktree) if kind == "link"), None)
        if link: raise Failed(f"a link is left inside: {link}")
        if key(worktree) in known:
            gone = subprocess.run(["git", "-C", main, "worktree", "remove", "--force", worktree], capture_output=True, text=True, encoding="utf-8", errors="replace")
            if gone.returncode != 0 or os.path.exists(worktree): raise Failed(f"git worktree remove: {(gone.stderr or gone.stdout).strip() or 'the folder is still there'}")
        else:
            delete_tree(worktree)
    if unit["work"]: delete_tree(unit["work"])


def main():
    if sys.argv[1:] not in ([], ["--apply"]):
        sys.exit("usage: python retention.py [--apply]")
    apply = sys.argv[1:] == ["--apply"]
    work, lanes, main_tree = state.folders()
    units = survey(lanes, os.path.dirname(os.path.abspath(work)), datetime.datetime.now(datetime.timezone.utc))
    for unit in units:
        print(f"{unit['name']:<24} {unit['age'].days:>5} days  {'merged' if unit['merged'] else 'not merged':<10}  {'DELETE' if unit['delete'] else 'KEEP'}{' — ' + unit['why'] if unit['why'] else ''}")
    old = [unit for unit in units if not unit["delete"] and unit["age"] > datetime.timedelta(days=KEEP_DAYS)]
    if old:
        print("older than a month, not merged — tell the lead:")
        for unit in old: print(f"  {unit['name']}  {unit['age'].days} days{' — ' + unit['why'] if unit['why'] else ''}")
    doomed = [unit for unit in units if unit["delete"]]
    if not apply:
        print(f"would delete {len(doomed)}, keep {len(units) - len(doomed)} — nothing touched (--apply deletes)"); return
    packages = os.path.join(main_tree, PACKAGES)
    entries = lambda: len(os.listdir(packages)) if os.path.isdir(packages) else 0
    before, top = files_in(packages), entries()
    print(f"the primary checkout's node_modules before: {before} files")
    listed = subprocess.run(["git", "-C", main_tree, "worktree", "list", "--porcelain"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    known = {key(row[len("worktree "):]) for row in listed.splitlines() if row.startswith("worktree ")}
    deleted = failed = 0
    for unit in doomed:
        try:
            remove(unit, main_tree, known); deleted += 1; print(f"deleted {unit['name']}")
        except Failed as error:
            failed += 1; print(f"FAILED {unit['name']}: {error}")
        if entries() != top:
            print(f"STOP: the primary checkout's node_modules changed while {unit['name']} was deleted ({top} entries before, {entries()} now)"); sys.exit(3)
    after = files_in(packages)
    print(f"the primary checkout's node_modules after: {after} files")
    if after != before:
        print(f"STOP: the primary checkout's node_modules changed ({before} files before, {after} after)"); sys.exit(3)
    print(f"deleted {deleted}, kept {len(units) - len(doomed)}, failed {failed}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
