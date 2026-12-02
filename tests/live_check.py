"""After a deploy: waits until the live site serves this commit's version, then
checks that every page and book file on it answers.

usage: python3 tests/live_check.py https://garrethcline.github.io/leigh-butler-book/
"""
import json, os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
site = sys.argv[1].rstrip('/') + '/'
want = json.load(open(os.path.join(ROOT, 'version.json')))['v']


def get(path):
    req = urllib.request.Request(site + path, headers={'Cache-Control': 'no-cache', 'User-Agent': 'site-check'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read()


live = None
for attempt in range(30):                      # up to 10 minutes
    try:
        live = json.loads(get(f'version.json?t={time.time()}')[1])['v']
        if live == want: break
    except Exception as e:
        live = f'unreachable ({e})'
    time.sleep(20)
if live != want:
    print(f'FAIL  live site serves version {live}, expected {want}'); sys.exit(1)
print(f'ok    live site serves version {want}')

errors = []
landing = get(f'index.html?t={time.time()}')[1].decode('utf-8')
paths = sorted({h for h in re.findall(r'href="([^"#?]+)', landing) if not h.startswith('http')})
for path in ['index.html', 'reader.html', 'text.html', 'Leigh_Butler_Book.pdf', 'Leigh_Butler_Book.epub'] + paths:
    try:
        status = get(path)[0]
        print(f'ok    {status} {path}')
    except Exception as e:
        errors.append(f'{path}: {e}')
for e in errors: print('FAIL ', e)
sys.exit(1 if errors else 0)
