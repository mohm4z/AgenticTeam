import io, re, sys, os, glob
# fix_usings.py <worktree> <build log> — stage «merge-in-gate» (after the build), run by Haiku from Claude's brief when a merge-in-gate's build
# fails only on «name not found»; Claude reads what it did. For every CS0246/CS0103 in the log, finds the backend file declaring
# that type (or static class) and adds its namespace as a using to the failing file (keeping BOM and line endings). A name
# declared in more than one namespace is reported, never guessed.
if len(sys.argv) != 3:
    sys.exit("usage: python fix_usings.py <worktree> <build log>")
W, LOG = sys.argv[1], sys.argv[2]
SKIP = ('Migrations', 'obj', 'bin')
decl = {}
for f in glob.glob(f'{W}/backend/**/*.cs', recursive=True):
    parts = set(re.split(r'[\\/]', f))
    if parts & set(SKIP): continue
    t = io.open(f, encoding='utf-8-sig', errors='ignore').read()
    ns = re.search(r'^namespace\s+([\w.]+)\s*;', t, re.M)
    if not ns: continue
    for m in re.finditer(r'^\s*(?:public|internal)\s+(?:static\s+|sealed\s+|abstract\s+|readonly\s+|partial\s+)*(?:class|record(?:\s+struct)?|struct|interface|enum)\s+(\w+)', t, re.M):
        decl.setdefault(m.group(1), set()).add(ns.group(1))
errs = {}
for line in io.open(LOG, encoding='utf-8', errors='ignore'):
    m = re.search(r'^(.*?\.cs)\(\d+,\d+\): error CS0(?:246|103): The (?:type or namespace )?name \'(\w+)\'', line.strip())
    if m: errs.setdefault(m.group(1), set()).add(m.group(2))
for path, names in errs.items():
    raw = io.open(path, 'rb').read(); crlf = b'\r\n' in raw; bom = raw.startswith(b'\xef\xbb\xbf')
    s = (raw[3:] if bom else raw).decode('utf-8').replace('\r\n', '\n'); lines = s.split('\n')
    have = {l.strip() for l in lines if l.startswith('using ')}
    add = []
    for n in sorted(names):
        nss = decl.get(n, set())
        if len(nss) != 1: print(f'  ? {n}: {sorted(nss)} — not resolved for {path}'); continue
        u = f'using {sorted(nss)[0]};'
        if u not in have and u not in add: add.append(u)
    if not add: continue
    us = [i for i, l in enumerate(lines) if l.startswith('using ')]
    at = us[-1] + 1 if us else 0
    for u in reversed(add): lines.insert(at, u)
    out = '\n'.join(lines); out = out.replace('\n', '\r\n') if crlf else out
    io.open(path, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + out.encode('utf-8'))
    print(f'{os.path.relpath(path, W)}: + {add}')
