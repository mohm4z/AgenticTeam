import json, io, collections, datetime, sys
raw = io.open('F:/ZatProj/ClaudeCode/AgenticTeam/verify/workflow-raw.txt', encoding='utf-8', errors='replace').read()
top = json.loads(raw)
d = top.get('result', top)
if isinstance(d, str): d = json.loads(d)
print('top keys', list(top.keys()), '| logs', len(top.get('logs') or []))
for l in (top.get('logs') or [])[:6]: print('LOG', l[:260])
io.open('F:/ZatProj/ClaudeCode/AgenticTeam/verify/workflow-result.json', 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=1))
real, rej = d['real'], d['rejected']
print(datetime.datetime.now().strftime('%H:%M:%S'), 'real', len(real), 'rejected', len(rej), 'low', len(d['low']), 'unverifiable', len(d['unverifiable']))
print('checked total', sum(x['checked'] for x in d['parts']), 'confirmed true', sum(x['confirmedTrue'] for x in d['parts']))
c = collections.Counter((r['severity'], r['kind']) for r in real)
for k, v in sorted(c.items()): print(k, v)
print('--- REAL')
for n, r in enumerate(real):
    print('%2d %-7s %s %-14s %-9s %s' % (n, r['severity'], r['key'], r['kind'], r['who'], r['title'][:185]))
