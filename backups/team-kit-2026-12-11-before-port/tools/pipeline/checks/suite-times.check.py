# The kit's check of suite_times.py (Lane 340): python -I suite-times.check.py <path to tools/pipeline>
# suite_times.py of the tree is run on trx fixtures written here, under $PIPELINE_WORK/checks-work/suite-times/: a valid one for the
# order, the sums and the two totals, then each input it must refuse whole — exit non-zero, exactly one line, no output file.
# One line per case, PASS or FAIL; exit 1 when any fails.
import os, shutil, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")
kit = os.path.abspath(sys.argv[1])
work = os.path.join(os.environ.get("PIPELINE_WORK") or sys.exit("PIPELINE_WORK is not set: the checks keep their scratch folders under it"), "checks-work", "suite-times")
shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
failed = 0
TIMES = '<Times creation="2026-11-05T10:00:00.0000000+03:00" queuing="2026-11-05T10:00:00.0000000+03:00" start="2026-11-05T10:00:01.0000000+03:00" finish="2026-11-05T10:00:09.0000000+03:00" />'
RESULTS = [("1", "00:00:02.0000000"), ("2", "00:00:03.0000000"), ("3", "00:00:06.0000000")]


def check(name, ok, detail=""):
    global failed
    print(f"{'PASS' if ok else 'FAIL'} {name}{'' if ok else ' — ' + str(detail)[:500]}")
    failed += 0 if ok else 1


def trx(results=RESULTS, times=TIMES):
    rows = "".join(f'<UnitTestResult testId="{test}" duration="{duration}" outcome="Passed" />' for test, duration in results)
    return ('<?xml version="1.0" encoding="utf-8"?><TestRun xmlns="http://microsoft.com/schemas/VisualStudio/TeamTest/2010">' + times
            + '<Results>' + rows + '</Results><TestDefinitions>'
            + '<UnitTest id="1" name="a1"><TestMethod className="Namespace.A" name="a1" /></UnitTest>'
            + '<UnitTest id="2" name="a2"><TestMethod className="Namespace.A" name="a2" /></UnitTest>'
            + '<UnitTest id="3" name="b1"><TestMethod className="Namespace.B" name="b1" /></UnitTest>'
            + '</TestDefinitions></TestRun>')


def run(name, text):
    """suite_times.py on a fixture named <name>, or on no file when text is None: (exit code, its output's lines, the output file's path)."""
    source, out = os.path.join(work, name + ".trx"), os.path.join(work, name + ".txt")
    if text is not None:
        with open(source, "w", encoding="utf-8") as file:
            file.write(text)
    done = subprocess.run([sys.executable, "-I", os.path.join(kit, "suite_times.py"), source, out], capture_output=True, text=True, encoding="utf-8")
    return done.returncode, (done.stdout + done.stderr).splitlines(), out


code, said, out = run("valid", trx())
lines = open(out, encoding="utf-8").read().splitlines() if os.path.exists(out) else []
rows = [line.split() for line in lines[:2]]
check("T1 the valid fixture: exit 0 and nothing said", code == 0 and not said, (code, said))
check("T2 class B first with 6 seconds and 1 test, class A next with 5 and 2", len(rows) == 2 and [[float(row[0]), int(row[1]), row[2]] for row in rows] == [[6.0, 1, "Namespace.B"], [5.0, 2, "Namespace.A"]], lines)
check("T3 the two totals close the file, the sum of every test's seconds and the run's wall clock: 11 and 8", len(lines) == 4 and "sum" in lines[2] and float(lines[2].split()[-1]) == 11.0 and "wall clock" in lines[3] and float(lines[3].split()[-1]) == 8.0, lines)

ONE_TEST = ('<?xml version="1.0" encoding="utf-8"?><TestRun xmlns="http://microsoft.com/schemas/VisualStudio/TeamTest/2010">' + TIMES
            + '<Results><UnitTestResult{testId} duration="00:00:02.0000000" outcome="Passed" /></Results><TestDefinitions>'
            + '<UnitTest{id} name="a1"><TestMethod className="Namespace.A" name="a1" /></UnitTest></TestDefinitions></TestRun>')
REFUSED = [
    ("T4 a missing trx", "missing", None),
    ("T5 a duration that is no duration", "bad-duration", trx([("1", "soon")])),
    ("T6 a result with no duration at all", "no-duration", trx().replace(' duration="00:00:06.0000000"', "")),
    ("T7 a result whose testId names no test", "bad-id", trx([("9", "00:00:01.0000000")])),
    ("T8 no Times element", "no-times", trx(times="")),
    ("T9 a finish before the start", "reversed", trx(times='<Times start="2026-11-05T10:00:09.0000000+03:00" finish="2026-11-05T10:00:01.0000000+03:00" />')),
    ("T10 a Times start that is no date", "bad-times", trx(times='<Times start="soon" finish="2026-11-05T10:00:01.0000000+03:00" />')),
    ("T11 a file that is no XML", "no-xml", "not xml"),
    ("T12 a trx with no result in it", "no-results", trx([])),
    ("T13 a result and a definition that both have no id", "no-ids", ONE_TEST.format(id="", testId="")),
    ("T14 a result and a definition that both have a blank id", "blank-ids", ONE_TEST.format(id=' id=""', testId=' testId=""')),
    ("T15 a Times start with a digit past its seconds and no fraction's dot", "stray-start", trx(times='<Times start="2026-11-05T10:00:019+03:00" finish="2026-11-05T10:00:09.0000000+03:00" />')),
    ("T16 a Times finish with two digits past its seconds and no fraction's dot", "stray-finish", trx(times='<Times start="2026-11-05T10:00:01.0000000+03:00" finish="2026-11-05T10:00:0999+03:00" />')),
    ("T17 a finish 800 ns before the start, inside one microsecond", "reversed-800ns", trx(times='<Times start="2026-11-05T10:00:01.0000009Z" finish="2026-11-05T10:00:01.0000001Z" />')),
    ("T18 a finish before the start only past the trx's seventh digit", "reversed-past-seven", trx(times='<Times start="2026-11-05T10:00:01.00000009Z" finish="2026-11-05T10:00:01.00000001Z" />')),
    ("T20 an XML declaration naming an encoding Python does not know", "bad-encoding", '<?xml version="1.0" encoding="not-a-codec"?><TestRun/>'),
]
for title, name, text in REFUSED:
    code, said, out = run(name, text)
    check(f"{title}: exit non-zero, one line, no output file", code != 0 and len(said) == 1 and not os.path.exists(out), (code, said, os.path.exists(out)))

# The reversal is read to the last digit, so a run that really moved forward by one tick stays a whole report.
code, said, out = run("forward-one-tick", trx(times='<Times start="2026-11-05T10:00:01.0000001Z" finish="2026-11-05T10:00:01.0000002Z" />'))
lines = open(out, encoding="utf-8").read().splitlines() if os.path.exists(out) else []
check("T19 a finish one tick after the start: exit 0, nothing said, wall clock 0.000", code == 0 and not said and lines[-1:] == ["wall clock of the run, seconds: 0.000"], (code, said, lines))

sys.exit(1 if failed else 0)
