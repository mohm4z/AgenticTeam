#!/usr/bin/env python
"""Which tests the gate runs (Lane 795, row 2140): the server's test projects and the client's vitest filters, decided from the gate's
changed paths, the projects' ProjectReference graph and the client's imports. Python 3 standard library only; run with -I.

  test_select.py <repo or gate folder> <change list> <readers list> <output folder>
      <change list>: NUL-separated «<status>\\0<repo-relative path>\\0» records — git's `diff --name-status -z` form, «?» for an
      untracked path. <readers list>: NUL-separated client paths (relative to frontend/bayan-web) of the test files that read source
      files from disk (common.sh client_readers). Writes <output folder>/select.txt and prints its «server:» and «client:» lines.
      Exit 0 decided, 2 usage.
  test_select.py --check-inventory <repo>
      Prints every test project (…/<X>/<X>.csproj up to three levels under tests/, X ending «.Tests»), tests/Bayan.Tests first, one per line, and exits 0 only
      when Bayan.slnx is readable and lists each of them; otherwise exit 1 and a line «unregistered: …» or «error: …».

select.txt:
  server: <all|selected> — <reason>      selection-doubt: server — <reason>   (a failure to read, parse or resolve: never a narrow run)
  server-project: <folder>               (one line per test project, its folder under tests/, tests/Bayan.Tests first)
  unregistered: <folder>                 (a test project Bayan.slnx does not list)
  client: <whole|folders|guards> — <reason>      selection-doubt: client — <reason>
  client-filter: <vitest filter>         (one line per filter; none when whole)
Every doubt and every path it cannot place runs more, never less (AC4). A project reached by a ProjectReference through an MSBuild
Import, or a path the lists cannot carry safely, is doubt.
"""
import os
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict, deque

CLIENT = 'frontend/bayan-web'
BAYAN_TESTS = 'tests/Bayan.Tests'
PROJECT_ROOTS = ('backend', 'tools', 'tests')
# no server test can be affected by these (the client, the documents, the kit's scripts, the mock collections, the root's notes)
SERVER_NEUTRAL = ('frontend/', 'docs/', '.claude/', 'tools/pipeline/', 'tools/postman/')
SOURCE_EXT = ('.ts', '.tsx')
# a statement starts its line: an import written inside a string of a test's fixture is no import of the file
FROM_RE = re.compile(r"""^[ \t]*(?:import|export)\b[^;'"`]*?\bfrom\s*['"]([^'"\n]+)['"]""", re.M)
SIDE_EFFECT_RE = re.compile(r"""^[ \t]*import\s*['"]([^'"\n]+)['"]""", re.M)
DYNAMIC_RE = re.compile(r"""\bimport\s*\(\s*['"]([^'"\n]+)['"]\s*\)""")
# every import() call: one DYNAMIC_RE does not match whole at the same place (a variable, a template, '../x/' + name) names no literal
DYNAMIC_CALL_RE = re.compile(r"""\bimport\s*\(""")
GLOB_RE = re.compile(r'\bimport\.meta\.glob\b')
FEATURE_RE = re.compile(r'^src/pages/([^/]+)/.+')


def norm(path):
    return os.path.normcase(os.path.normpath(path))


def one_line(text):
    return re.sub(r'\s+', ' ', str(text)).strip()


def is_test_project(folder):
    """a folder under tests/ whose last name ends .Tests (Azure 3237: at any of the levels discover reaches)"""
    return folder.startswith('tests/') and folder.rsplit('/', 1)[-1].endswith('.Tests')


# Azure 3237: backend/ and tests/ group projects in folders that hold none (backend/Modules/<Module>/, tests/Modules/<Module>/); a project
# stands at most this many folder levels below its root, the root being level 0 - tools/ keeps its projects one level down
NESTED_ROOTS = ('backend', 'tests')
NESTED_DEPTH = 3
NOT_ENTERED = ('bin', 'obj', 'node_modules', 'testdata')


def discover(repo, doubts, crowded=None):
    """folder (posix, repo-relative) -> the project file's path, one project per folder: tools/ one level down; backend/ and tests/
    through every folder that holds no project file, up to NESTED_DEPTH levels, never entering build output, packages, test data or a
    name starting with «.»; a folder with a project file is not entered further. A project file is a file: a folder named *.csproj is
    none. A folder with more than one project file is no project: with <crowded> given (the inventory) it goes there, folder -> its
    project files' names; else it is a doubt (the selection cannot place its files)."""
    projects = {}

    def visit(base, rel, level):
        folder = os.path.join(repo, *rel.split('/'))
        try:
            names = sorted(os.listdir(folder))
        except OSError as error:
            doubts.append(f'{rel} cannot be listed ({type(error).__name__})')
            return
        for name in names:
            child = os.path.join(folder, name)
            if not os.path.isdir(child) or (base in NESTED_ROOTS and (name.startswith('.') or name.lower() in NOT_ENTERED)):
                continue
            child_rel = f'{rel}/{name}'
            try:
                files = sorted(f for f in os.listdir(child) if f.lower().endswith('.csproj') and os.path.isfile(os.path.join(child, f)))
            except OSError as error:
                doubts.append(f'{child_rel} cannot be listed ({type(error).__name__})')
                continue
            if len(files) == 1:
                projects[child_rel] = os.path.join(child, files[0])
            elif crowded is not None and len(files) > 1:
                crowded[child_rel] = files
            elif len(files) > 1:
                doubts.append(f'{child_rel} holds more than one project file')
            elif base in NESTED_ROOTS and level < NESTED_DEPTH:
                visit(base, child_rel, level + 1)

    for base in PROJECT_ROOTS:
        if os.path.isdir(os.path.join(repo, base)):
            visit(base, base, 1)
    return projects


def read_xml(path, rel, doubts):
    try:
        return ET.parse(path).getroot()
    except (ET.ParseError, OSError, ValueError) as error:
        doubts.append(f'{rel} cannot be read ({type(error).__name__})')
        return None


def build_graph(repo, projects, doubts):
    """folder -> the folders it references; every unplaceable reference and every MSBuild Import is doubt."""
    by_file = {norm(path): folder for folder, path in projects.items()}
    refs = {folder: set() for folder in projects}
    for folder, path in projects.items():
        root = read_xml(path, posixpath.join(folder, os.path.basename(path)), doubts)
        if root is None:
            continue
        for element in root.iter():
            tag = element.tag.rsplit('}', 1)[-1]
            if tag == 'ProjectReference':
                include = element.get('Include')
                target = norm(os.path.join(os.path.dirname(path), include.replace('\\', '/'))) if include else None
                if target in by_file:
                    refs[folder].add(by_file[target])
                else:
                    doubts.append(f'{folder} references {include}, which is no project of backend, tools or tests')
            elif tag == 'Import':
                doubts.append(f"{folder}/{os.path.basename(path)} imports {element.get('Project')}")
    # MSBuild takes the nearest Directory.Build.* above a project: its own folder, then backend/, tools/ or tests/, then the root
    for base in ('', *PROJECT_ROOTS, *sorted(projects)):
        for name in ('Directory.Build.props', 'Directory.Build.targets'):
            path = os.path.join(repo, base, name)
            if not os.path.isfile(path):
                continue
            root = read_xml(path, posixpath.join(base, name), doubts)
            for element in (root.iter() if root is not None else ()):
                tag = element.tag.rsplit('}', 1)[-1]
                if tag in ('ProjectReference', 'Import'):
                    doubts.append(f'{posixpath.join(base, name)} holds a {tag} of {element.get("Include") or element.get("Project")}')
    return refs


def closure(refs, folder):
    seen, queue = {folder}, deque([folder])
    while queue:
        for nxt in refs.get(queue.popleft(), ()):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return seen


def test_projects(projects):
    found = sorted(f for f, p in projects.items() if is_test_project(f) and os.path.basename(p) == f.rsplit('/', 1)[-1] + '.csproj')
    return sorted(found, key=lambda f: (f != BAYAN_TESTS, f))


def solution_projects(repo):
    """the normalised project paths Bayan.slnx lists, or (None, why)."""
    path = os.path.join(repo, 'Bayan.slnx')
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError, ValueError) as error:
        return None, f'Bayan.slnx cannot be read ({type(error).__name__})'
    return {posixpath.normpath(e.get('Path', '').replace('\\', '/')).lower() for e in root.iter() if e.tag.rsplit('}', 1)[-1] == 'Project'}, None


def unregistered(repo, tests):
    listed, why = solution_projects(repo)
    if listed is None:
        return None, why
    return [t for t in tests if f'{t}/{t.rsplit("/", 1)[-1]}.csproj'.lower() not in listed], None


def read_changes(path):
    """[(status, path)] from the NUL-separated records, or (None, why)."""
    try:
        with open(path, 'rb') as file:
            data = file.read()
    except OSError as error:
        return None, f'the change list {path} cannot be read ({type(error).__name__})'
    parts = data.split(b'\0')
    if parts and parts[-1] == b'':
        parts.pop()
    if len(parts) % 2:
        return None, f'the change list {path} holds a record that is not a status and a path'
    changes = []
    for status, raw in zip(parts[0::2], parts[1::2]):
        try:
            code, text = status.decode('utf-8'), raw.decode('utf-8')
        except UnicodeDecodeError:
            return None, f'the change list {path} holds a path that is not UTF-8'
        if len(code) != 1 or not text or '\n' in text or '\t' in text or '\r' in text:
            return None, f'the change list {path} holds a status or a path that cannot be written to select.txt safely'
        changes.append((code, text.replace('\\', '/')))
    return changes, None


def server_decision(repo, changes_or_why, doubts):
    """(mode, reason, [test project folders], [unregistered])"""
    projects = discover(repo, doubts)
    refs = build_graph(repo, projects, doubts)
    tests = test_projects(projects)
    if BAYAN_TESTS not in tests:
        doubts.append(f'{BAYAN_TESTS} is not a test project of this tree')
    missing, why = unregistered(repo, tests)
    if missing is None:
        doubts.append(why)
        missing = []
    changes, change_why = changes_or_why
    if changes is None:
        doubts.append(change_why)
    if doubts:
        return 'all', one_line(doubts[0]), tests, missing
    owners, odd = set(), []
    for _status, path in changes:
        owner = max((f for f in projects if path.startswith(f + '/')), key=len, default=None)
        if owner:
            owners.add(owner)
        elif not (path.startswith(SERVER_NEUTRAL) or '/' not in path and path.endswith('.md')):
            odd.append(path)
    if odd:
        return 'all', f'{odd[0]} is in no project and is not a path the server tests ignore', tests, missing
    chosen = [t for t in tests if t == BAYAN_TESTS or closure(refs, t) & owners]
    reason = f"the changed projects are {', '.join(sorted(owners))}" if owners else 'no project changed'
    return 'selected', reason, chosen, missing


def not_code(text, position):
    """True when the position is in a comment line, or an odd number of one quote kind precedes it on its line: an import() written
    in a comment or inside a fixture's string."""
    line = text[text.rfind('\n', 0, position) + 1:position]
    return line.lstrip().startswith(('*', '//', '/*')) or any(len(re.findall(r'(?<!\\)' + quote, line)) % 2 for quote in ("'", '"', '`'))


def import_specifiers(text):
    dynamic = [m.group(1) for m in DYNAMIC_RE.finditer(text) if not not_code(text, m.start())]
    return FROM_RE.findall(text) + SIDE_EFFECT_RE.findall(text) + dynamic


def resolve(client, importer, spec):
    """the client-relative file a specifier names, 'package', or None when it names a file that is not there."""
    spec = spec.split('?')[0]
    if spec.startswith('.'):
        base = posixpath.normpath(posixpath.join(posixpath.dirname(importer), spec))
    elif os.path.isdir(os.path.join(client, 'src', spec.split('/')[0])):
        base = 'src/' + spec
    else:
        return 'package'
    candidates = [base, base + '.ts', base + '.tsx', base + '/index.ts', base + '/index.tsx']
    if base.endswith('.js'):
        candidates += [base[:-3] + '.ts', base[:-3] + '.tsx']
    return next((c for c in candidates if os.path.isfile(os.path.join(client, c))), None)


def scan_client(client):
    """(source files, edges importer -> targets, problems always meaning doubt, problems meaning doubt when folders are read,
    test files holding import.meta.glob)."""
    files, edges, read_doubts, graph_doubts, globs = [], defaultdict(set), [], [], []

    def unlisted(error):  # a folder os.walk cannot list would leave its files out of the graph: doubt, as an unreadable file is
        where = os.path.relpath(error.filename, client).replace('\\', '/') if error.filename else 'src'
        read_doubts.append(f'{where} cannot be listed ({type(error).__name__})')

    for root, dirs, names in os.walk(os.path.join(client, 'src'), onerror=unlisted):
        dirs[:] = sorted(d for d in dirs if d != 'node_modules')
        for name in sorted(names):
            if name.endswith(SOURCE_EXT):
                files.append(os.path.relpath(os.path.join(root, name), client).replace('\\', '/'))
    for rel in files:
        try:
            with open(os.path.join(client, rel), encoding='utf-8') as file:
                text = file.read()
        except (OSError, UnicodeDecodeError) as error:
            read_doubts.append(f'{rel} cannot be read ({type(error).__name__})')
            continue
        is_test = '.test.' in posixpath.basename(rel)
        if GLOB_RE.search(text):
            (globs if is_test else graph_doubts).append(rel if is_test else f'{rel} holds import.meta.glob')
        if not is_test and any(not DYNAMIC_RE.match(text, m.start()) and not not_code(text, m.start()) for m in DYNAMIC_CALL_RE.finditer(text)):
            graph_doubts.append(f'{rel} holds an import() that names no literal')
        for spec in import_specifiers(text):
            target = resolve(client, rel, spec)
            if target is None:
                graph_doubts.append(f'{rel} imports {spec}, which resolves to no file')
            elif target != 'package':
                edges[rel].add(target)
    return files, edges, read_doubts, graph_doubts, globs


def read_readers(path):
    try:
        with open(path, 'rb') as file:
            data = file.read()
        return sorted({p.decode('utf-8').replace('\\', '/') for p in data.split(b'\0') if p}), None
    except (OSError, UnicodeDecodeError) as error:
        return None, f'the readers list {path} cannot be read ({type(error).__name__})'


def client_decision(repo, changes_or_why, readers_path):
    """(mode, reason, [filters], doubt or None)"""
    changes, change_why = changes_or_why
    if changes is None:
        return 'whole', one_line(change_why), [], one_line(change_why)
    client = os.path.join(repo, *CLIENT.split('/'))
    prefix = CLIENT + '/'
    changed = [(s, p[len(prefix):]) for s, p in changes if p.startswith(prefix)]
    readers, why = read_readers(readers_path)
    if readers is None:
        return 'whole', one_line(why), [], one_line(why)
    deleted = next((p for s, p in changed if s == 'D'), None)
    if deleted:
        return 'whole', f'{deleted} was deleted', [], None
    outside = next((p for _s, p in changed if not FEATURE_RE.match(p)), None)
    if outside:
        return 'whole', f'{outside} is shared, the shell, the root or the configuration', [], None
    files, edges, read_doubts, graph_doubts, globs = scan_client(client)
    if read_doubts:
        return 'whole', one_line(read_doubts[0]), [], one_line(read_doubts[0])
    guards = [f for f in files if re.search(r'\.guard\.test\.tsx?$', f)]
    fixed = sorted(set(guards) | set(globs) | set(readers))
    if not changed:
        if not fixed:
            return 'whole', 'no guard, reader or glob test file was found', [], 'no guard, reader or glob test file was found'
        return 'guards', 'no client path changed', fixed, None
    if graph_doubts:
        return 'whole', one_line(graph_doubts[0]), [], one_line(graph_doubts[0])
    reverse = defaultdict(set)
    for importer, targets in edges.items():
        for target in targets:
            reverse[target].add(importer)
    seen = {p for _s, p in changed}
    queue = deque(seen)
    while queue:
        for importer in reverse.get(queue.popleft(), ()):
            if importer not in seen:
                seen.add(importer)
                queue.append(importer)
    features = sorted({FEATURE_RE.match(p).group(1) for p in seen if FEATURE_RE.match(p)})
    tests = sorted(p for p in seen if '.test.' in posixpath.basename(p) and p.endswith(SOURCE_EXT) and not FEATURE_RE.match(p))
    filters = [f'src/pages/{f}/' for f in features] + [t for t in tests if t not in fixed] + fixed
    changed_features = sorted({FEATURE_RE.match(p).group(1) for _s, p in changed})
    return 'folders', f"{', '.join(changed_features)} changed; {len(features)} feature folder(s) reach it", filters, None


def write_select(out, server, client, server_doubt, client_doubt, tests, missing, filters):
    lines = [f'server: {server[0]} — {server[1]}']
    if server_doubt:
        lines.append(f'selection-doubt: server — {server_doubt}')
    lines += [f'server-project: {t}' for t in tests]
    lines += [f'unregistered: {t}' for t in missing]
    lines.append(f'client: {client[0]} — {client[1]}')
    if client_doubt:
        lines.append(f'selection-doubt: client — {client_doubt}')
    lines += [f'client-filter: {f}' for f in filters]
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'select.txt'), 'w', encoding='utf-8', newline='\n') as file:
        file.write('\n'.join(lines) + '\n')
    print('\n'.join(line for line in lines if line.startswith(('server:', 'client:', 'selection-doubt:'))))


def select(repo, change_path, readers_path, out):
    changes = read_changes(change_path)
    doubts = []
    mode, reason, tests, missing = server_decision(repo, changes, doubts)
    client_mode, client_reason, filters, client_doubt = client_decision(repo, changes, readers_path)
    write_select(out, (mode, reason), (client_mode, client_reason), one_line(doubts[0]) if doubts else None, client_doubt, tests, missing, filters)


def check_inventory(repo):
    doubts, crowded = [], {}
    tests = test_projects(discover(repo, doubts, crowded))
    print('\n'.join(tests))
    # Azure 3237 (A19): a folder with two project files is no test project, as the runner's rule says; it is an error only where the
    # solution builds one of its files, which the runner and the gate could then not place
    listed, _ = solution_projects(repo)
    doubts += [f'{folder} holds more than one project file' for folder, files in sorted(crowded.items())
               if listed is not None and any(f'{folder}/{name}'.lower() in listed for name in files)]
    if doubts:  # a folder it cannot list or place may hide a test project: the list is not known complete
        print('\n'.join(f'error: {one_line(d)}' for d in doubts))
        return 1
    missing, why = unregistered(repo, tests)
    if missing is None:
        print(f'error: {why}')
        return 1
    if BAYAN_TESTS not in tests:
        print(f'error: {BAYAN_TESTS} is not a test project of this tree')
        return 1
    for t in missing:
        print(f'unregistered: {t}')
    return 1 if missing else 0


def main(argv):
    if len(argv) == 3 and argv[1] == '--check-inventory':
        return check_inventory(os.path.abspath(argv[2]))
    if len(argv) != 5:
        print('usage: test_select.py <repo> <change list> <readers list> <output folder> | --check-inventory <repo>', file=sys.stderr)
        return 2
    repo, change_path, readers_path, out = os.path.abspath(argv[1]), argv[2], argv[3], argv[4]
    try:
        select(repo, change_path, readers_path, out)
    except Exception as error:  # a selector that fails runs everything, never less
        why = one_line(f'the selector failed ({type(error).__name__}: {error})')
        try:
            tests = test_projects(discover(repo, []))
        except OSError:
            tests = []
        write_select(out, ('all', why), ('whole', why), why, why, tests or [BAYAN_TESTS], [], [])
    return 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv))
