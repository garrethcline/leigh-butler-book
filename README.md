# The Leigh Household Butler Book

My capstone project at The International Butler Academy (February to April 2026): an operations manual for a fictional family with three homes in New York and Toronto. It has step-by-step standard operating procedures for each home, cleaning standards, scoring guides for staff and vendors, and the daily working documents a butler would use. It received the highest capstone grade in my cohort.

Read it online: https://garrethcline.github.io/leigh-butler-book/

## How it was written

I wrote the book with AI tools, and the book says so in its front matter. I set the household, the structure and the standards, and gave the AI my course notes and research. The AI drafted, formatted and illustrated sections, and I checked and edited them. The web reader in this repository was built the same way.

## Files

- `index.html`: the landing page.
- `reader.html`: the page view. It shows `Leigh_Butler_Book.pdf` with PDF.js (included in `lib/pdfjs`, Apache 2.0 license), with zoom, search, a clickable contents list, and it remembers where you stopped.
- `text.html`: the text view. It opens the EPUB with epub.js and JSZip (loaded from public CDNs) and reflows the text to fit the screen.
- `Leigh_Butler_Book.pdf`: the book as a 220-page US Letter PDF in its eight chapters (cover, front matter numbered i–vi, chapters numbered 1–213), set in Garamond with 1-inch margins, running headers, and clickable contents and index entries with page numbers.
- `Leigh_Butler_Book.epub`: the book.

## Concise Edition (2026)

After the internship I wrote a second edition of the book, with every SOP under formal document control. The Concise Edition in `concise/` is that second edition with the background sections left out. It keeps every procedure, card, schedule and record a butler works from, in 478 pages. It was written the same way, with AI tools, and checked by independent AI raters against the course's grading criteria.

- `concise/reader.html` and `concise/text.html`: the same page view and text view, for this edition.
- `concise/Leigh_Butler_Book_Concise_Edition.pdf` and `.epub`: the book.

To run it on your own computer, serve the folder with any static web server (for example `python -m http.server`) and open `index.html`. Opening the files directly may not work, because the readers fetch the book over HTTP.

The Leigh family, their staff and their homes are invented. Some brands and service providers named in the book are real.

Garreth Cline, 2026
