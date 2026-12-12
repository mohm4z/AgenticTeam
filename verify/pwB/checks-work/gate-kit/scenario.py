import json, os, sys
folder, total, gone, failed, error, second = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
os.makedirs(folder, exist_ok=True)
def write(name, value):
    with open(os.path.join(folder, name), 'w', encoding='utf-8', newline='\n') as f: f.write(value if isinstance(value, str) else json.dumps(value))
files = [f'G:/gate8/frontend/bayan-web/src/f{i:02}.test.ts' for i in range(total)]
ran, never = files[:total - gone], files[total - gone:]
def report(results, failures): return {'numFailedTests': failures, 'numFailedTestSuites': 1 if failures else 0, 'testResults': results}
def result(file, status): return {'name': file.replace('/', '\\'), 'assertionResults': [{'status': status}]}  # vitest's own slashes on Windows
write('list.json', [{'file': f} for f in files])
write('run1.json', report([result(f, 'failed' if i < failed else 'passed') for i, f in enumerate(ran)], failed))
errors = [f'Error: [vitest-pool]: Failed to start forks worker for test files {f}.' for f in never]
if error == 'timeout' and errors: errors[-1] = 'Error: [vitest-pool]: Timeout starting forks runner.'
if error == 'other': errors.append('TypeError: Cannot read properties of undefined')
summary = f' Test Files  {len(ran)} passed ({len(ran)})\n      Tests  {len(ran)} passed ({len(ran)})\n'
write('run1.log', ''.join(f'\u23af\u23af Unhandled Error \u23af\u23af\n{e}\n\n' for e in errors) + summary + (f"     Errors  {len(errors)} error{'s' if len(errors) > 1 else ''}\n" if errors else ''))
write('run1.rc', '1' if errors or failed else '0')
if second == 'pass': write('run2.json', report([result(f, 'passed') for f in never], 0)); write('run2.rc', '0')
if second == 'fail': write('run2.json', report([result(f, 'failed' if i == 0 else 'passed') for i, f in enumerate(never)], 1)); write('run2.rc', '1')
if second == 'missing': write('run2.json', report([result(f, 'passed') for f in never[:-1]], 0)); write('run2.rc', '0')
print(' '.join(never))
