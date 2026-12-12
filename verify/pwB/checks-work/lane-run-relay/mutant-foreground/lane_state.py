"""lane_state.py <lane folder> done <stage> <round> [<json>]  |  lane_state.py <lane folder> resolved <round> <note>  |  lane_state.py <lane folder> synced <sync id>  |  lane_state.py <lane folder> read
The one reader and writer of <lane folder>/STATE.jsonl, the lane's progress in its permanent folder (CLAUDE.md «The pipeline»,
the order): every stage of the lane's run writes one line when it has succeeded, and a run started again — after the PC was
off, say — goes on from the first stage with no line. Run by the agents of tools/pipeline/lane-run.js; imported by
retention.py (the lines, and whether the lane merged) and by make_lane_flow.py (the kit's folders).

done   appends {"at": <UTC, ISO 8601>, "stage", "round", "data"} and prints «state: <stage> r<round> done». The data is the
       JSON given; left out, it is the stage's own logs/<stage>-r<round>.json when there is one, else the SEAT line of
       logs/<stage>-r<round>.md as {"seat": …} when that log holds one (a seat script's printed output), else null.
       Sent again — the folder's last line already this stage, round and data, its logs not written since — it writes nothing
       and prints «… done (already written)» (Azure 2428, resent()); a merge passes its event lines over.
       Refused with exit 2, nothing written: a stage that is not one of STAGES or is «report» (it writes no line); a round
       that is not 0–4 recorded, or not one the stage runs in (private-git and code: 0; fix: 1–4); data that is not JSON; no
       logs/<stage>-r<round>.md (the log first, the state second); a refute (row 3238) that, beside a logs/verify-r<round>.json
       holding a verdict, does not give one item of source «verify» for each blocking discrepancy by its 1-based «index», its «items» a list, each item a
       whole decision (refuted and inScope true or false; a verifier item standing is no «note»), with a «standing» that is its items'; and a merge-in-gate that is not proved — its log
       logs/merge-in-gate-r<round>.md must hold port_locked.sh's «exit=0», and logs/verify-port-r<round>.log the summary of
       verify_port.py with no added line missing, no «MISSING file» and no file that «should be deleted but exists» — so
       the line means «merged» and nothing weaker. verify_port.py's count of removed lines «still present» does not refuse
       the line: it counts a removed line whenever the same text still stands elsewhere in the file (a brace, say — measured
       on CR-134's own merge, fully applied: 69 of 2829, 32 of them a lone brace), so it is Claude's to read, in the log.
resolved  (LL249, 2026-10-16) records a merge-in-gate Claude resolved by hand after port_locked.sh stopped on a conflict: its
       port log logs/merge-in-gate-r<round>.md must exist (the conflict, kept as it was), and <note> — a file under the lane's
       logs/ — must say «resolved by hand» and hold verify_port.py's «summary:» line; the line it writes is a merge-in-gate line
       whose data is {"resolved": "by hand", "note": <the note's name>}, so the board and retention read the lane as merged
       while the state file still tells it apart from a clean merge. Refused with exit 2 otherwise, nothing written.
read   prints one JSON object: {"next", "round", "fixRounds", "last": {<stage>: {"round", "data"}}, "missing": [<log>…]}.
       next and round follow the run's flow, not the list's order: private-git and code once, in round 0; the checks of
       round 0 after code; fix number k and the checks after it in round k. A check whose data holds a true or false
       «standing» ends its round (the refute; the verify of a small run; the hunt when the seat's last resort hunted): false →
       merge-in-gate; true → fix in round fixRounds + 1 while fixRounds < 2, else report. After a merge-in-gate line →
       report. last is each stage's latest line; missing the logs/<stage>-r<round>.md of a written line that is not there.
read --brief (Azure 2419) prints the same object with only the verify's and the refute's data cut to what lane-run.js reads of them
       (verdict, standing, each discrepancy's severity; each refute item's title and verdict.refuted and .inScope — and, row 3238, a
       verifier item's source, index and verdict.severity, the severity cut to 40 bytes as relayed), for a job to relay; over 3,600
       bytes the refute items' titles are cut to 40 bytes as relayed (row 3238, fix r2, r3: a four-byte character counts four), and still
       over it prints a sentence on stderr and exits 3, never a cut line.
keys verify <round> (lane 958) prints one line for a job to relay: «verify-keys=» and the compact JSON of what the run reads of
       logs/verify-r<round>.json (lane, claimsChecked, verdict, standing, each discrepancy's severity, the missing items as a count),
       «verify-keys=none» when the file is no JSON object, «verify-keys={}» when its missingFromReport is not a list of texts,
       «verify-keys=over <n> bytes» when the line would pass 2,800 bytes; exit 0 in each. With --counts (rows 2559, 2569), keys verify
       and read --brief give the verify's severities as «severities»: {"blocking": b, "minor": m, "note": n} in place of the list, so the
       line grows only by its counts' digits; a discrepancy that is no dict or whose severity is none of the three, or discrepancies that
       are no list, give «verify-keys={}» and a brief verify data of {}. Without the flag both print what they printed before. seat <verify|hunt> <round> prints
       «<seat>-seat=» and the last SEAT line of the seat's log, its details cut so the line holds 600 bytes at most, or «none».
A line that does not parse — a write the PC cut off — is no line: its stage is run again.
synced (Azure 1429, written only by main_sync.sh) appends {"at", "stage": "synced", "round": 0, "data": {"sync": <the sync's id>}}
       after the main-branch sync brought the lane's worktree and its baseline up to origin/main: in read, every verify, hunt,
       refute and merge-in-gate line written before the last synced line no longer counts — a lane whose code was done goes on
       from verify in its current round, and runs verify, hunt and refute again before merge-in-gate — while the code and fix
       lines still count (the fix-round count is unchanged). A synced line is in neither last nor missing; it has no log.
       Refused with exit 2, nothing written, when the id is empty.
Azure 2428 (lane 955): seven event lines beside the stage lines, outside the run's flow as synced is — `read`, `flow` and STAGES never see
them — each written once and followed by the kit's write of the lane's item (event(); an equal line is not written twice, a `started` not twice in a
row): opened GATE<g> <title> <rows> [--from CR-<k>/L<n>] [--backfill] (the number taken: the folder, ROWS.md, the line, then `Bayan.Boards
lane`; exit 0 keeps the line; on any other a backfill's line is taken back and a carry's kept for `flush` (A3), exit 1, the token refused 3;
--from and --backfill are never given together; refused with exit 2 for a folder already opened,
or, without --backfill, whose STATE.jsonl holds any text, a line cut off included), started <stage> <round> (main_sync.sh wait), stopped <stage> <round> <why file under logs/>, reported <report file>,
carried <L<m> | CR-<k>/L<m>> (refused until the destination folder holds its opened line) and dropped <why file>; specced is written by
make_lane_flow.py through event().
Azure 2459 (lane 977): a lane is opened by `<CR work folder> open GATE<g> <title> <rows> [--from CR-<k>/L<m>]` (open_lane): `Bayan.Boards open` claims the rows
for the token's owner (exit 4: one is another developer's, nothing made), warns about areas, makes the lane's item and numbers it by its own id; this
makes `<work>/L<id>`, ROWS.md and the opened line, writes the item (`Bayan.Boards lane`) and prints `opened L<id>` last. `opened` stays only for a
backfill of an old lane (a folder holding a stage line; a number Bayan.Boards takes for an item's id, KitTree.FirstItemNumber, it refuses) and for a
carry that keeps its number (--from of the same L<n>) — and, by the coordinator's ruling of 2026-12-02, for a number taken by hand before 977
landed (taken_by_hand: at most LAST_HAND_NUMBER, its folder holding SPEC.md or CLAIM.md): a plain opened, its rows claimed first by `Bayan.Boards
claim` (4: one is another developer's; 3: the token; 1: any other failure — nothing written on any of them).
Azure 1429 (A1): a stage the run admitted (main_sync.sh wait) left logs/<stage>-r<round>.stage.running; done and resolved
remove that marker once their line is written — the stage has ended.
TSK-35 part 2: after done and resolved have written their line, the lane goes to Azure Boards — `Bayan.Boards lane <lane folder>`
(boards), run in the primary checkout: its item made with its rows linked and Active, or its state written; while Azure does not
answer the write waits in the developer's outbox. Whatever the tool prints goes to stderr, after the «state: …» line, and its
failure never fails the stage: the exit stays the line's — but for the tool's own 3, Azure refusing the token (Azure 1386, Mohammad
2026-11-05), which fails the step with exit 3, the line already written. BAYAN_BOARDS, when set, is the command that stands for the tool —
the kit's checks set a stand-in; make_lane_flow.py runs the tool the same way (boards_command).
"""
import datetime, io, json, os, re, shlex, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
FILE = "STATE.jsonl"
STAGES = ["private-git", "code", "verify", "hunt", "refute", "fix", "merge-in-gate", "report"]   # lane-run.js's phases, in its order
CHECKS = ["verify", "hunt", "refute"]
SYNCED = "synced"   # Azure 1429: main_sync.sh's line — not a stage of the run
EVENTS = ["opened", "specced", "started", "stopped", "reported", "carried", "dropped"]   # Azure 2428: lines outside the run's flow, as SYNCED is — the item's notes
# verify r4 of lane 977: each ends at «\Z», never «$», which `match` lets a value ending in a line feed through
GATE = re.compile(r"^GATE[1-9][0-9]{0,8}\Z")
FROM = re.compile(r"^CR-[1-9][0-9]{0,5}/L[1-9][0-9]{0,5}\Z")
CARRY = re.compile(r"^(CR-[1-9][0-9]{0,5}/)?L[1-9][0-9]{0,5}\Z")
VOIDED = CHECKS + ["merge-in-gate"]   # the lines a later synced line voids
MAX_FIXES = 2   # the run's cap of fix rounds (row 3238, Mohammad 2026-12-06; 4 from row 1995): flow() goes to report after it
RECORDED_ROUNDS = 4   # the most fix rounds a STATE.jsonl holds: lanes filled before row 3238 ran up to 4
ROUNDS = {"private-git": [0], "code": [0], "fix": list(range(1, RECORDED_ROUNDS + 1))}   # every other stage: 0 … RECORDED_ROUNDS
AT = "%Y-%m-%dT%H:%M:%SZ"
NOTHING_LOST = re.compile(r"^summary: added lines missing 0/\d+, removed lines still present \d+/\d+$")   # verify_port.py's last line
BOARDS_SECONDS = 300   # TSK-35: `dotnet run` builds the tool first; a run that takes longer is given up and the stage goes on
BOARDS_TOKEN_REFUSED = 3   # Azure 1386: Bayan.Boards' exit when Azure refused the token
BOARDS_ROW_HELD = 4   # Azure 2459: Bayan.Boards open's exit when a row is another developer's — nothing claimed or made
LANE_WORK_FOLDER = re.compile(r"^(CR-[1-9][0-9]{0,5}|sprint-[0-9]{2,3})\Z")   # Azure 3221: a change request's folder or a sprint's
NEW_NUMBER = "a new lane is opened with «open», which numbers it by its Azure item: nothing written"
# The coordinator's ruling of 2026-12-02 (Mohammad's standing word of 2026-12-01): the last lane number taken by hand before lane 977 landed (CR-162's
# work folder, 2026-12-02), and the files that show a folder was a lane's before it — so a number at most this one opens under itself, and no new one
LAST_HAND_NUMBER = 1015
HAND_FILES = ("SPEC.md", "CLAIM.md")


def stop(text):
    print(text, file=sys.stderr); sys.exit(2)


def when(line):
    """The time a line was written, or None when its «at» is no such time."""
    try:
        return datetime.datetime.strptime(line.get("at"), AT).replace(tzinfo=datetime.timezone.utc)
    except (TypeError, ValueError):
        return None


def runs_in(stage, rnd):
    """Whether a round given as text is one the stage runs in: ASCII digits only (str.isdigit() also takes «²», which int() refuses), in ROUNDS.
    Compared as text without its leading zeros, so «02» is round 2 and no length of digits reaches int(), which refuses over 4,300 (fix r4)."""
    return rnd.isascii() and rnd.isdigit() and plain_round(rnd) in {str(r) for r in ROUNDS.get(stage, range(RECORDED_ROUNDS + 1))}


def plain_round(rnd):
    """The round's digits without their leading zeros: «02» and 4,999 zeros then «2» are «2», short enough for int() (fix r5, verify r4)."""
    return rnd.lstrip("0") or "0"


def log_of(folder, stage, rnd, ending="md"):
    return os.path.join(folder, "logs", f"{stage}-r{rnd}.{ending}")


def text_of(path):
    return io.open(path, encoding="utf-8", errors="replace").read() if os.path.isfile(path) else None


def lines(folder):
    """Every line of the folder's STATE.jsonl that parses and names a stage, a round and a time, in the file's order."""
    found = []
    # a line ends at a line feed only: splitlines() would also end one at U+2028 or U+2029 inside a written text and lose it (lane 958, fix r3)
    for raw in (text_of(os.path.join(folder, FILE)) or "").split("\n"):
        try:
            line = json.loads(raw)
        except ValueError:
            continue
        if isinstance(line, dict) and line.get("stage") in STAGES[:-1] + [SYNCED] and type(line.get("round")) is int and 0 <= line["round"] <= RECORDED_ROUNDS and when(line):
            found.append(line)
    return found


def counted(found):
    """The lines read goes by: no synced line, and none of VOIDED written before the last synced line (Azure 1429)."""
    last = max((i for i, line in enumerate(found) if line["stage"] == SYNCED), default=-1)
    return [line for i, line in enumerate(found) if line["stage"] != SYNCED and not (i < last and line["stage"] in VOIDED)]


def merged(found):
    return any(line["stage"] == "merge-in-gate" for line in found)


def flow(found):
    """Where the run goes next, the round of that stage and the fixes made — the rules are this file's first lines."""
    def latest(stage, rnd):
        return next((line for line in reversed(found) if line["stage"] == stage and line["round"] == rnd), None)

    fixes = len({line["round"] for line in found if line["stage"] == "fix"})
    if latest("code", 0) is None: return ("private-git" if latest("private-git", 0) is None else "code"), 0, fixes
    if merged(found): return "report", fixes, fixes
    standing = None
    for check in CHECKS:
        line = latest(check, fixes)
        if line is None: return check, fixes, fixes
        if isinstance(line.get("data"), dict) and isinstance(line["data"].get("standing"), bool):
            standing = line["data"]["standing"]; break
    if standing is None: return CHECKS[-1], fixes, fixes   # the round's last check stored no «standing»: it is run again
    if not standing: return "merge-in-gate", fixes, fixes
    if fixes < MAX_FIXES: return "fix", fixes + 1, fixes
    return "report", fixes, fixes


def read(folder):
    found = counted(lines(folder))
    nxt, rnd, fixes = flow(found)
    last, missing = {}, []
    for line in found:
        last[line["stage"]] = {"round": line["round"], "data": line.get("data")}
        log = f"logs/{line['stage']}-r{line['round']}.md"
        if log not in missing and not os.path.isfile(os.path.join(folder, log)): missing.append(log)
    return {"next": nxt, "round": rnd, "fixRounds": fixes, "last": last, "missing": missing}


BRIEF_BYTES = 3600   # Azure 2419: what a job may be given to relay; lane 883's whole state was 10,747 bytes, its brief about 1,500. Lane 958: 3,600, so the status job's three lines stay under RELAY_BYTES
RELAY_BYTES = 3800   # lane 958: what one printed output of a relaying job may hold; the PostToolUse hook replaces any over 4,096 (context-mode 2.2.1, hook.mjs:2); run_wait.sh's is the same number
KEYS_BYTES = 2800    # lane 958: the verify-keys line, beside the proof line (its seat cut to SEAT_BYTES) in one output: 2,800 + 600 + the proof's fixed words stay under RELAY_BYTES
SEAT_BYTES = 600     # lane 958: a SEAT line as the run is given it
BRIEF_TITLE = 200   # row 3238: a refute item's title as the run is given it, in characters
BRIEF_SHORT_TITLE = 40   # row 3238 (fix r2, r3): that title when the brief passes BRIEF_BYTES, in bytes as relayed — the cap counts bytes, never characters
BRIEF_SEVERITY = 40   # row 3238 (fix r3): a refute item's severity as the run is given it, in bytes as relayed
SEAT_PART = re.compile(r"^(\w+)=(answered|silent|not-asked|changed)\((.*)\)$", re.S)   # one hunter's «name=state(detail)» in a hunt SEAT line
SEAT_SPLIT = re.compile(r" ; (?=\w+=(?:answered|silent|not-asked|changed)\()")   # « ; » before a seat's name only: a detail may hold « ; » (fix r3)
HUNT_HEAD = re.compile(r"^(SEAT hunt answered=\d+ asked=\d+ :: )(.*)$", re.S)
# the verify line as lane-run.js reads it: a changed seat by its head alone, else one seat whose detail runs to the line's last «)»
VERIFY_CHANGED = re.compile(r"^(SEAT verify answered=\d+ asked=\d+ :: sol=changed\()(.*?)\)?$", re.S)
VERIFY_SEATED = re.compile(r"^(SEAT verify answered=[01] asked=[01] :: sol=(?:answered|silent|not-asked)\()(.*)\)$", re.S)
JS_BREAKS = re.compile("[\r  ]")   # what JavaScript's «.» never matches beside «\n»: the run reads a relayed seat with it (fix r5)
SEAT_SOURCES = {"verify": "verify-sol-r{}.log", "hunt": "hunt-r{}.md"}   # the log whose last SEAT line the proof or the hunt job prints


def verify_cut(data):
    """A verify's data cut to what the run reads of it: verdict, standing, each discrepancy's severity (Azure 2419)."""
    kept = {key: data[key] for key in ("verdict", "standing") if key in data}
    if isinstance(data.get("discrepancies"), list):
        kept["discrepancies"] = [{"severity": d["severity"]} for d in data["discrepancies"] if isinstance(d, dict) and "severity" in d]
    return kept


SEVERITIES = ("blocking", "minor", "note")   # the verdict's three severities, as lane-run.js's VERDICT schema names them


def severities_of(discrepancies):
    """How many discrepancies carry each severity, or None when an item is no dict or its severity is none of the three (row 2559)."""
    if not all(isinstance(d, dict) and d.get("severity") in SEVERITIES for d in discrepancies): return None
    return {severity: sum(1 for d in discrepancies if d["severity"] == severity) for severity in SEVERITIES}


def verify_counts(data):
    """verify_cut's verdict and standing, then the severities counted (row 2559: a line whose size does not grow with the list); {} when the
    discrepancies are no list or severities_of refuses one of them — the run reads {} as keys that are not its shape."""
    counted = severities_of(data["discrepancies"]) if isinstance(data.get("discrepancies"), list) else None
    if counted is None: return {}
    return {**{key: value for key, value in verify_cut(data).items() if key != "discrepancies"}, "severities": counted}


def brief(state, counts=False, short=False):
    """read's object with the verify's and the refute's data cut to what the run reads of them (Azure 2419), and the hunt's seat as short_seat
    gives it (fix r3: a seat's detail is a provider's error text, of any length); data that is no dict stays. counts: the verify's data
    as verify_counts gives it (row 2559). short: each refute item's title cut to BRIEF_SHORT_TITLE bytes as relayed (row 3238, fix r2, r3)."""
    cut = {stage: dict(entry) for stage, entry in state["last"].items()}
    verify = cut.get("verify", {}).get("data")
    if isinstance(verify, dict):
        cut["verify"]["data"] = verify_counts(verify) if counts else verify_cut(verify)
    hunt = cut.get("hunt", {}).get("data")
    if isinstance(hunt, dict) and isinstance(hunt.get("seat"), str):
        cut["hunt"]["data"] = {**hunt, "seat": short_seat(hunt["seat"])}
    refute = cut.get("refute", {}).get("data")
    if isinstance(refute, dict):
        kept = {"standing": refute["standing"]} if "standing" in refute else {}
        if isinstance(refute.get("items"), list):
            kept["items"] = [item_brief(item, short) for item in refute["items"]]
        cut["refute"]["data"] = kept
    return {**state, "last": cut}


def item_brief(item, short=False):
    """One refute item as the run reads it: its title and whether it was refuted and is in scope — and, row 3238, an item of source «verify»
    keeps its source, index and severity (the run checks them on a start again); any other shape becomes null, in place."""
    if not isinstance(item, dict) or not isinstance(item.get("verdict"), dict): return None
    title, verdict = item.get("title"), item["verdict"]
    title = (relayed_cut(title[:BRIEF_TITLE], BRIEF_SHORT_TITLE) if short else title[:BRIEF_TITLE]) if isinstance(title, str) else ""
    kept = {"title": title, "verdict": {"refuted": verdict.get("refuted"), "inScope": verdict.get("inScope")}}
    if item.get("source") != "verify": return kept
    kept["source"] = "verify"
    if isinstance(verdict.get("severity"), str): kept["verdict"]["severity"] = relayed_cut(verdict["severity"], BRIEF_SEVERITY)
    if type(item.get("index")) in (int, float): kept["index"] = item["index"]
    return kept


VERDICTS = ("matches", "matches-with-minor-gaps", "does-not-match")   # the verdict's three values, as lane-run.js's VERDICT schema names them


def whole_index(n):
    """An integral JSON number as an int (1 and 1.0 alike), else None — never a bool, a text or a fraction."""
    if type(n) is int: return n
    return int(n) if type(n) is float and n.is_integer() else None


def refute_fault(folder, rnd, data):
    """Row 3238 (R8, A7, A10, A12): why a refute line of round rnd may not be written, or None. Beside a logs/verify-r<rnd>.json holding a
    verdict, the refute gives one item of source «verify» per blocking discrepancy — its 1-based position, every severity counted — first;
    then every item is a whole decision and no verifier item stands as a note; then its «standing» is the boolean its items give. No such
    verify file: nothing is checked, as before."""
    text = text_of(log_of(folder, "verify", rnd, "json"))
    try: verdict = json.loads(text) if text is not None else None
    except ValueError: return None
    if not isinstance(verdict, dict) or verdict.get("verdict") not in VERDICTS or not isinstance(verdict.get("discrepancies"), list): return None
    expected = [i + 1 for i, d in enumerate(verdict["discrepancies"]) if isinstance(d, dict) and d.get("severity") == "blocking"]
    items = data.get("items") if isinstance(data, dict) and isinstance(data.get("items"), list) else []
    given = [item.get("index") for item in items if isinstance(item, dict) and item.get("source") == "verify"]
    indexes = [whole_index(n) for n in given]
    got = sorted(indexes) if None not in indexes else given
    if None in indexes or got != expected:
        return f"refute r{rnd} does not judge every blocking item of the verifier: expected {expected} got {got}"
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        return f"refute r{rnd} is no whole decision: its «items» is not a list"
    if not all(isinstance(item, dict) and isinstance(item.get("verdict"), dict) and type(item["verdict"].get("refuted")) is bool
               and type(item["verdict"].get("inScope")) is bool for item in items):
        return f"refute r{rnd} is no whole decision: an item's verdict is no object, or its «refuted» or «inScope» is not true or false"
    if any(item.get("source") == "verify" and item["verdict"].get("severity") == "note" and item["verdict"]["refuted"] is False for item in items):
        return f"refute r{rnd} leaves a verifier item standing as a note: a paper item is refuted with severity «note»"
    stands = any(item["verdict"]["refuted"] is False and (item.get("source") == "verify" or item["verdict"]["inScope"] is True) for item in items)
    standing = data.get("standing") if isinstance(data, dict) else None
    if type(standing) is not bool or standing != stands:
        return f"refute r{rnd}'s «standing» ({json.dumps(standing)}) is not its items' ({json.dumps(stands)})"
    return None


def relayed(text):
    """A JSON text as the job relays it: a lone surrogate (an escape such as \\ud800, which json.loads keeps) is written back as that same
    escape, so the text encodes as UTF-8 and parses to the same value, never a crash (fix r3)."""
    return text.encode("utf-8", "backslashreplace").decode("utf-8")


def relayed_cut(text, size):
    """The text's first characters whose JSON form, as the job relays it, takes at most size bytes — the caps count bytes, so a four-byte
    character, a control character JSON writes as six and a lone surrogate relayed as six each count what they take (row 3238, fix r3)."""
    used = 0
    for end, char in enumerate(text):
        used += len(relayed(json.dumps(char, ensure_ascii=False)[1:-1]).encode("utf-8"))
        if used > size: return text[:end]
    return text


def print_brief(folder, counts=False):
    state = read(folder)
    for short in (False, True):
        # row 3238 (fix r2, r3): many refute items with long titles pass the cap — their titles are cut to bytes, the decisions never
        text = relayed(json.dumps(brief(state, counts, short), ensure_ascii=False))
        # the cap is on the bytes the job relays, print's line end included (os.linesep: CR LF on Windows), so 3,600 is never 6,002
        size = len(text.encode("utf-8")) + len(os.linesep)
        if size <= BRIEF_BYTES: break
    if size > BRIEF_BYTES: print(f"the brief state is {size} bytes, over 3,600: the run is not given it", file=sys.stderr); sys.exit(3)
    print(text)


def verify_keys(folder, rnd, counts=False):
    """What the run reads of logs/verify-r<rnd>.json: verify_cut, lane, claimsChecked and the missing items as a count; None when the file is no JSON object.
    A missingFromReport that is not a list of texts gives {} — the run reads it as keys that are not its shape (A13). counts: verify_counts
    in place of verify_cut, and {} at once when it gives {} (row 2559)."""
    text = text_of(log_of(folder, "verify", rnd, "json"))
    try: data = json.loads(text) if text is not None else None
    except ValueError: data = None
    if not isinstance(data, dict): return None
    missing = data.get("missingFromReport")
    if not isinstance(missing, list) or not all(isinstance(item, str) for item in missing): return {}
    verdict = verify_counts(data) if counts else verify_cut(data)
    if counts and not verdict: return {}
    return {**{key: data[key] for key in ("lane", "claimsChecked") if key in data}, **verdict, "missingFromReport": len(missing)}


def print_keys(folder, rnd, counts=False):
    """One line: verify-keys=<compact JSON>, verify-keys=none, or verify-keys=over <n> bytes — never a cut line (the cap counts print's line end)."""
    keys = verify_keys(folder, rnd, counts)
    if keys is None: print("verify-keys=none"); return
    text = "verify-keys=" + relayed(json.dumps(keys, ensure_ascii=False, separators=(",", ":")))
    size = len(text.encode("utf-8")) + len(os.linesep)
    print(text if size <= KEYS_BYTES else f"verify-keys=over {size} bytes")


def cut_bytes(text, size):
    """The text's first bytes, at most size of them in UTF-8, cut at a character boundary."""
    return text.encode("utf-8")[:max(size, 0)].decode("utf-8", "ignore")


def short_seat(line, limit=SEAT_BYTES):
    """A SEAT line the run is given: whole when it fits, else each seat's detail cut at a character boundary, its state and «(» … «)» kept.
    The class the run reads is decided on the raw line first. A verify line is read as one seat (changed, answered, silent, refused,
    not-asked); one that is malformed becomes «SEAT verify malformed». A hunt line is read by its head (lane-run.js's everySilent and
    asked=0, the hunt job's grep), so its detail is split only before a seat's name, and one that does not split into seats keeps its start,
    cut to the limit with «…» — never «malformed», which the run would read as no silence (fix r3)."""
    verify = line.startswith("SEAT verify ")
    # fix r5 (verify r4): the run's regular expressions stop at CR, U+2028 and U+2029 — a verify line holding one is malformed at any length,
    # never relayed whole or shortened past it into an answered start; a hunt line is cut before it, its head kept
    broken = JS_BREAKS.search(line)
    if broken: line = "SEAT verify malformed" if verify else line[:broken.start()] + "…"
    if len(line.encode("utf-8")) <= limit: return line
    unread = "SEAT verify malformed" if verify else cut_bytes(line, limit - len("…".encode("utf-8"))) + "…"
    if verify:
        found = VERIFY_CHANGED.match(line) or VERIFY_SEATED.match(line)
        if not found: return unread
        prefix, shown, details = "", [found.group(1)], [found.group(2)]
    else:
        head = HUNT_HEAD.match(line)
        matched = [SEAT_PART.match(part) for part in SEAT_SPLIT.split(head.group(2))] if head else [None]
        if not all(matched): return unread
        prefix, shown, details = head.group(1), [f"{m.group(1)}={m.group(2)}(" for m in matched], [m.group(3) for m in matched]
    room = limit - len(prefix.encode("utf-8")) - len(" ; ") * (len(shown) - 1) - sum(len(s.encode("utf-8")) + len("…)".encode("utf-8")) for s in shown)
    if room < 0: return unread
    share = room // len(shown)
    return prefix + " ; ".join(f"{s}{cut_bytes(detail, share)}…)" for s, detail in zip(shown, details))


def print_seat(folder, seat, rnd):
    """One line: <seat>-seat=<the last SEAT line of the round's seat log, short_seat> or <seat>-seat=none; the log is the one the seat's job ran."""
    path = os.path.join(folder, "logs", SEAT_SOURCES[seat].format(rnd))
    # read with no newline translation (fix r5): text_of's universal newlines would end a line at a bare CR and relay its valid start
    text = io.open(path, encoding="utf-8", errors="replace", newline="").read() if os.path.isfile(path) else None
    # the raw line, only its line end dropped: the run reads the line the log holds, so a trailing space stays and keeps its class; a line
    # ends at a line feed only — splitlines() also ends one at U+2028 or U+0085 and would relay a malformed line's valid start (fix r4)
    found = [row[:-1] if row.endswith("\r") else row for row in (text or "").split("\n") if row.startswith(f"SEAT {seat} ")]
    print(f"{seat}-seat={short_seat(found[-1])}" if found else f"{seat}-seat=none")


def answer_of(folder, stage, rnd, given):
    """A done line's data: the JSON given, else the stage's JSON log, else its log's SEAT line, else nothing."""
    text, source = (given, "the data given") if given is not None else (text_of(log_of(folder, stage, rnd, "json")), f"logs/{stage}-r{rnd}.json")
    if text is not None:
        try:
            return json.loads(text)
        except ValueError as error:
            stop(f"{source} is not JSON ({error}): nothing written")
    seat = [row for row in (text_of(log_of(folder, stage, rnd)) or "").splitlines() if row.startswith("SEAT ")]
    return {"seat": seat[-1].rstrip()} if seat else None


def unproved_merge(folder, rnd):
    """Why a merge-in-gate line may not be written, or None: port_locked.sh's exit=0, and verify_port.py's summary with nothing lost."""
    port = [row.rstrip() for row in (text_of(log_of(folder, "merge-in-gate", rnd)) or "").splitlines()]
    if "exit=0" not in port: return f"logs/merge-in-gate-r{rnd}.md holds no «exit=0» line of port_locked.sh"
    check = text_of(os.path.join(folder, "logs", f"verify-port-r{rnd}.log"))
    if check is None: return f"no logs/verify-port-r{rnd}.log — verify_port.py did not run"
    rows = [row.rstrip() for row in check.splitlines()]
    if not any(NOTHING_LOST.match(row) for row in rows) or any("MISSING file" in row or "should be deleted but exists" in row for row in rows):
        return f"logs/verify-port-r{rnd}.log does not say that every added line is in the gate (verify_port.py)"
    return None


def done(folder, stage, rnd, given):
    if stage not in STAGES[:-1]: stop(f"«{stage}» is not a stage that writes a line ({', '.join(STAGES[:-1])}): nothing written")
    if not runs_in(stage, rnd): stop(f"round «{rnd}» is not one {stage} runs in (0–{RECORDED_ROUNDS}; private-git and code 0; fix 1–{RECORDED_ROUNDS}): nothing written")
    rnd = int(rnd)
    data = answer_of(folder, stage, rnd, given)
    if not os.path.isfile(log_of(folder, stage, rnd)): stop(f"no logs/{stage}-r{rnd}.md in {folder} — the log first, the state second: nothing written")
    if stage == "merge-in-gate":
        why = unproved_merge(folder, rnd)
        if why: stop(f"merge-in-gate is not proved — {why}: nothing written")
    if stage == "refute":
        why = refute_fault(folder, rnd, data)
        if why: stop(f"{why}: nothing written")
    if resent(folder, stage, rnd, data):
        unmark(folder, stage, rnd)
        print(f"state: {stage} r{rnd} done (already written)", flush=True)
    else:
        append(folder, stage, rnd, data)
        print(f"state: {stage} r{rnd} done", flush=True)
    boards("lane", os.path.abspath(folder))


def resent(folder, stage, rnd, data):
    """Azure 2428 (AC2): a stage's line sent again — the same command replayed — writes no second line, so the lane's item gets nothing new.
    A merge: the folder's last run line is that merge-in-gate round and data; the event lines after it (a report, a stop) do not hide it
    (verify r2 of lane 955), a synced line does — it voids the merge, so the merge after it is new. Any other stage (verify r4 of lane 955,
    item 10): the folder's last line, of any kind, is that stage, round and data, and neither of the stage's logs (logs/<stage>-r<round>.md,
    .json) was written after it. That is what tells a replay from a second writer of the same check — Sol's verify line, then the Sonnet
    verifier's: each writer writes its own log first, the log first and the state second, so a second writer's line is its own."""
    found = raw_lines(folder)
    if stage == "merge-in-gate":
        found = [line for line in found if line.get("stage") not in EVENTS]
        return bool(found) and (found[-1].get("stage"), found[-1].get("round"), found[-1].get("data")) == (stage, rnd, data)
    if not found or (found[-1].get("stage"), found[-1].get("round"), found[-1].get("data")) != (stage, rnd, data): return False
    written = os.stat(os.path.join(folder, FILE)).st_mtime_ns
    logs = [log_of(folder, stage, rnd, ending) for ending in ("md", "json")]
    return all(os.stat(log).st_mtime_ns <= written for log in logs if os.path.isfile(log))


def append(folder, stage, rnd, data):
    """One line at the end of STATE.jsonl, then the stage's admission marker removed (Azure 1429): the stage has ended."""
    line = {"at": datetime.datetime.now(datetime.timezone.utc).strftime(AT), "stage": stage, "round": rnd, "data": data}
    with io.open(os.path.join(folder, FILE), "a", encoding="utf-8", newline="\n") as state:
        state.write(json.dumps(line, ensure_ascii=False) + "\n")
    unmark(folder, stage, rnd)


def unmark(folder, stage, rnd):
    """The stage's admission marker removed (Azure 1429): the stage has ended."""
    marker = os.path.join(folder, "logs", f"{stage}-r{rnd}.stage.running")
    if os.path.isfile(marker): os.remove(marker)


def synced(folder, sync):
    if not sync.strip(): stop("synced needs the sync's id: nothing written")
    os.makedirs(folder, exist_ok=True)
    append(folder, SYNCED, 0, {"sync": sync.strip()})
    print(f"state: {SYNCED} r0 done", flush=True)


def raw_lines(folder):
    """Every line of STATE.jsonl that parses as a JSON object, in the file's order — the event lines too (lines() holds the run's only)."""
    found = []
    # a line feed only, as lines(): a line is written with ensure_ascii=False, and splitlines() would also end one at a U+2028 in a title
    for raw in (text_of(os.path.join(folder, FILE)) or "").split("\n"):
        try:
            line = json.loads(raw)
        except ValueError:
            continue
        if isinstance(line, dict): found.append(line)
    return found


def event(folder, name, data):
    """Azure 2428: one event line (EVENTS), then the lane's item written by the kit's own state write. An event the folder already holds
    with the same data is not written twice (A13) — `started` is not repeated only when it is the folder's last line, a retry; a stage
    admitted again after a stop is a new start."""
    os.makedirs(folder, exist_ok=True)
    found = raw_lines(folder)
    same = lambda line: line.get("stage") == name and line.get("data") == data
    twice = bool(found) and same(found[-1]) if name == "started" else any(same(line) for line in found)
    if twice:
        print(f"state: {name} (already written)", flush=True)
    else:
        end_last_line(folder)
        append(folder, name, 0, data)
        print(f"state: {name}", flush=True)
    boards("lane", os.path.abspath(folder))


def end_last_line(folder):
    """Plan 1's A1: a STATE.jsonl whose last byte is not LF (a line cut off, or written without its end) gets one LF first, every
    existing byte kept — so an event line is always a line of its own and never joins the line before it."""
    path = os.path.join(folder, FILE)
    if not os.path.isfile(path) or os.path.getsize(path) == 0: return
    with io.open(path, "rb") as state:
        state.seek(-1, os.SEEK_END)
        ended = state.read(1) == b"\n"
    if not ended:
        with io.open(path, "ab") as state: state.write(b"\n")


def own_name(folder):
    return os.path.basename(os.path.abspath(folder).rstrip("/\\"))


def taken_by_hand(folder, named):
    """The coordinator's ruling of 2026-12-02 under Mohammad's standing word: a number taken by hand before lane 977 landed — at most
    LAST_HAND_NUMBER, its folder already holding the lane's spec or claim (HAND_FILES) — opens under its own number with a
    plain `opened`, so `Bayan.Boards lane` makes its item as any number below KitTree.FirstItemNumber; never a backfill's, which is an old lane's."""
    return bool(named) and int(named.group(1)) <= LAST_HAND_NUMBER and any(os.path.isfile(os.path.join(folder, name)) for name in HAND_FILES)


def claim_rows(ids):
    """The rows of a lane numbered by hand claimed as `open` claims them (`Bayan.Boards claim`), before anything is written: a row another's ends 4,
    the token refused 3, any other failure 1 — the tool's own sentences forwarded first."""
    code, said = boards_run("claim", ", ".join(ids))
    if said.strip(): print(said.rstrip(), file=sys.stderr)
    if code == 0: return
    if code == BOARDS_TOKEN_REFUSED:
        print("Bayan.Boards claim: Azure refused the token: nothing written", file=sys.stderr); sys.exit(BOARDS_TOKEN_REFUSED)
    if code == BOARDS_ROW_HELD: sys.exit(BOARDS_ROW_HELD)
    print(f"its rows were not claimed (Bayan.Boards claim: exit {code}): nothing written", file=sys.stderr); sys.exit(1)


def opened(folder, gate, title, rows, carried_from=None, backfill=False):
    """Azure 2428 (AC1): the lane's folder, ROWS.md and `opened` line, then its item — made or queued by the kit's tool, else a backfill's line is
    taken back and a carry's kept for `flush` (Azure 2459, A3). A folder whose STATE.jsonl holds any text — a line cut off or one that is no JSON included (verify r4 of lane 955, item 16) —
    is refused; a backfill only by an `opened` line (A4), as it appends after the stage lines an old lane holds."""
    if not GATE.match(gate or "") or not (title or "").strip() or not (rows or "").strip(): stop("opened needs the gate, the title and the rows: nothing written")
    ids = list(dict.fromkeys(i for i in re.split(r"[,\s]+", rows) if i))
    if not ids: stop("opened needs the gate, the title and the rows: nothing written")
    work = os.path.dirname(os.path.abspath(folder))
    if carried_from is not None and (not FROM.match(carried_from) or carried_from == f"{own_name(work)}/{own_name(folder)}"):
        stop("opened --from needs another lane, CR-<k>/L<n>: nothing written")
    # verify r1 of lane 977: a backfill is an old lane's own opening and a carry another's — never both, so a failure is one or the other
    if backfill and carried_from is not None: stop("opened takes --from or --backfill, not both: nothing written")
    held = raw_lines(folder)
    # Azure 2459 (A3, A6): a number is never taken by hand — only an old lane's backfill (stage lines held), a carry that keeps its number and a number
    # taken by hand before 977 landed (taken_by_hand, the coordinator's ruling of 2026-12-02); whether the
    # number is an Azure item's id is the tool's alone (verify r3 of lane 977: KitTree.FirstItemNumber, named once): `lane`, run below, refuses a backfill of such a number and the line is taken back
    named = re.fullmatch(r"L([1-9][0-9]{0,5})", own_name(folder))
    if backfill and not (any(line.get("stage") in STAGES for line in held) and named): stop(NEW_NUMBER)
    hand = not backfill and carried_from is None and taken_by_hand(folder, named)
    if not backfill and not hand and not (carried_from and named and carried_from.endswith("/" + own_name(folder))): stop(NEW_NUMBER)
    if (any(line.get("stage") == "opened" for line in held) if backfill else bool((text_of(os.path.join(folder, FILE)) or "").strip())):
        stop(f"{own_name(folder)} is already opened: nothing written")
    if hand: claim_rows(ids)
    os.makedirs(folder, exist_ok=True)
    data = {"gate": gate, "title": title.strip()}
    if carried_from: data["from"] = carried_from
    if backfill: data["backfill"] = True
    rows_file = os.path.join(folder, "ROWS.md")
    if not os.path.isfile(rows_file): io.open(rows_file, "w", encoding="utf-8", newline="\n").write("".join(i + "\n" for i in ids))
    path = os.path.join(folder, FILE)
    before = io.open(path, "rb").read() if os.path.isfile(path) else None
    end_last_line(folder)   # a backfill's stage line written without its LF stays a line of its own
    append(folder, "opened", 0, data)
    print("state: opened", flush=True)
    code, said = boards_run("lane", os.path.abspath(folder))
    if said.strip(): print(said.rstrip(), file=sys.stderr)
    if code == 0: return
    if carried_from:
        # Azure 2459 (A3; verify r0 of lane 977): the line stays, as any unsent write's — `Bayan.Boards flush` writes every lane folder again
        print(f"{own_name(folder)}: its item was not moved from {carried_from}; its opened line is kept — run Bayan.Boards flush after correcting it", file=sys.stderr)
        sys.exit(BOARDS_TOKEN_REFUSED if code == BOARDS_TOKEN_REFUSED else 1)
    if os.path.isfile(path):
        if before is None: os.remove(path)
        else: io.open(path, "wb").write(before)
    if code == BOARDS_TOKEN_REFUSED:
        print("Bayan.Boards lane: Azure refused the token", file=sys.stderr); sys.exit(BOARDS_TOKEN_REFUSED)
    print(f"{own_name(folder)}: its item was neither made nor queued", file=sys.stderr); sys.exit(1)


def stage_round(stage, rnd, stages):
    if stage not in stages: stop(f"«{stage}» is not a stage ({', '.join(stages)}): nothing written")
    if not str(rnd).isdigit() or int(rnd) not in (ROUNDS.get(stage, range(RECORDED_ROUNDS + 1)) if stage in STAGES else range(RECORDED_ROUNDS + 1)): stop(f"round «{rnd}» is not one {stage} runs in: nothing written")
    return int(rnd)


def under_logs(folder, name):
    """The file a lane's event names: a plain name under the lane's logs/ that exists — never a path."""
    if not name or name != os.path.basename(name) or name in (".", "..") or not os.path.isfile(os.path.join(folder, "logs", name)):
        stop(f"no logs/{name} in {folder} — the file first, the event second: nothing written")
    return name


def started(folder, stage, rnd):
    event(folder, "started", {"stage": stage, "round": stage_round(stage, rnd, STAGES[:-1])})


def stopped(folder, stage, rnd, why):
    event(folder, "stopped", {"stage": stage, "round": stage_round(stage, rnd, STAGES + ["check-status"]), "why": under_logs(folder, why)})


def specced(folder, spec):
    """The spec is final (make_lane_flow.py): the spec's file, a plain name in the lane's folder that exists — never a path."""
    if not spec or spec != os.path.basename(spec) or spec in (".", "..") or not os.path.isfile(os.path.join(folder, spec)):
        stop(f"no {spec} in {folder} — the spec first, the event second: nothing written")
    event(folder, "specced", {"spec": spec})


def reported(folder, report):
    event(folder, "reported", {"report": under_logs(folder, report)})


def dropped(folder, why):
    event(folder, "dropped", {"why": under_logs(folder, why)})


def carried(folder, carry):
    """Azure 2407/2428: the lane's work went to another lane — `carried L<m>` (this change request) or `CR-<k>/L<m>`. The destination must
    hold its `opened` line first (A14), so its item is made or queued before the source is closed."""
    carry = (carry or "").strip()
    if not CARRY.match(carry): stop("carried needs the carry lane, L<m> or CR-<k>/L<m>: nothing written")
    here = os.path.abspath(folder)
    if not os.path.isfile(os.path.join(here, FILE)): stop(f"{own_name(here)} has no STATE.jsonl: a lane that never ran is not carried")
    work = os.path.dirname(here)
    cr, lane = carry.split("/") if "/" in carry else (own_name(work), carry)
    if (cr, lane) == (own_name(work), own_name(here)): stop("a lane is not carried to itself")
    target = os.path.join(work, lane) if cr == own_name(work) else os.path.join(os.path.dirname(work), cr, lane)
    opening = next((l for l in raw_lines(target) if l.get("stage") == "opened"), None)
    if opening is None: stop(f"open {lane} first: {carry} holds no opened line — nothing written")
    event(here, "carried", {"carry": carry})


def resolved(folder, rnd, note):
    if not runs_in("merge-in-gate", rnd): stop(f"round «{rnd}» is not one merge-in-gate runs in: nothing written")
    rnd = int(rnd)
    if not os.path.isfile(log_of(folder, "merge-in-gate", rnd)): stop(f"no logs/merge-in-gate-r{rnd}.md — the port log of the stopped merge: nothing written")
    path = os.path.join(folder, "logs", os.path.basename(note))
    text = text_of(path)
    if text is None: stop(f"no note {path} under the lane's logs/: nothing written")
    if "resolved by hand" not in text.lower() or not re.search(r"^summary: ", text, re.M):
        stop(f"{os.path.basename(path)} must say «resolved by hand» and hold verify_port.py's «summary:» line: nothing written")
    data = {"resolved": "by hand", "note": os.path.basename(path)}
    if resent(folder, "merge-in-gate", rnd, data):
        unmark(folder, "merge-in-gate", rnd)
        print(f"state: merge-in-gate r{rnd} done (resolved by hand; already written)", flush=True)
    else:
        append(folder, "merge-in-gate", rnd, data)
        print(f"state: merge-in-gate r{rnd} done (resolved by hand)", flush=True)
    boards("lane", os.path.abspath(folder))


# Bug 2516: the checkout this file is in — a gate's own when the kit runs in a gate — whose tools/Bayan.Boards the kit runs
TREE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def folders():
    """The work folder, the lanes folder and the primary checkout, from common.sh's one implementation, in the form Windows' own programs read."""
    common = os.path.join(os.path.dirname(os.path.abspath(__file__)), "common.sh").replace("\\", "/")
    probe = subprocess.run(["bash", "-c", 'source "$1"; need_work; winpath "$WORK_DIR"; L=$(lanes_dir) || exit 3; winpath "$L"; M=$(primary_dir) || exit 3; winpath "$M"', "_", common],
                           capture_output=True, text=True, encoding="utf-8")
    if probe.returncode != 0:
        sys.exit(probe.stderr.strip() or f"common.sh failed (exit {probe.returncode})")
    return probe.stdout.splitlines()[:3]


def home():
    """Azure 3222: the home checkout (common.sh's home_checkout) — a developer's sprint or task worktree, else the primary — in the form Windows'
    own programs read, its branch, that branch's kind and number (common.sh's branch_kind: «sprint» and its NN, «task» and its id, «cr» and
    its n, or "" and "" for any other). Lines end at a line feed only: a folder's name may hold any other separator."""
    common = os.path.join(os.path.dirname(os.path.abspath(__file__)), "common.sh").replace("\\", "/")
    probe = subprocess.run(["bash", "-c", 'source "$1"; H=$(home_checkout) || exit 3; winpath "$H"; b=$(git -C "$H" branch --show-current); echo "$b"; branch_kind "$b" | cut -d" " -f1-2',
                            "_", common], capture_output=True, text=True, encoding="utf-8")
    if probe.returncode != 0:
        sys.exit(probe.stderr.strip() or f"common.sh failed (exit {probe.returncode})")
    said = probe.stdout.replace("\r\n", "\n").split("\n") + ["", "", ""]
    kind, _, number = said[2].strip().partition(" ")
    return said[0], said[1].strip(), kind, number


def boards_command(primary):
    """TSK-35: the command that runs Bayan.Boards — BAYAN_BOARDS when set (a check's stand-in), else `dotnet run` of the tools/Bayan.Boards of
    the tree this file is in. Bug 2516 (the coordinator's ruling of 2026-12-02): never the primary checkout's, which lacks a command a gate adds
    (lane 977's `claim` and `open`) until the gate is merged; `primary` stays the folder it runs in (boards_split), as common.sh's boards_tool."""
    _ = primary
    return shlex.split(os.environ["BAYAN_BOARDS"]) if os.environ.get("BAYAN_BOARDS") else \
        ["dotnet", "run", "--project", os.path.join(TREE, "tools", "Bayan.Boards"), "-v", "q", "--"]


def open_item(work, gate, title, ids, carried_from):
    """A change request's lane: `Bayan.Boards open` claims the rows and makes the lane's item, and its id is the lane's number."""
    asked = ["open", os.path.abspath(work), gate, title, ", ".join(ids)] + (["--from", carried_from] if carried_from else [])
    code, out, err = boards_split(*asked)
    # verify r3 of lane 977 (A2): the tool's stderr as it came — its spaces and blank lines too — ended by a line end of its own when it lacks one
    if err: sys.stderr.write(err if err.endswith("\n") else err + "\n"); sys.stderr.flush()
    if code == BOARDS_TOKEN_REFUSED:
        print("Bayan.Boards open: Azure refused the token", file=sys.stderr); sys.exit(BOARDS_TOKEN_REFUSED)
    if code == BOARDS_ROW_HELD: sys.exit(BOARDS_ROW_HELD)
    # the lane is the tool's last stdout line itself: a marker followed by a blank line or by another line, or holding a space, is none
    last = out.splitlines()[-1] if out else ""
    made = re.fullmatch(r"lane=([0-9]+)", last)
    if code != 0 or not made:
        print("no lane opened", file=sys.stderr); sys.exit(1)
    return made.group(1)


def open_lane(work, gate, title, rows, carried_from=None):
    """Azure 2459 (AC1–AC3): a lane opened by its own Azure item. `Bayan.Boards open` claims the rows, warns about areas and makes the item, numbered by
    its id, and prints `lane=<id>`; then, here, the folder `<work>/L<id>`, ROWS.md and the `opened` line, the item written through `Bayan.Boards lane`
    (A9: its failure said with what to run again, the line kept, the opening still 0), and `opened L<id>` last; a folder, ROWS.md or line that cannot
    be written ends 1 before that write, naming the item made (A12). Nothing is made on the PC when the tool refuses (4: a row is another
    developer's; 3: the token), says no lane, or does not answer. Everything the tool wrote on stderr — the area warnings — is forwarded, on every exit."""
    if not GATE.match(gate or "") or not (title or "").strip() or not (rows or "").strip(): stop("open needs the gate, the title and the rows: nothing run")
    ids = list(dict.fromkeys(i for i in re.split(r"[,\s]+", rows) if i))
    if not ids: stop("open needs the gate, the title and the rows: nothing run")
    if not LANE_WORK_FOLDER.match(own_name(work)): stop("open needs a work folder, CR-<n> or sprint-NN: nothing run")
    if carried_from is not None and not FROM.match(carried_from): stop("open --from needs another lane, CR-<k>/L<n>: nothing run")
    if own_name(work).startswith("sprint-"):
        # Azure 3221: a sprint's lane is numbered by its task's own item, the first row — no item of the kit's is made; its rows are claimed
        # the id as Azure writes it — no sign, no leading zero — so the folder L<id> is the one a flush on the task's branch looks for
        if not re.fullmatch(r"[1-9][0-9]*", ids[0]): stop("open in a sprint folder needs the task's Azure id first in the rows: nothing run")
        # Azure 3222 (R9): the branch the lane works on is recorded in its opening, so its item names it whatever the checkout is on later
        try:
            _, branch, kind, branch_number = home()
        except SystemExit as e:
            stop(f"open in a sprint folder: the checkout cannot be read — {e.code}: nothing run")
        if kind not in ("sprint", "task"):
            stop(f"open in a sprint folder needs a checkout on sprint/NN or on a task branch, not «{branch or 'a detached head'}»: nothing run")
        # a task branch is one task's: its lane is L<that id>, the folder a flush on the branch looks for
        if kind == "task" and branch_number != ids[0]:
            stop(f"open on {branch} numbers its lane by task {branch_number}, not {ids[0]}: put {branch_number} first in the rows: nothing run")
        # a lane already open is said before anything is claimed — a second open never claims a new row of it
        if os.path.lexists(os.path.join(work, "L" + ids[0])):
            print(f"L{ids[0]} already exists in {own_name(work)}: nothing claimed", file=sys.stderr); sys.exit(1)
        claim_rows(ids)
        number = ids[0]
    else:
        number = open_item(work, gate, title, ids, carried_from)
    folder = os.path.join(work, "L" + number)
    exists = f"L{number} already exists: its item {number} is made — drop it in Azure"
    if os.path.lexists(folder): print(exists, file=sys.stderr); sys.exit(1)
    data = {"gate": gate, "title": title.strip()}
    if carried_from: data["from"] = carried_from
    if own_name(work).startswith("sprint-"): data["branch"] = branch
    try:
        os.mkdir(folder)
    except FileExistsError:
        print(exists, file=sys.stderr); sys.exit(1)
    except OSError:
        print(f"item {number} is made: local opening is incomplete at {folder}; inspect the folder before retrying or dropping the item in Azure", file=sys.stderr)
        sys.exit(1)
    try:
        # verify r2 of lane 977: closed inside the try, so an error flushing its buffer reaches the handler and never vanishes in a finalizer
        with io.open(os.path.join(folder, "ROWS.md"), "w", encoding="utf-8", newline="\n") as listed:
            listed.write("".join(i + "\n" for i in ids))
        append(folder, "opened", 0, data)
    except OSError:
        print(f"item {number} is made: local opening is incomplete at {folder}; inspect the folder before retrying or dropping the item in Azure", file=sys.stderr)
        sys.exit(1)
    print("state: opened", flush=True)
    code, said = boards_run("lane", os.path.abspath(folder))
    if said.strip(): print(said.rstrip(), file=sys.stderr)
    if code != 0:
        print(f"L{number} is open, but its Azure sync failed and may not be queued; run Bayan.Boards lane {os.path.abspath(folder)} again after correcting it", file=sys.stderr)
    print(f"opened L{number}", flush=True)


def stop_when_refused(command, code):
    """Azure 1386: the tool's own 3 fails the step; every other result keeps the caller's behaviour — a 1 can be a build failing while another session merges."""
    if code == BOARDS_TOKEN_REFUSED:
        print(f"Bayan.Boards {command}: Azure refused the token", file=sys.stderr)
        sys.exit(BOARDS_TOKEN_REFUSED)


def boards(*args):
    """TSK-35 part 2 (requirement 6): `Bayan.Boards <args…>` in the primary checkout, everything it prints sent to stderr; a tool that
    cannot start, ends other than 0 or runs past BOARDS_SECONDS is said there, and nothing else changes — the caller's exit is its own,
    but for Azure refusing the token (stop_when_refused)."""
    code, said = boards_run(*args)
    if said.strip(): print(said.rstrip(), file=sys.stderr)
    if code is None: return
    stop_when_refused(args[0], code)
    if code != 0:
        print(f"Bayan.Boards {args[0]}: exit {code}; the step goes on", file=sys.stderr)


def boards_run(*args):
    """The tool's (exit code, what it printed), or (None, why) when it could not run or gave no answer in BOARDS_SECONDS."""
    code, out, err = boards_split(*args)
    return code, "\n".join(t.rstrip() for t in (out, err) if t.strip())


def boards_split(*args):
    """The tool's (exit code, its output, its error output), or (None, "", why) when it could not run or gave no answer in BOARDS_SECONDS."""
    try:
        # Azure 3222: in the home checkout, as common.sh's boards_run — a developer's worktree reads its own branch, never the primary's
        checkout = home()[0]
    except SystemExit as e:
        return None, "", f"Bayan.Boards {args[0]}: not run — {e.code}"
    try:
        run = subprocess.run(boards_command(checkout) + list(args), cwd=checkout, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=BOARDS_SECONDS)
    except (OSError, subprocess.TimeoutExpired) as e:
        # verify r1 of lane 977: what the tool wrote on stderr before its time ran out — an area warning — is kept (bytes on a POSIX run); verify r4:
        # as it came, its spaces and blank lines too, ended by a line end of its own when it lacks one
        said = getattr(e, "stderr", None) or ""
        said = said.decode("utf-8", "replace") if isinstance(said, bytes) else said
        return None, "", (said if not said or said.endswith("\n") else said + "\n") + f"Bayan.Boards {args[0]}: gave no answer ({type(e).__name__}); the step goes on"
    return run.returncode, run.stdout, run.stderr


if __name__ == "__main__":
    USAGE = "usage: python lane_state.py <lane folder> done <stage> <round> [<json>]  |  python lane_state.py <lane folder> resolved <round> <note>  |  python lane_state.py <lane folder> synced <sync id>  |  python lane_state.py <lane folder> read [--brief [--counts]]  |  python lane_state.py <lane folder> keys verify <round> [--counts]  |  python lane_state.py <lane folder> seat <verify|hunt> <round>"
    USAGE += "  |  python lane_state.py <CR work folder> open GATE<g> <title> <rows> [--from CR-<k>/L<m>]  |  python lane_state.py <lane folder> opened GATE<g> <title> <rows> [--from CR-<k>/L<n>] [--backfill]  |  python lane_state.py <lane folder> specced <spec file in the lane's folder>  |  python lane_state.py <lane folder> started <stage> <round>  |  python lane_state.py <lane folder> stopped <stage> <round> <why file under logs/>  |  python lane_state.py <lane folder> reported <report file under logs/>  |  python lane_state.py <lane folder> carried <L<m> | CR-<k>/L<m>>  |  python lane_state.py <lane folder> dropped <why file under logs/>  (<title> is the bare title: the kit writes «Lane <n> — <title>» itself)"
    if len(sys.argv) == 3 and sys.argv[2] == "read":
        print(json.dumps(read(sys.argv[1]), ensure_ascii=False))
    elif len(sys.argv) in (4, 5) and sys.argv[2] == "read" and sys.argv[3] == "--brief" and sys.argv[4:] in ([], ["--counts"]):
        print_brief(sys.argv[1], len(sys.argv) == 5)
    elif len(sys.argv) in (6, 8) and sys.argv[2] == "open":
        if len(sys.argv) == 8 and sys.argv[6] != "--from": stop(USAGE)
        open_lane(sys.argv[1], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[7] if len(sys.argv) == 8 else None)
    elif len(sys.argv) >= 6 and sys.argv[2] == "opened":
        extra = [a for a in sys.argv[6:] if a != "--backfill"]
        if extra and not (len(extra) == 2 and extra[0] == "--from"): stop(USAGE)
        opened(sys.argv[1], sys.argv[3], sys.argv[4], sys.argv[5], extra[1] if extra else None, "--backfill" in sys.argv[6:])
    elif len(sys.argv) == 5 and sys.argv[2] == "started":
        started(sys.argv[1], sys.argv[3], sys.argv[4])
    elif len(sys.argv) == 6 and sys.argv[2] == "stopped":
        stopped(sys.argv[1], sys.argv[3], sys.argv[4], sys.argv[5])
    elif len(sys.argv) == 4 and sys.argv[2] in ("specced", "reported", "carried", "dropped"):
        {"specced": specced, "reported": reported, "carried": carried, "dropped": dropped}[sys.argv[2]](sys.argv[1], sys.argv[3])
    elif len(sys.argv) in (5, 6) and sys.argv[2] == "keys" and sys.argv[3] == "verify" and runs_in("verify", sys.argv[4]) and sys.argv[5:] in ([], ["--counts"]):
        print_keys(sys.argv[1], int(plain_round(sys.argv[4])), len(sys.argv) == 6)
    elif len(sys.argv) == 5 and sys.argv[2] == "seat" and sys.argv[3] in SEAT_SOURCES and runs_in(sys.argv[3], sys.argv[4]):
        print_seat(sys.argv[1], sys.argv[3], int(plain_round(sys.argv[4])))
    elif len(sys.argv) == 4 and sys.argv[2] == "synced":
        synced(sys.argv[1], sys.argv[3])
    elif len(sys.argv) == 5 and sys.argv[2] == "resolved":
        resolved(sys.argv[1], sys.argv[3], sys.argv[4])
    elif len(sys.argv) in (5, 6) and sys.argv[2] == "done":
        done(sys.argv[1], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) == 6 else None)
    else:
        stop(USAGE)
