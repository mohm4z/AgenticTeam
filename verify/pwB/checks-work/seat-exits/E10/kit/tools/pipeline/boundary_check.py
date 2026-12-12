import os, re, sys
sys.stdout.reconfigure(encoding="utf-8")
# boundary_check.py <in> <out> — stage «argue» and «hunt» (the boundary of CLAUDE.md «The pipeline»), run by free_argue.sh and
# free_hunt.sh: writes a redacted copy of a text for an outside free model and checks what is left.
# Removed: absolute paths (Windows and Git Bash forms), the user's name (USERNAME / USER), any session id (a UUID), the owner's
# name. Refused (exit 2, the lines printed): a host or URL that is not localhost, an IP address, an e-mail, a key-like
# assignment, a number of 9+ digits other than the documented test identities, a date stamp (12, 14 or 17 digits reading
# yyyyMMddHHmm[ss[fff]], LL209) and a Miro item id (19 digits starting 3458764, TSK-27). The refusal is the safe default —
# Claude reads the lines.
if len(sys.argv) != 3:
    sys.exit("usage: python boundary_check.py <in> <out>")
src, dst = sys.argv[1], sys.argv[2]
t = open(src, encoding="utf-8").read()
t = re.sub(r"(?i)\b[a-z]:[\\/][^\s`'\")]*|(?<![\w/.])/[a-z]/[^\s`'\")]*", "<path>", t)
t = re.sub(r"(?i)\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", "<redacted>", t)
for user in {os.environ.get("USERNAME", ""), os.environ.get("USER", "")} - {""}:
    t = re.sub(r"(?i)\b" + re.escape(user) + r"\b", "<redacted>", t)
t = re.sub(r"Mohammad|محمد", "the owner", t)
open(dst, "w", encoding="utf-8", newline="\n").write(t)
TEST_IDS = {"1098765432", "2098765432", "3098765432"}
WESTERN = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")   # a number written in Arabic-Indic digits is read as the same number


def is_stamp(n):
    """A date stamp is not an identifier: yyyyMMddHHmm, with seconds (14 digits) or seconds and milliseconds (17) — a Gregorian
    19xx-20xx or Hijri 14xx year, then a month, day, hour, minute and second each inside its calendar range."""
    return (len(n) in (12, 14, 17) and n[:2] in ("19", "20", "14") and 1 <= int(n[4:6]) <= 12 and 1 <= int(n[6:8]) <= 31
            and int(n[8:10]) <= 23 and int(n[10:12]) <= 59 and (len(n) == 12 or int(n[12:14]) <= 59))


def is_miro(n):
    """A Miro item id is a board's own number, not a person's: exactly 19 digits starting 3458764 (what the check-miro phase
    quotes for a sticky)."""
    return len(n) == 19 and n.startswith("3458764")


checks = [("host", r"(?i)https?://(?!localhost|127\.0\.0\.1)[\w.-]+"), ("ip", r"\b(?!127\.0\.0\.1)\d{1,3}(\.\d{1,3}){3}\b"),
          ("mail", r"[\w.+-]+@[\w-]+\.[\w.]+"), ("key", r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*[^\s<]{6,}")]
bad = []
for i, line in enumerate(t.splitlines(), 1):
    hits = [k for k, p in checks if re.search(p, line)]
    numbers = [n.translate(WESTERN) for n in re.findall(r"\b\d{9,}\b", line)]
    hits += ["longnum"] if any(n not in TEST_IDS and not is_stamp(n) and not is_miro(n) for n in numbers) else []
    if hits: bad.append(f"  {i} {hits}: {line.strip()[:160]}")
if bad:
    print("REFUSED — lines to read before anything leaves the PC:"); print("\n".join(bad)); sys.exit(2)
print(f"boundary check passed: {dst}")
