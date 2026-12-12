import json, os, sys
EXH, HOOKS = 'react-hooks/exhaustive-deps', 'react-hooks/rules-of-hooks'
TEXT = 'eslint-disable-line react-hooks/exhaustive-deps'
folder = sys.argv[1]
args = [(a.partition('=')[0], a.partition('=')[2]) for a in sys.argv[2:]]
def pairs(key):
    out = {}
    for k, v in args:
        if k == key and v:
            name, _, n = v.rpartition(':'); out[name] = int(n)
    return out
def named(key): return [v for k, v in args if k == key]
def flag(key): return any(k == key for k, _ in args)
def shape(key): return (named(key) or [''])[0]
files = sorted({f for v in named('files') for f in v.split(',') if f} | set(pairs('dir')) | set(pairs('obs')) | set(pairs('hooks'))
               | {v.split(':', 1)[0] for v in named('raw')} | set(named('fatal')) | set(named('other')) | set(named('noid')))
os.makedirs(folder, exist_ok=True)
for rel in files:
    path = os.path.join(folder, rel.replace('/', os.sep))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = ['export const x = 1']
    lines += [f'const d{i} = {i} // {TEXT}' for i in range(pairs('dir').get(rel, 0))]
    lines += [v.split(':', 1)[1].replace(chr(92) + 'n', chr(10)).replace(chr(92) + 'h', chr(160)).replace(chr(92) + 'f', chr(65279)) for v in named('raw') if v.split(':', 1)[0] == rel]
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(lines) + '\n')
def msg(rule, line): return {'ruleId': rule, 'severity': 2, 'message': 'fixture', 'line': line}
res = []
for rel in files:
    ms = [msg(EXH, 10 + i) for i in range(pairs('obs').get(rel, 0))] + [msg(HOOKS, 20 + i) for i in range(pairs('hooks').get(rel, 0))]
    if rel in named('fatal'): ms.append({'ruleId': None, 'severity': 2, 'fatal': True, 'message': 'Parsing error', 'line': 1})
    if rel in named('other'): ms.append(msg('no-unused-vars', 3))
    if rel in named('noid'): ms.append({'ruleId': None, 'severity': 2, 'message': 'a definition file', 'line': 4})
    res.append({'filePath': os.path.abspath(os.path.join(folder, rel)), 'messages': ms})
report = {'null': None, 'object': {}, 'empty': [], 'dup': res + res[:1], 'drop': res[:-1],
          'nomessages': [{'filePath': r['filePath']} for r in res]}.get(shape('report'), res)
def baseline(viol, hooks, dirs, how):
    d = {'violations': [{'file': f, 'rule': EXH, 'count': n} for f, n in sorted(viol.items())]
                      + [{'file': f, 'rule': HOOKS, 'count': n} for f, n in sorted(hooks.items())],
         'directives': [{'file': f, 'directive': TEXT, 'count': n} for f, n in sorted(dirs.items())]}
    if how == 'dup': d['violations'] += d['violations'][:1]
    if how == 'zero' and d['violations']: d['violations'][0]['count'] = 0
    if how == 'otherrule': d['violations'].append({'file': files[0], 'rule': 'no-unused-vars', 'count': 1})
    if how == 'nosections': d = {'note': 'no lists'}
    # the same key twice: json keeps the last of them, so a reader that allows it reads what the file does not say
    if how == 'dupkey':
        return '{"violations": [], "violations": %s, "directives": %s}' % (json.dumps(d['violations']), json.dumps(d['directives']))
    return 'not json' if how == 'badjson' else json.dumps(d, indent=2)
def write(name, text):
    with open(os.path.join(folder, name), 'w', encoding='utf-8', newline='\n') as f: f.write(text)
write('report.json', 'not json' if shape('report') == 'badjson' else json.dumps(report))
write('candidate.json', baseline(pairs('cand'), pairs('candhooks'), pairs('candir'), shape('baseline')))
if not flag('notrust'): write('trusted.json', baseline(pairs('trust'), pairs('trusthooks'), pairs('trustdir'), shape('trusted')))
