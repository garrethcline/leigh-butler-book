"""Static checks for the site, run before every deploy.

Discovery: starts at index.html, follows every local link and asset, and every
book file the readers load, and checks that each one exists.
Also checks that every page carries the same SITE_VERSION as version.json,
that each PDF opens and has the page count the landing page states,
and that each EPUB is a sound EPUB (mimetype first, container, package, every
listed file present).

usage: python3 tests/check_site.py            (from the repository root)
needs: pypdf
"""
import json, os, re, sys, zipfile
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errors, notes = [], []


def fail(msg): errors.append(msg)
def note(msg): notes.append(msg)


class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.refs = []
    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ('href', 'src') and v: self.refs.append(v)


def local_target(page, ref):
    """Path inside the site for a link on `page`, or None for outside links."""
    if ref.startswith(('#', 'mailto:', 'tel:', 'javascript:', 'data:')): return None
    u = urlsplit(ref)
    if u.scheme or u.netloc: return None
    path = unquote(u.path)
    if not path: return None
    return os.path.normpath(os.path.join(os.path.dirname(page), path))


# ---- discovery crawl -------------------------------------------------------
# The first edition is still served but not linked from the front page, so it is checked from here.
UNLISTED = ['reader.html', 'text.html']
EXPECTED_PAGES = {'Leigh_Butler_Book.pdf': 220}
seen, queue, files = set(), ['index.html'] + UNLISTED, set()
while queue:
    page = queue.pop()
    if page in seen: continue
    seen.add(page)
    full = os.path.join(ROOT, page)
    if not os.path.isfile(full):
        fail(f'missing page: {page}'); continue
    html = open(full, encoding='utf-8').read()
    p = Links(); p.feed(html)
    refs = list(p.refs)
    # book files and modules the readers load from script
    refs += re.findall(r"const PDF_URL = '([^'?]+)", html)
    refs += re.findall(r"ePub\('([^'?]+)", html)
    refs += re.findall(r"""(?:import\s+[^'"]*from\s+|import\()\s*['"](\.{1,2}/[^'"]+)['"]""", html)
    refs += re.findall(r"workerSrc = '([^']+)'", html)
    for ref in refs:
        t = local_target(page, ref)
        if t is None: continue
        if t.startswith('..'): fail(f'{page}: link leaves the site: {ref}'); continue
        if not os.path.exists(os.path.join(ROOT, t)):
            fail(f'{page}: broken link {ref} -> {t}')
            continue
        files.add(t)
        if t.endswith('.html'): queue.append(t)
note(f'discovered {len(seen)} pages and {len(files)} linked files')

# ---- one version everywhere ------------------------------------------------
try:
    site_v = json.load(open(os.path.join(ROOT, 'version.json')))['v']
except Exception as e:
    site_v = None; fail(f'version.json unreadable: {e}')
for page in sorted(seen):
    full = os.path.join(ROOT, page)
    if not os.path.isfile(full): continue
    m = re.search(r"var SITE_VERSION = '([^']+)'", open(full, encoding='utf-8').read())
    if not m: fail(f'{page}: no SITE_VERSION (it would not refresh itself)')
    elif m.group(1) != site_v: fail(f'{page}: SITE_VERSION {m.group(1)} but version.json says {site_v}')
note(f'site version {site_v}')

# ---- PDFs ------------------------------------------------------------------
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None; fail('pypdf is not installed (pip install pypdf)')
landing = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
claimed = {int(n) for n in re.findall(r'(\d+) pages', landing)}
pdf_pages = {}
for f in sorted(x for x in files if x.endswith('.pdf')):
    if PdfReader is None: break
    try:
        n = len(PdfReader(os.path.join(ROOT, f)).pages)
        pdf_pages[f] = n; note(f'{f}: {n} pages')
        if f in EXPECTED_PAGES:
            if n != EXPECTED_PAGES[f]: fail(f'{f} has {n} pages, expected {EXPECTED_PAGES[f]}')
        elif n not in claimed: fail(f'{f} has {n} pages, but the landing page states {sorted(claimed)}')
    except Exception as e:
        fail(f'{f}: does not open as a PDF ({e})')
json.dump(pdf_pages, open(os.path.join(ROOT, 'tests', '.pdf_pages.json'), 'w'))

# ---- EPUBs -----------------------------------------------------------------
for f in sorted(x for x in files if x.endswith('.epub')):
    try:
        z = zipfile.ZipFile(os.path.join(ROOT, f))
        names = z.namelist()
        if names[0] != 'mimetype' or z.read('mimetype').strip() != b'application/epub+zip':
            fail(f'{f}: mimetype is not the first entry'); continue
        cont = z.read('META-INF/container.xml').decode('utf-8')
        opf = re.search(r'full-path="([^"]+)"', cont).group(1)
        base = os.path.dirname(opf)
        pkg = z.read(opf).decode('utf-8')
        hrefs = re.findall(r'<item\b[^>]*\bhref="([^"]+)"', pkg)
        missing = [h for h in hrefs if os.path.normpath(os.path.join(base, unquote(h))).replace('\\', '/') not in names]
        if missing: fail(f'{f}: {len(missing)} files listed in the package are missing, e.g. {missing[:3]}')
        bad = z.testzip()
        if bad: fail(f'{f}: damaged entry {bad}')
        note(f'{f}: {len(hrefs)} items, sound')
    except Exception as e:
        fail(f'{f}: not a sound EPUB ({e})')

for n in notes: print('ok   ', n)
for e in errors: print('FAIL ', e)
print(f'\n{len(errors)} problem(s)')
sys.exit(1 if errors else 0)
