"""verify_compare.py <work folder> <lane number>… [--costs <lane-cost.csv>] — the T14b trial (Azure 2064): the Sonnet verifier's
verdict beside the Haiku verifier's, round by round, over the lanes run with args.verify 'haiku-trial'.

Reads, per lane, <work folder>/L<n>/logs/verify-r<k>.json (the deciding Sonnet verifier) and verify-haiku-r<k>.json (the Haiku one
beside it, which decided nothing), and prints Markdown on stdout: one row per compared round — the two verdicts, agree, the two
blocking counts, and the discrepancies matched by (file, severity) as multisets: «matched / Sonnet-only / Haiku-only» per severity —
the rounds left out with the reason, and the totals. With --costs, the lane_cost.py CSV (docs/token-usage/lane_cost.py) adds the two
verifiers' dollar totals per lane (lane totals of that meter's usage period, not per-round costs). Reads only the lane folders named
and the CSV named. Exit 0, or 2 for a missing work folder, lane folder or an unusable cost CSV.
Python 3 standard library only.
"""
import argparse
import collections
import csv
import json
import math
import os
import re
import sys
from decimal import Decimal

SEVERITIES = ("blocking", "minor", "note")
VERDICTS = ("matches", "matches-with-minor-gaps", "does-not-match")
ROUND_FILE = re.compile(r"^verify(-haiku)?-r(\d+)\.json$")
MONEY = re.compile(r"^(\d+(\.\d*)?|\.\d+)$")
COST_COLUMNS = ("lane", "verify_sonnet", "verify_haiku")


class Refused(Exception):
    """An input the script cannot work with: its message is the one diagnostic line, the exit code 2."""


def is_number(value):
    """A JSON number lane-run.js's fits() takes: an integer past a float's range is Infinity there, so not a number here."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def shape_problem(data, who):
    """The first way `data` is not lane-run.js's plain VERDICT, as its fits() reads it, or None: the schema's keys checked, any other
    key left alone (verify-verdict.schema.json closes no object). «standing» is the deciding verifier's own, in a small run, and a
    boolean; the Haiku verifier is never asked for one (R7f)."""
    if not isinstance(data, dict):
        return "not a JSON object"
    if "standing" in data:
        if who != "Sonnet":
            return "standing is the deciding verifier's alone"
        if not isinstance(data["standing"], bool):
            return "standing is not a boolean"
    for key in ("lane", "claimsChecked", "discrepancies", "missingFromReport", "verdict"):
        if key not in data:
            return f"{key} is missing"
    if not is_number(data["lane"]) or not is_number(data["claimsChecked"]):
        return "lane or claimsChecked is not a number"
    if data["verdict"] not in VERDICTS:
        return "verdict is not one of the three"
    if not isinstance(data["missingFromReport"], list) or not all(isinstance(x, str) for x in data["missingFromReport"]):
        return "missingFromReport is not a list of texts"
    if not isinstance(data["discrepancies"], list):
        return "discrepancies is not a list"
    for item in data["discrepancies"]:
        if not isinstance(item, dict):
            return "a discrepancy is not an object"
        if not isinstance(item.get("claim"), str) or not isinstance(item.get("found"), str):
            return "a discrepancy lacks claim or found as text"
        if "file" in item and not isinstance(item["file"], str):
            return "a discrepancy's file is not text"
        if item.get("severity") not in SEVERITIES:
            return "a discrepancy's severity is not blocking, minor or note"
    return None


def read_verdict(path, who):
    """(verdict dict, None) or (None, the failure category) — every failure of one file is caught here, never raised."""
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, "unreadable"
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None, "not UTF-8"
    try:
        data = json.loads(text)
    except (ValueError, RecursionError):   # RecursionError: nested past the decoder's depth
        return None, "malformed JSON"
    problem = shape_problem(data, who)
    return (None, f"invalid shape: {problem}") if problem else (data, None)


def blocking_of(verdict):
    return sum(1 for d in verdict["discrepancies"] if d["severity"] == "blocking")


def split_by_severity(sonnet, haiku):
    """Multiset match on exact (file, severity): per severity (matched, Sonnet-only, Haiku-only)."""
    key = lambda d: (d.get("file"), d["severity"])
    s, h = collections.Counter(map(key, sonnet["discrepancies"])), collections.Counter(map(key, haiku["discrepancies"]))
    out = {sev: [0, 0, 0] for sev in SEVERITIES}
    for k in set(s) | set(h):
        sev, a, b = k[1], s[k], h[k]
        out[sev][0] += min(a, b)
        out[sev][1] += max(a - b, 0)
        out[sev][2] += max(b - a, 0)
    return out


def compare_lane(work, lane):
    folder = os.path.join(work, f"L{lane}")
    if not os.path.isdir(folder):
        raise Refused(f"no lane folder {folder}")
    logs = os.path.join(folder, "logs")
    rounds = set()
    if os.path.isdir(logs):
        for name in os.listdir(logs):
            m = ROUND_FILE.match(name)
            if m:
                rounds.add(int(m.group(2)))
    compared, left_out = [], []
    for k in sorted(rounds):
        sonnet_path, haiku_path = os.path.join(logs, f"verify-r{k}.json"), os.path.join(logs, f"verify-haiku-r{k}.json")
        has_s, has_h = os.path.isfile(sonnet_path), os.path.isfile(haiku_path)
        if not (has_s and has_h):
            left_out.append((lane, k, "missing " + ("Sonnet" if not has_s else "Haiku")))
            continue
        sonnet, why_s = read_verdict(sonnet_path, "Sonnet")
        haiku, why_h = read_verdict(haiku_path, "Haiku")
        reasons = [f"invalid {who}: {name} ({why})" for who, name, why in (("Sonnet", f"verify-r{k}.json", why_s), ("Haiku", f"verify-haiku-r{k}.json", why_h)) if why]
        if not reasons and os.stat(haiku_path).st_mtime < os.stat(sonnet_path).st_mtime:
            reasons = ["invalid Haiku: older than the deciding verdict"]
        if reasons:
            left_out.append((lane, k, "; ".join(reasons)))
            continue
        compared.append({"lane": lane, "round": k, "sonnet": sonnet, "haiku": haiku, "split": split_by_severity(sonnet, haiku)})
    return compared, left_out


def read_costs(path, lanes):
    """{lane: (verify_sonnet, verify_haiku)} for the selected lanes, each a Decimal or None (unavailable)."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as handle:
            records = [r for r in csv.reader(handle, strict=True) if r]
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        raise Refused(f"the cost CSV {path} cannot be read: {type(error).__name__}")
    if not records:
        raise Refused(f"the cost CSV {path} is empty")
    header = [h.strip() for h in records[0]]
    for column in COST_COLUMNS:
        if header.count(column) > 1:
            raise Refused(f"the cost CSV has the header «{column}» more than once")
        if column not in header:
            raise Refused(f"the cost CSV lacks the header «{column}»")
    at = {c: header.index(c) for c in COST_COLUMNS}
    found = {}
    for number, record in enumerate(records[1:], start=2):
        if len(record) != len(header):
            raise Refused(f"the cost CSV's record {number} has {len(record)} fields, the header {len(header)}")
        lane = record[at["lane"]].strip()
        if not lane.isdigit() or int(lane) not in lanes:
            continue
        lane = int(lane)
        if lane in found:
            raise Refused(f"the cost CSV holds lane {lane} more than once")
        values = []
        for column in COST_COLUMNS[1:]:
            cell = record[at[column]].strip()
            if not cell:
                values.append(None)
            elif not MONEY.match(cell):
                raise Refused(f"lane {lane}: {column} «{cell}» is not a nonnegative dollar amount")
            else:
                values.append(Decimal(cell))
        found[lane] = tuple(values)
    return {lane: found.get(lane, (None, None)) for lane in lanes}


def money(value):
    return "unavailable" if value is None else f"{value:.2f}"


def main(argv):
    parser = argparse.ArgumentParser(prog="verify_compare.py", description="the Sonnet and Haiku verifiers side by side")
    parser.add_argument("work", help="the CR's work folder (holds L<n>)")
    parser.add_argument("lanes", nargs="+", type=int, help="lane numbers")
    parser.add_argument("--costs", help="the CSV lane_cost.py wrote")
    args = parser.parse_args(argv)
    if not os.path.isdir(args.work):
        raise Refused(f"no work folder {args.work}")
    lanes = list(dict.fromkeys(args.lanes))
    compared, left_out = [], []
    for lane in lanes:
        c, l = compare_lane(args.work, lane)
        compared += c
        left_out += l
    costs = read_costs(args.costs, lanes) if args.costs else None

    print("## Verifier comparison — Sonnet decides, Haiku beside it\n")
    print("Discrepancies match by exact (file, severity) as multisets; each cell is matched / Sonnet-only / Haiku-only.\n")
    print("| Lane | Round | Sonnet | Haiku | Agree | Blocking (Sonnet) | Blocking (Haiku) | blocking | minor | note |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in compared:
        cells = " | ".join("/".join(str(n) for n in r["split"][sev]) for sev in SEVERITIES)
        agree = "yes" if r["sonnet"]["verdict"] == r["haiku"]["verdict"] else "no"
        print(f"| {r['lane']} | {r['round']} | {r['sonnet']['verdict']} | {r['haiku']['verdict']} | {agree} | {blocking_of(r['sonnet'])} | {blocking_of(r['haiku'])} | {cells} |")
    if left_out:
        print("\n| Lane | Round | Left out |\n|---|---|---|")
        for lane, k, why in left_out:
            print(f"| {lane} | {k} | {why} |")
    agreed = sum(1 for r in compared if r["sonnet"]["verdict"] == r["haiku"]["verdict"])
    print("\n## Totals\n")
    print(f"- Rounds compared: {len(compared)}")
    print(f"- Verdict agreement: {agreed} of {len(compared)}")
    print(f"- Blocking items Haiku missed: {sum(r['split']['blocking'][1] for r in compared)}")
    print(f"- Blocking items Haiku added: {sum(r['split']['blocking'][2] for r in compared)}")
    if costs is not None:
        print("\n## Verifier cost (dollars; each lane's total over the meter's usage period, not per round)\n")
        print("| Lane | Sonnet verifier | Haiku verifier |\n|---|---|---|")
        for lane in lanes:
            print(f"| {lane} | {money(costs[lane][0])} | {money(costs[lane][1])} |")
        if all(v is not None for pair in costs.values() for v in pair):
            print(f"| Combined | {money(sum(p[0] for p in costs.values()))} | {money(sum(p[1] for p in costs.values()))} |")
        else:
            print("\nCombined totals: unavailable, a selected lane has no cost for one of the verifiers.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Refused as refusal:
        print(f"verify_compare.py: {refusal}", file=sys.stderr)
        sys.exit(2)
