---
name: read-doc
description: Read an entire document (PDF, DOC, DOCX) without missing anything, including images, diagrams, and screenshots, then report its requirements, contradictions, and gaps. Use when asked to read, understand, or analyze a document thoroughly; not for a quick lookup of one fact or for spreadsheets.
---

- Run `python3 -I <this skill's directory>/scripts/prepare.py <file> <new-empty-work-dir>` (needs `pdftotext`, `pdftoppm`, `pdfimages`, `pdfinfo`, `soffice`, and Python Pillow; if one is missing, report it and install only with user approval). Use a temp work dir, never the document's folder. It writes:
  - `document.docx`, `document.pdf`: both formats; `text.txt`: full text with `=== PAGE n` markers.
  - `notes.txt`: Word comments, footnotes, endnotes, headers, footers, and tracked deletions, when present.
  - `stacks/`: every distinct embedded image at readable size, labeled with its number and pages; `images.txt` lists the same mapping.
  - `sheets/`: overview of all pages, 8 per sheet; `pages/`: each page alone.
- Read all of it yourself: `text.txt` and `notes.txt` in chunks small enough that no output is truncated, then every file in `stacks/` and `sheets/`. Never sample, skip "similar" screenshots, or delegate the reading; a subagent summary is not evidence.
- Open the page in `pages/` when a sheet shows a diagram, table, or annotation that is neither in `text.txt` nor legible in `stacks/`, and for every page listed under `low-text pages` (likely scanned). If still illegible, re-render that page at a higher resolution with `pdftoppm -r` or crop the original in `images/`.
- Explain every `missing in docx` / `extra in docx` character difference the script prints; the check counts characters, so it does not prove order. For Word sources, header/footer text repeated per page (see `notes.txt`), automatic numbering, and bullet glyphs are expected in `missing in docx`. Treat the PDF as the reference when the source is a PDF, and the DOCX when the source is Word.
- Compare each image with the surrounding text: record limits, required fields, statuses, buttons, and warnings that appear only in the image, and every place where image and text disagree.
- Follow the links (the script prints embedded and written ones; also check those visible only in images) and referenced attachments that can add requirements. List each one that could not or may not be opened; never fill in its content.
- Report, citing section or page for every item:
  1. Coverage: pages, images, and diagrams read; what could not be read; the document's version or date.
  2. Main content, with every requirement, condition, exception, and required order.
  3. Details found only in images.
  4. Contradictions and unclear points, separating what the document states from your own inference.
  5. When the conversation has a related task: what the document changes for it, including corrections to earlier statements of yours.
- Save the DOCX beside the original only when the user asked for the conversion, under a short English name, without overwriting an existing file.
