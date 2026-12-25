# The Magic Island (1929) — W. B. Seabrook

<p align="center">
  <img src="cover.jpg" alt="The Magic Island (1929) Cover" width="320"/>
</p>

An unabridged, publication-grade public-domain digital edition of **W. B. Seabrook’s *The Magic Island*** (1929 Literary Guild / Harcourt, Brace first edition)—the famous Haitian travelogue and ethnography that introduced the word **“zombie”** to English popular culture.

## Downloads & Online Reader

- **Read Online:** [In-Browser EPUB 3 Reader](https://downeasternman.github.io/the-magic-island/reader.html) (Dark / Sepia / Light themes, footnote popups, keyboard navigation, saved reading progress)
- **Edition Showcase & Gallery:** [Landing Page](https://downeasternman.github.io/the-magic-island/)
- **EPUB 3 (Apple Books, Kindle Send-to-Kindle, Calibre, Thorium, etc.):** [`editions/The-Magic-Island-1929.epub`](editions/The-Magic-Island-1929.epub) (9.14 MB)
- **Kobo KEPUB:** [`editions/The-Magic-Island-1929.kepub.epub`](editions/The-Magic-Island-1929.kepub.epub) (9.16 MB)

## What’s Inside

- **Complete 1929 First-Edition Text (103,000+ words):**
  - Title Page, 1929 Colophon, Dedication (*To Maman Célie*), and Foreword (New York, September 1928)
  - **Part One: The Voodoo Rites** (Chapters I–VI)
  - **Part Two: Black Sorcery** (Chapters I–IV, including *“… Dead Men Working in the Cane Fields”*)
  - **Part Three: The Tragic Comedy** (Chapters I–V)
  - **Part Four: Trails Winding** (Chapters I–X)
  - **From the Author’s Notebook** (53-page appendix of notes, Creole linguistics, and sources, plus Errata and Acknowledgements)
- **All 20 Original Drawings by Alexander King:** Extracted from a 360 PPI archival scan, auto-cropped, cleaned, and placed in their exact chapters with original captions.
- **All 16 Author Photograph Plates:** Extracted, rotated upright (8 landscape plates corrected), cropped, and presented in a dedicated Photographic Gallery with verified original captions.
- **Bi-Directional EPUB 3 Footnotes:** All 29 notes in *From the Author’s Notebook* are linked directly from their chapters (`epub:type="noteref"` ↔ `epub:type="footnote"`).

## Public Domain Status

First published in the United States in 1929 by Harcourt, Brace and Company, Inc., and The Literary Guild of America. W. B. Seabrook’s text, Alexander King’s twenty drawings, and the author’s sixteen photographic plates entered the **United States public domain on January 1, 2025**.

## Reproducibility

Build and validation scripts are included in `scripts/`:
- `scripts/render_art.py` & `scripts/process_art.py` — Plate and photograph extraction/cropping
- `scripts/build_cover.py` — 1000×1500 cover generator
- `scripts/build_corpus.py` — Page-by-page extraction, running-header stripping, and OCR proofing
- `scripts/build_epub.py` — EPUB 3 + Kobo KEPUB packager
- `scripts/validate.py` — ZIP, XML (`lxml.etree`), manifest/spine, and internal link validator
