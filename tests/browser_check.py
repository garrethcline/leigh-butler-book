"""Browser checks: serves the site locally and opens it in Chromium, the way a
reader would. Every page must load without a script error, each page view must
draw every page of its PDF, and each text view must open its EPUB.

usage: python3 tests/browser_check.py         (after tests/check_site.py)
needs: playwright, and Chromium (python3 -m playwright install chromium, or set CHROME_PATH),
       and internet access for the text view's EPUB library.
"""
import functools, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8765
pdf_pages = json.load(open(os.path.join(ROOT, 'tests', '.pdf_pages.json')))
errors = []

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
handler = functools.partial(Quiet, directory=ROOT)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', PORT), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{PORT}/'


def open_page(browser, path, width=1280, height=900):
    pg = browser.new_page(viewport={'width': width, 'height': height})
    problems = []
    pg.on('pageerror', lambda e: problems.append(f'script error: {e}'))
    pg.on('response', lambda r: problems.append(f'{r.status} {r.url}')
          if r.status >= 400 and r.url.startswith(base) and not r.url.endswith('favicon.ico') else None)
    pg.goto(base + path, wait_until='domcontentloaded')
    return pg, problems


with sync_playwright() as p:
    browser = p.chromium.launch(args=['--no-sandbox'], executable_path=os.environ.get('CHROME_PATH') or None)

    # landing page, desktop and phone
    for w, h in ((1280, 900), (390, 844)):
        pg, probs = open_page(browser, 'index.html', w, h)
        pg.wait_for_timeout(2000)
        if pg.evaluate('document.documentElement.scrollWidth > window.innerWidth + 1'):
            errors.append(f'index.html at {w}px: page is wider than the screen')
        errors += [f'index.html at {w}px: {x}' for x in probs]
        pg.close()
    print('ok    landing page, desktop and phone')

    # page views: every page of the PDF is drawn
    for pdf, n in pdf_pages.items():
        reader = os.path.join(os.path.dirname(pdf), 'reader.html').lstrip('./').replace('\\', '/')
        pg, probs = open_page(browser, reader)
        try:
            pg.wait_for_function(f"document.querySelectorAll('.page').length >= {n}", timeout=90000)
            print(f'ok    {reader}: {n} pages drawn')
        except Exception:
            got = pg.evaluate("document.querySelectorAll('.page').length")
            errors.append(f'{reader}: drew {got} of {n} pages')
        errors += [f'{reader}: {x}' for x in probs]
        pg.close()

    # text views: the EPUB opens and shows text
    for pdf in pdf_pages:
        text = os.path.join(os.path.dirname(pdf), 'text.html').lstrip('./').replace('\\', '/')
        pg, probs = open_page(browser, text)
        try:
            pg.wait_for_function("document.getElementById('loading').classList.contains('hidden')", timeout=90000)
            if pg.evaluate("document.getElementById('error').classList.contains('shown')"):
                errors.append(f'{text}: shows "Unable to load the book": ' + pg.inner_text('#error-text'))
            else:
                print(f'ok    {text}: book opened')
        except Exception:
            errors.append(f'{text}: still loading after 90 seconds')
        errors += [f'{text}: {x}' for x in probs]
        pg.close()

    browser.close()
srv.shutdown()

for e in errors: print('FAIL ', e)
print(f'\n{len(errors)} problem(s)')
sys.exit(1 if errors else 0)
