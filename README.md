# The Leigh Household Butler Book

My capstone project at The International Butler Academy (February to April 2026): an operations manual for a fictional family with three homes in New York and Toronto. It has step-by-step standard operating procedures for each home, cleaning standards, scoring guides for staff and vendors, and the daily working documents a butler would use. It received the highest capstone grade in my cohort.

Read it online: https://garrethcline.github.io/leigh-butler-book/ (the site opens on the second edition; the first edition is linked below it)

## How it was written

I wrote the book with AI tools, and the book says so in its front matter. I set the household, the structure and the standards, and gave the AI my course notes and research. The AI drafted, formatted and illustrated sections, and I checked and edited them. The web reader in this repository was built the same way.

## Files

- `index.html`: the landing page.
- `reader.html`: the page view. It shows `Leigh_Butler_Book.pdf` with PDF.js (included in `lib/pdfjs`, Apache 2.0 license), with zoom, search, a clickable contents list, and it remembers where you stopped.
- `text.html`: the text view. It opens the EPUB with epub.js and JSZip (loaded from public CDNs) and reflows the text to fit the screen.
- `Leigh_Butler_Book.pdf`: the book as a 220-page US Letter PDF in its eight chapters (cover, front matter numbered i–vi, chapters numbered 1–213), set in Garamond with 1-inch margins, running headers, and clickable contents and index entries with page numbers.
- `Leigh_Butler_Book.epub`: the book.

## Second Edition (2026)

After the internship I wrote a second edition of the book (version 2.3, 556 pages): every procedure, card, schedule and record a butler works from, with every SOP under formal document control. It was written the same way, with AI tools, and checked by independent AI raters against the course's grading criteria.

- `second-edition/reader.html` and `second-edition/text.html`: the same page view and text view, for this edition.
- `second-edition/Leigh_Butler_Book_Second_Edition.pdf` and `.epub`: the book.

## Testing and deployment

Every push to `main` and every pull request runs `.github/workflows/site.yml`:

1. Test, on the self-hosted WSL runner (labels `self-hosted`, `Linux`): `tests/check_site.py` crawls the site from `index.html` and checks every link, asset and book file, one version across all pages, each PDF's page count against the landing page, and each EPUB's structure. `tests/browser_check.py` opens the site in Chromium: the landing page on desktop and phone, every page of each PDF in the page view, and each EPUB in the text view.
2. Deploy to GitHub Pages, only from `main` and only after the tests pass.
3. Check the live site: `tests/live_check.py` waits until the live site serves the new version, then checks every page and file on it.

Pages has to publish from the workflow: Settings, Pages, Build and deployment, Source: GitHub Actions.

## Updates

GitHub Pages lets browsers keep a page for 10 minutes. Each page checks `version.json` without the cache and reloads once if the site has changed, and the book files are fetched with the same version tag. After changing the site, change the version in `version.json` and in `SITE_VERSION` at the top of each page to the same new value.

To run it on your own computer, serve the folder with any static web server (for example `python -m http.server`) and open `index.html`. Opening the files directly may not work, because the readers fetch the book over HTTP.

The Leigh family, their staff and their homes are invented. Some brands and service providers named in the book are real.

Garreth Cline, 2026
