import json, io, sys
d = json.load(io.open('workflow-result.json', encoding='utf-8'))
real = d['real']
want = [int(x) for x in sys.argv[1].split(',')]
n_chars = int(sys.argv[2])
for i in want:
    r = real[i]
    print('#%d [%s %s %s] %s' % (i, r['severity'], r['key'], r['who'], r['title'][:150]))
    print('   FIX: ' + ' '.join(r['fix'].split())[:n_chars])
print('--- UNVERIFIABLE')
for u in d['unverifiable']: print(' -', ' '.join(u.split())[:170])
print('--- CONFIRMED TRUE (selected)')
keys = ['baseline', '--with', 'column', 'flush', 'note <', 'close', 'task <', 'BAYAN_ROLE', 'setx', 'dirty', 'DockerDesktop', 'check record', 'CHECK record', 'AB#', 'pushed empty', 'bayanTask', 'heading']
for part in d['confirmedTrue']:
    for it in part['items']:
        if any(k.lower() in it.lower() for k in keys):
            print(' +', part['key'], ' '.join(it.split())[:170])
