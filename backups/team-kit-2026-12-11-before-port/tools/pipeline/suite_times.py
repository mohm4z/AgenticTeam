"""suite_times.py <trx> <out> — what each test class of a server-suite run cost (CLAUDE.md «The pipeline», the gate, step 1).
Reads the trx `dotnet test` left: each result's duration joined to its class through its testId, summed per class. Writes <out>: one
line per class, largest first — seconds, test count, class — then the two totals, the sum of every test's seconds and the run's own
wall clock from the Times element. The two differ by how much the suite runs at once, so neither alone says what a class costs.
The whole input is validated before anything is written: a missing file, a file that is no XML, a result with no valid duration or
no resolvable testId, or a missing, invalid or reversed Times start and finish exits 1 with exactly one line on stderr and no <out>.
It reads no setting and reaches nothing; gate_check.sh runs it after the suite, and its failure changes no exit (it judges nothing).
"""
import re
import sys
import xml.etree.ElementTree as ElementTree
from datetime import datetime, timezone
from fractions import Fraction

DURATION = re.compile(r"(?:(\d+)\.)?(\d+):([0-5]\d):([0-5]\d(?:\.\d+)?)")
STAMP = re.compile(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(\.\d+)?(Z|[+-]\d{2}:\d{2})?", re.ASCII)
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class Refused(Exception):
    """The trx cannot give a whole report; its message is the one line said."""


def local(element):
    """An element's name without the trx's namespace."""
    return element.tag.rsplit("}", 1)[-1]


def seconds_of(text):
    """A trx duration, [d.]hh:mm:ss[.fffffff], in seconds; None when it is no duration."""
    match = DURATION.fullmatch(text or "")
    if not match:
        return None
    days, hours, minutes, seconds = match.groups()
    return int(days or 0) * 86400 + int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def stamp_of(text):
    """A Times value as exact seconds since the epoch; None when it is no date.
    A trx writes seven fractional digits and datetime keeps six: the fraction stays apart, or a reversal inside one microsecond reads as equal."""
    match = STAMP.fullmatch(text or "")
    if not match:
        return None
    whole, fraction, zone = match.groups()
    try:
        since = datetime.fromisoformat(whole + {"Z": "+00:00", None: "+00:00"}.get(zone, zone or "")) - EPOCH
    except ValueError:
        return None
    return since.days * 86400 + since.seconds + Fraction("0" + (fraction or ""))


def wall_clock(root):
    """The run's own seconds, from its Times element's start and finish."""
    times = next((e for e in root.iter() if local(e) == "Times"), None)
    if times is None:
        raise Refused("the trx has no Times element")
    start, finish = stamp_of(times.get("start")), stamp_of(times.get("finish"))
    if start is None or finish is None:
        raise Refused(f"the trx's Times has no valid start and finish: {times.get('start')!r}, {times.get('finish')!r}")
    if finish < start:
        raise Refused(f"the trx's Times finishes before it starts: {times.get('start')}, {times.get('finish')}")
    return float(finish - start)


def class_times(root):
    """{class: [summed seconds, test count]} of every result."""
    classes = {}
    for test in (e for e in root.iter() if local(e) == "UnitTest"):
        method = next((e for e in test if local(e) == "TestMethod"), None)
        # A definition with no id joins nothing: indexed under None or "", it would answer a result that has no testId either.
        if method is not None and method.get("className") and test.get("id"):
            classes[test.get("id")] = method.get("className")
    totals = {}
    results = [e for e in root.iter() if local(e) == "UnitTestResult"]
    if not results:
        raise Refused("the trx holds no test result")
    for result in results:
        name = classes.get(result.get("testId"))
        if name is None:
            raise Refused(f"a result's testId names no test of a class: {result.get('testId')!r}")
        seconds = seconds_of(result.get("duration"))
        if seconds is None:
            raise Refused(f"a result of {name} has no valid duration: {result.get('duration')!r}")
        total = totals.setdefault(name, [0.0, 0])
        total[0] += seconds
        total[1] += 1
    return totals


def report(trx):
    """The whole of <out>'s text, or Refused."""
    try:
        root = ElementTree.parse(trx).getroot()
    except FileNotFoundError:
        raise Refused(f"no trx at {trx}")
    except (OSError, ValueError, LookupError, ElementTree.ParseError) as error:
        raise Refused(f"the trx cannot be read: {error}")
    wall = wall_clock(root)
    totals = class_times(root)
    ordered = sorted(totals.items(), key=lambda item: (-item[1][0], item[0]))
    lines = [f"{seconds:10.3f} {count:6d}  {name}" for name, (seconds, count) in ordered]
    lines.append(f"sum of every test's seconds: {sum(seconds for seconds, _ in totals.values()):.3f}")
    lines.append(f"wall clock of the run, seconds: {wall:.3f}")
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) != 3:
        print("usage: suite_times.py <trx> <out>", file=sys.stderr)
        return 2
    try:
        text = report(sys.argv[1])
    except Refused as refused:
        print(f"suite_times.py: {refused}", file=sys.stderr)
        return 1
    try:
        with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as out:
            out.write(text)
    except OSError as error:
        print(f"suite_times.py: cannot write {sys.argv[2]}: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
