import io, re, sys, os
# verify_port.py <worktree> <patch>... — stage «merge-in-gate» (its check), run by Haiku after port_lane.sh or merge3.sh; Claude reads the
# misses. For every file in each patch (export_hunt_patches.sh writes a lane's), checks that every added line (other than using
# lines and blank lines) is present in the worktree's copy and every removed line is absent, as a line-presence check that a
# merge onto a dirty tree lost nothing. Prints only the misses, then a summary. With VERIFY_PORT_ALL=1 (main_resolved.sh's map by note)
# every missing added line is printed whole, never only the first six of a file cut at 140 characters.
sys.stdout.reconfigure(encoding="utf-8")
if len(sys.argv) < 3:
    sys.exit("usage: python verify_port.py <worktree> <patch>...")
W = sys.argv[1]
ALL = os.environ.get('VERIFY_PORT_ALL') == '1'
U = re.compile(r'^\s*(global\s+)?using\s')
def norm(l): return l.rstrip('\r\n').lstrip('﻿')
total_add = total_del = miss_add = miss_del = 0
for P in sys.argv[2:]:
    files = {}; cur = None; deleted = set()
    for line in io.open(P, encoding='utf-8', errors='replace'):
        if line.startswith('diff --git '):
            m = re.match(r'diff --git a/(.*?) b/(.*)$', line.rstrip('\n')); cur = m.group(2); files.setdefault(cur, ([], []))
        elif line.startswith('deleted file mode'): deleted.add(cur)
        elif line.startswith('+++ ') or line.startswith('--- ') or cur is None: continue
        elif line.startswith('+') and not line.startswith('+++'):
            l = norm(line[1:])
            if l.strip() and not U.match(l): files[cur][0].append(l)
        elif line.startswith('-') and not line.startswith('---'):
            l = norm(line[1:])
            if l.strip() and not U.match(l): files[cur][1].append(l)
    for f, (adds, dels) in files.items():
        path = os.path.join(W, f)
        if f in deleted:
            if os.path.exists(path): print(f'{os.path.basename(P)}: {f}: should be deleted but exists')
            continue
        if not os.path.exists(path): print(f'{os.path.basename(P)}: {f}: MISSING file'); miss_add += len(adds); total_add += len(adds); continue
        have = [norm(l) for l in io.open(path, encoding='utf-8', errors='replace')]
        hs = set(have)
        ma = [l for l in adds if l not in hs]
        md = [l for l in dels if l in hs and l not in adds]
        total_add += len(adds); total_del += len(dels); miss_add += len(ma); miss_del += len(md)
        if ma or md:
            print(f'{os.path.basename(P)}: {f}: {len(ma)}/{len(adds)} added lines missing, {len(md)}/{len(dels)} removed lines still present')
            for l in (ma if ALL else ma[:6]): print(f'    - missing: {l.strip() if ALL else l.strip()[:140]}')
            for l in md[:6]: print(f'    - still there: {l.strip()[:140]}')
print(f'summary: added lines missing {miss_add}/{total_add}, removed lines still present {miss_del}/{total_del}')
