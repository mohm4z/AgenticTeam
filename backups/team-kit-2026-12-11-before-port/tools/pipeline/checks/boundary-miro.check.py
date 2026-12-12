# Lane 202 check of tools/pipeline/boundary_check.py: python -I boundary-miro.check.py <path to boundary_check.py>
# Lane 199's 18 cases (the date stamps and the test identities) and five for the Miro item id: 19 digits starting 3458764 is a
# board's own number and passes (exit 0), in Western or Arabic-Indic digits; every other long number still refuses (exit 2).
import os, subprocess, sys, tempfile
script = sys.argv[1]
arabic = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
cases = [  # (number, expected exit, why)
    ("202610101530", 0, "12 digits, Gregorian yyyyMMddHHmm"),
    ("20261010153045", 0, "14 digits, Gregorian with seconds"),
    ("20261010153045123", 0, "17 digits, Gregorian with milliseconds"),
    ("144804011200", 0, "12 digits, Hijri 1448"),
    ("199912312359", 0, "12 digits, 1999-12-31 23:59"),
    ("1098765432", 0, "a documented test identity"),
    ("202613101530", 2, "month 13"),
    ("202600101530", 2, "month 0"),
    ("202610321530", 2, "day 32"),
    ("202610001530", 2, "day 0"),
    ("202610102430", 2, "hour 24"),
    ("202610101560", 2, "minute 60"),
    ("123456789012", 2, "12 digits, not a stamp"),
    ("302610101530", 2, "12 digits, year 30xx"),
    ("2026101015304", 2, "13 digits"),
    ("2026101015", 2, "10 digits"),
    ("20261010153045123456", 2, "20 digits"),
    ("123456789", 2, "9 digits"),
    ("3458764600000000001", 0, "a Miro item id: 19 digits starting 3458764"),
    ("3458764600000000001".translate(arabic), 0, "the same Miro item id in Arabic-Indic digits"),
    ("34587646000000000012", 2, "20 digits with the Miro prefix"),
    ("345876460000000001", 2, "18 digits with the Miro prefix"),
    ("3458765600000000001", 2, "19 digits with another prefix"),
]
failed = 0
with tempfile.TemporaryDirectory() as d:
    for n, want, why in cases:
        src, dst = os.path.join(d, "in.md"), os.path.join(d, "out.md")
        open(src, "w", encoding="utf-8").write(f"The run stamped {n} on the log.\n")
        got = subprocess.run([sys.executable, "-I", script, src, dst], capture_output=True, text=True, encoding="utf-8").returncode
        ok = got == want
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'} {n.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))}{' (Arabic-Indic)' if n != n.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')) else ''} ({why}): exit {got}, expected {want}")
print(f"{failed} case(s) failed" if failed else "all cases passed")
sys.exit(1 if failed else 0)
