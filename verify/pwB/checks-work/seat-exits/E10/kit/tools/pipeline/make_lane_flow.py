import io, os, re, subprocess, sys
sys.dont_write_bytecode = True   # the shared module is loaded from source: no __pycache__ is left in the kit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # found beside this file, however python was started
import lane_state
# make_lane_flow.py <gate folder> <n> <slug> <what> <rows> — after Mohammad's yes, by Claude: writes <work folder>/L<n>/workflow.js,
# the run of a lane, from the template lane-run.js beside this file with every line marked SET filled (the run's name
# lane-<n>-<slug>, its description «Lane <n>: <what>», the folders). The work folder, the lanes folder and the primary checkout
# come from common.sh's one implementation (lane_state.folders): PIPELINE_WORK or the CR's permanent folder, BAYAN_LANES or
# <primary checkout>/../lanes. The lane's folder must already hold SPEC.md — written, argued and corrected by Claude before
# the yes (CLAUDE.md «The pipeline», the order): without it nothing is written. Azure 1894: that spec must also pass spec_check.py
# beside this file, against the lane's gate (--root <lanes>/<gate>, Azure 2361) — the check runs on every invocation, its whole output in L<n>/logs/spec-check.log with «exit=<code>» as the
# last line, and a non-zero exit refuses the step with that log the only thing written; re-generating an existing lane's
# workflow.js is refused the same way, and a lane started again runs its existing workflow.js and never asks this script.
# How the run is started, and started again: /icode.
# Lane 278: the run's FREE_SEATS — on or postponed, the switch of the free models — is the environment's FREE_SEATS when it is set,
# else seats.sh's default; the filled value decides the whole run, so changing the mode of a lane means filling its run again.
# EH-68: it also writes <work folder>/L<n>/ROWS.md, the tasks the lanes board shows in the lane's «Specs» card — one line per id of
# <rows> (split on commas and spaces, each id once, in the order given): «<id> — <text>», the text the item's title in Azure Boards
# (TSK-35: the register lives there alone), read through `Bayan.Boards show` in the primary checkout — an Azure id, or an old id
# found by its tag — as plain text and cut to 160 characters at a word with «…»; an id with no item, or every id when the tool
# cannot answer (Azure down, no token), is written alone, and the lane goes on. BAYAN_BOARDS, when set, is the command that stands
# for `dotnet run --project <primary>/tools/Bayan.Boards --` (the kit's check sets a stand-in). Read from Azure again on every run:
# the same ids and the same titles give the same bytes.
# Azure 2428: the `specced` line is the last write (lane_state.specced).
# TSK-35 part 2: last, the lane's item in Azure Boards — `Bayan.Boards lane <work folder>/L<n>` (lane_state.boards): made under its
# gate with each row of ROWS.md linked and set Active, or, when it is already there, its state written; while Azure does not answer
# the write waits in the developer's outbox, and a failure of the tool is said on stderr and never stops the lane — but for its own 3,
# Azure refusing the token (Azure 1386, lane_state.stop_when_refused), on the titles' read or on the lane's item: the step fails with exit 3.
if len(sys.argv) != 6:
    sys.exit("usage: python make_lane_flow.py <gate folder, e.g. GATE61> <lane number> <slug> <what> <rows>  (env: PIPELINE_WORK and BAYAN_LANES, both optional)")
gate, n, slug, what, rows = sys.argv[1:6]
TASK_LENGTH = 160   # EH-68 (R7): a task's text in ROWS.md is at most this many characters, the «…» not counted
if not n.isdigit():
    sys.exit(f"lane number must be digits: {n}")
if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
    sys.exit(f"slug must be lower-case words joined by '-': {slug}")
# Azure 2361: the gate is one folder name under the lanes folder, never a path — it is the root the spec's excerpts are read from.
# Checked before the folders are asked for, which make a missing work folder and stop on a missing lanes folder: a wrong name is
# answered with this message alone and leaves nothing behind (lane 907's verify r3). Letters, digits, «-» and «_» only, as argue.sh
# reads it: a dot or a space is no part of a gate's name, since Windows drops a name's trailing dots and spaces and «. » or «...»
# would name the lanes folder itself (lane 907's verify r4) — and a separator, a drive prefix, «.», «..» and a blank text are out too.
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", gate):
    sys.exit("invalid gate name: expected one folder name under the lanes folder")
PIPE = os.path.dirname(os.path.abspath(__file__))
work, lanes, primary = lane_state.folders()   # in the form the agents' tools read: drive letter, forward slashes
if not os.path.isdir(os.path.join(lanes, gate)):
    sys.exit(f"no gate {lanes}/{gate}")
lane = os.path.join(work, f"L{n}")
if not os.path.isfile(os.path.join(lane, "SPEC.md")):
    sys.exit(f"no SPEC.md in {lane.replace(os.sep, '/')}: the spec is written, argued and corrected before the run (CLAUDE.md «The pipeline», the order)")
# Azure 1894, 1895: the spec's shape is checked here, before anything is written, every time — neither an ARGUE file nor an
# earlier log nor a lane's number bypasses it, and re-generating an existing lane's workflow.js is refused the same way. That is
# not a restart: a lane started again runs its existing workflow.js and never asks this script, so no mid-flight lane is stopped
# and no finished stage is repeated. The log is the only thing a refusal leaves behind.
# Azure 2361: checked against the lane's gate (`--root <lanes>/<gate>`), the root the run's check-status uses (lane-run.js).
spec = subprocess.run([sys.executable, "-I", os.path.join(PIPE, "spec_check.py"), "--root", os.path.join(lanes, gate),
                       os.path.join(lane, "SPEC.md")],
                      capture_output=True, text=True, encoding="utf-8", errors="replace")


def spec_log():
    os.makedirs(os.path.join(lane, "logs"), exist_ok=True)
    io.open(os.path.join(lane, "logs", "spec-check.log"), "w", encoding="utf-8", newline="\n").write(
        spec.stdout + spec.stderr + f"exit={spec.returncode}\n")


if spec.returncode != 0:
    spec_log()
    print(spec.stdout + spec.stderr, end="", file=sys.stderr)
    sys.exit(f"the spec does not pass spec_check.py (exit {spec.returncode}): bring {lane.replace(os.sep, '/')}/SPEC.md to the eleven sections of .claude/skills/icode/SPEC_TEMPLATE.md; nothing was written but logs/spec-check.log")
# verify r3 of lane 955: the flow is made for the gate the lane's newest opened line names — a flow for another gate would write the lane's
# item under a gate its item is not under, so it is refused before anything is written
opening_gate = next(((line.get("data") or {}).get("gate") for line in reversed(lane_state.raw_lines(lane)) if line.get("stage") == "opened"), None)
if opening_gate is not None and opening_gate != gate:
    sys.exit(f"{os.path.basename(lane)}: its opening names {opening_gate}, not {gate}: make_lane_flow is run with the lane's own gate; nothing was written")
spec_log()


def js(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def plain(cell):
    """C6 of EH-68: a Task cell as plain text — a code span keeps its content without the backticks, a link «[text](url)» becomes its
    text, and the emphasis markers go (every «*», and a «_» that opens or closes a word, never one inside a name)."""
    out = []
    for part in re.split(r"(`[^`]*`)", cell):
        if len(part) >= 2 and part.startswith("`") and part.endswith("`"):
            out.append(part[1:-1])
        else:
            part = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", part).replace("*", "")
            out.append(re.sub(r"(?<!\w)_+|_+(?!\w)", "", part))
    return " ".join("".join(out).split())


def cut(text):
    """B4 of EH-68: at most TASK_LENGTH characters — past it, cut at the last space at or before TASK_LENGTH (at TASK_LENGTH with
    none), then «…»."""
    if len(text) <= TASK_LENGTH:
        return text
    space = text.rfind(" ", 0, TASK_LENGTH + 1)
    return (text[:space] if space > 0 else text[:TASK_LENGTH]).rstrip() + "…"


SHOW_SECONDS = 300   # TSK-35: `dotnet run` builds the tool first; a show that takes longer is given up and every id written alone


def titles(ids):
    """TSK-35: each id's title in Azure Boards, by `Bayan.Boards show <ids…>` in the primary checkout — one line per id in the order
    given, «<id>\\t<type>\\t<state>\\t<title>», a key with no item the key and three empty columns. Any failure to answer (the tool
    does not start, ends other than 0 or 1, or answers another number of lines) gives no title at all, said on stderr — but Azure refusing
    the token, its reason said, which fails the step (Azure 1386)."""
    if not ids:
        return {}
    try:
        run = subprocess.run(lane_state.boards_command(primary) + ["show", *ids], cwd=primary, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=SHOW_SECONDS)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"rows: Bayan.Boards gave no answer ({type(e).__name__}); every id is written alone", file=sys.stderr)
        return {}
    if run.returncode == lane_state.BOARDS_TOKEN_REFUSED: print(run.stderr.rstrip(), file=sys.stderr)
    lane_state.stop_when_refused("show", run.returncode)
    lines = [line.split("\t") for line in run.stdout.splitlines() if line.count("\t") >= 3]
    if run.returncode not in (0, 1) or len(lines) != len(ids):
        print(f"rows: Bayan.Boards answered exit {run.returncode} with {len(lines)} of {len(ids)} lines; every id is written alone", file=sys.stderr)
        return {}
    return {i: plain("\t".join(cells[3:])) for i, cells in zip(ids, lines) if cells[1]}


def free_seats():
    """Lane 278 (Azure 1227): the run's FREE_SEATS — the environment's when it is present (an empty value included), else seats.sh's
    default, the text between «${FREE_SEATS-» and the next «}» on its declaration, which must be there either way. Anything but on or
    postponed stops the script before a file is written."""
    declared = re.search(r'^FREE_SEATS="\$\{FREE_SEATS-([^}]*)\}"', io.open(os.path.join(PIPE, "seats.sh"), encoding="utf-8").read(), re.M)
    if not declared:
        sys.exit('seats.sh has no FREE_SEATS="${FREE_SEATS-<default>}" declaration: the run cannot be filled')
    value = os.environ["FREE_SEATS"] if "FREE_SEATS" in os.environ else declared.group(1)
    if value not in ("on", "postponed"):
        sys.exit(f"FREE_SEATS is «{value}», neither on nor postponed (seats.sh): nothing is written")
    return value


fill = {
    "  name:": f"  name: {js(f'lane-{n}-{slug}')},",
    "  description:": f"  description: {js(f'Lane {n}: {what}')},",
    "const N =": f"const N = {n}",
    "const WHAT =": f"const WHAT = {js(what)}",
    "const ROWS =": f"const ROWS = {js(rows)}",
    "const WORK =": f"const WORK = {js(work)}",
    "const LANES =": f"const LANES = {js(lanes)}",
    "const GATE_NAME =": f"const GATE_NAME = {js(gate)}",
    "const PIPE =": f"const PIPE = {js(PIPE.replace(os.sep, '/'))}",
    "const FREE_SEATS =": f"const FREE_SEATS = {js(free_seats())}",
}
out, done = [], set()
for line in io.open(os.path.join(PIPE, "lane-run.js"), encoding="utf-8").read().split("\n"):
    key = next((k for k in fill if line.startswith(k) and "// SET" in line), None)
    if key:
        out.append(fill[key]); done.add(key)
    else:
        out.append(line)
missing = set(fill) - done
if missing:
    sys.exit(f"lane-run.js has no SET line for: {', '.join(sorted(missing))}")
target = os.path.join(lane, "workflow.js")
# Mohammad, 2026-11-04: the app's panel titled every run «workflow», so a stage's name carries its lane: «L329 code». 2026-11-13: the
# panel showed the bare stage names again — measured, the prefix is dropped by the app, not by this script: L525's copy holds
# phase('L525 check-status') and its run's journal records "phase":"check-status". So the lane goes at the END of the name, «code [L329]»,
# where no leading-token rule reaches it. Only the filled copy changes: the template's titles stay the stage names the state file and the
# checks read.
text = re.sub(r"\{ title: '([a-z-]+)' \}", rf"{{ title: '\1 [L{n}]' }}", "\n".join(out))
text = re.sub(r"\bphase\('([a-z-]+)'\)", rf"phase('\1 [L{n}]')", text)
io.open(target, "w", encoding="utf-8", newline="\n").write(text)
print("ok", target.replace(os.sep, "/"))

# EH-68 (R7, B3, B4), TSK-35: the lane's tasks, read from Azure Boards again on every run.
ids = list(dict.fromkeys(i for i in re.split(r"[,\s]+", rows) if i))
texts = titles(ids)
lines = [f"{i} — {cut(texts[i])}" if texts.get(i) else i for i in ids]
rows_file = os.path.join(lane, "ROWS.md")
io.open(rows_file, "w", encoding="utf-8", newline="\n").write("".join(line + "\n" for line in lines))
print("rows", rows_file.replace(os.sep, "/"), f"({sum(1 for i in ids if texts.get(i))} of {len(ids)} with their text)", flush=True)

# Azure 2428: the spec is final — the `specced` event, written by the kit's own state write (the lane's item with its rows linked and the spec posted on it).
lane_state.specced(lane, "SPEC.md")
