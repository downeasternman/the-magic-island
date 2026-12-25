#!/usr/bin/env python3
import html, json, os, re, uuid, zipfile
from lxml import etree

BASE = "/workspace/the-magic-island"
with open(f"{BASE}/work/chapters.json", "r", encoding="utf-8") as f:
    CHAPTERS = json.load(f)
with open(f"{BASE}/work/notebook.json", "r", encoding="utf-8") as f:
    NOTEBOOK = json.load(f)

PARTS = {
    1: ("Part One", "The Voodoo Rites"),
    2: ("Part Two", "Black Sorcery"),
    3: ("Part Three", "The Tragic Comedy"),
    4: ("Part Four", "Trails Winding"),
}

# 20 Alexander King plates: (num, file, chapter_id, frac_pos, caption)
PLATES = [
    (1,  "plate-01.jpg", "frontispiece", 0.0, "“Here are deep matters, not easily to be dismissed by crying blasphemy.”"),
    (2,  "plate-02.jpg", "p1-c1", 0.18, "“Louis’ face glowed with a light that was not always heavenly.”"),
    (3,  "plate-03.jpg", "p1-c2", 0.35, "“… Dort Dessiles, who was a papaloi.”"),
    (4,  "plate-04.jpg", "p1-c2", 0.85, "“Maman Célie, high priestess of the mysteries.”"),
    (5,  "plate-05.jpg", "p1-c3", 0.30, "“… the mamaloi in a scarlet robe.”"),
    (6,  "plate-06.jpg", "p1-c3", 0.78, "“… blood-maddened, sex-maddened, god-maddened … danced their dark saturnalia.”"),
    (7,  "plate-07.jpg", "p1-c4", 0.50, "“—but marked for death by the Voodoo curse, they died.”"),
    (8,  "plate-08.jpg", "p1-c5", 0.25, "“At the left of the altar were the Rada drums.”"),
    (9,  "plate-09.jpg", "p1-c5", 0.75, "“… and as she sang, she was a daughter doomed to die.”"),
    (10, "plate-10.jpg", "p1-c6", 0.55, "“… they were staring fixedly as entranced mediums stare into crystal globes.”"),
    (11, "plate-11.jpg", "p2-c1", 0.18, "“… Croyance, leading the nine dead men and women.”"),
    (12, "plate-12.jpg", "p2-c2", 0.15, "“… strange tales are told of Voodoo in the boudoir and salon.”"),
    (13, "plate-13.jpg", "p2-c2", 0.58, "“No one dared to stop them, for they were corpses walking in the sunlight.”"),
    (14, "plate-14.jpg", "p2-c3", 0.68, "“Antoine Simone, president of the republic, was active in black sorcery.”"),
    (15, "plate-15.jpg", "p3-c4", 0.36, "“… face mat gold like a Byzantine polychrome.”"),
    (16, "plate-16.jpg", "p4-c2", 0.52, "“… he had to whip her once or twice a year.”"),
    (17, "plate-17.jpg", "p4-c4", 0.65, "“Polynice was smarter than anybody.”"),
    (18, "plate-18.jpg", "p4-c5", 0.58, "“When the combat begins the two owners remain in the ring.”"),
    (19, "plate-19.jpg", "p4-c8", 0.78, "“… She began a dance in rhythm with his.”"),
    (20, "plate-20.jpg", "p4-c10", 0.45, "“… dark mother of mysteries.”"),
]

PHOTOS = [
    (1,  "photo-01.jpg", "Above: Maman Célie, Voodoo Priestess, Seated Behind the Ritual Drums. Below: The Sacrificial Goat."),
    (2,  "photo-02.jpg", "White-robed Chorus of the Voodoo Blood Rite. Note the Central Figures with Flags, Sword, and Gourd Rattles Wound with Snake Vertebrae."),
    (3,  "photo-03.jpg", "Above: Voodoo Hounfort (Mystery-House, or Temple). Below: Altar Inside the Hounfort. Note the Serpent Symbols on the Wall, the Serpent on a Staff, and the Crucifix."),
    (4,  "photo-04.jpg", "Anthropomorphic Figures Painted on Voodoo Temple Walls. Left: The God Legba and the Goddess Ayida Oueddo. Right: The Bloody Ogoun Badagris."),
    (5,  "photo-05.jpg", "Above: A Voodoo Warning. Below: Caco Altar, with a Head Molded of Lead, for Which the Severed Human Head of the Victim Is Substituted."),
    (6,  "photo-06.jpg", "Above: A Legba Voodoo Shrine Where Only Vegetable Sacrifices Are Offered. Below: A Legba Altar with Fruit, Vegetable, and Flower Offerings."),
    (7,  "photo-07.jpg", "Left: The Author Under Protection of Machete and Flag. Right: Maman Célie at the Baptism of the Drums."),
    (8,  "photo-08.jpg", "Above: Egg Used Symbolically in the Voodoo Mysteries. Note the Two Protective Ouanga Packets at Its Right and Left. Below: Corn Meal Traceries Used in the Voodoo Mysteries."),
    (9,  "photo-09.jpg", "“Papa Nebo,” Hermaphroditic Oracle of the Dead, Garbed as Half Man, Half Woman."),
    (10, "photo-10.jpg", "“Papa Nebo,” Flanked by Gouedé Mazacca the Midwife and Gouedé Oussou the Drunken One. These Are Sorceresses Who Use Corpses for Magical Purposes."),
    (11, "photo-11.jpg", "Above: New Grave with Offerings of Food and Water for the Dead. Below: Tomb in the Mountains, with Water Jug and Legba Tree-of-Life Painted Above Niche."),
    (12, "photo-12.jpg", "Left: Garments of a Sorceress’ Son, Hung Above Her New-Made Grave. Right: Girl Wearing a Ouanga Charm—a Small Bag Hung Around Her Neck."),
    (13, "photo-13.jpg", "Soulouque, Crowned King of Haiti and Emperor of the Isles in 1848 Under the Name of Faustin I; The Queen Adelina, Empress Consort of Faustin I."),
    (14, "photo-14.jpg", "Faustin E. Wirkus Crowned King of the Haitian Island of La Gonâve in 1924: A Crown of Modified Tribal African Design Was Constructed of Ribbons, Feathers and Mirrors for the Coronation of King Wirkus."),
    (15, "photo-15.jpg", "Left: A Typical Haitian of Pure African Blood. Right: A Man of La Gonâve. Observe that the African Mode of Cutting the Hair Has Survived Through the Centuries."),
    (16, "photo-16.jpg", "The Queen Ti Meminne, Whom Wirkus Found on La Gonâve and Continued in Power Subject to His Authority."),
]

CSS = """@charset "utf-8";
body {
  font-family: Georgia, "Iowan Old Style", "Palatino Linotype", Palatino, serif;
  line-height: 1.65;
  margin: 0 auto;
  padding: 0 1.2em;
  max-width: 38em;
  color: inherit;
}
h1, h2, h3, h4 {
  font-family: Georgia, "Palatino Linotype", serif;
  font-weight: normal;
  line-height: 1.25;
  page-break-after: avoid;
}
.title-page { text-align: center; margin: 3em 0 2em; }
.title-page .author { letter-spacing: 0.18em; font-size: 0.95em; text-transform: uppercase; margin-bottom: 1.2em; }
.title-page h1 { font-size: 2.3em; letter-spacing: 0.08em; margin: 0.2em 0 0.4em; }
.title-page .subtitle { font-style: italic; font-size: 1.02em; margin: 1.2em 0; }
.title-page .imprint { margin-top: 3em; font-size: 0.85em; letter-spacing: 0.1em; text-transform: uppercase; opacity: 0.8; }
.colophon { font-size: 0.9em; line-height: 1.6; margin: 2.5em 0; }
.colophon p { text-indent: 0; margin: 0.8em 0; }
.dedication { text-align: center; font-style: italic; margin: 5em 1.5em; font-size: 1.15em; line-height: 1.7; }
.part-page { text-align: center; margin: 5em 0 3em; }
.part-label { font-size: 0.95em; letter-spacing: 0.2em; text-transform: uppercase; opacity: 0.75; margin-bottom: 0.6em; }
.part-title { font-size: 2em; letter-spacing: 0.08em; text-transform: uppercase; margin: 0.2em 0; }
.chap-header { text-align: center; margin: 2.4em 0 1.8em; }
.chap-num { font-size: 0.85em; letter-spacing: 0.2em; text-transform: uppercase; opacity: 0.75; margin-bottom: 0.4em; }
.chap-title { font-size: 1.45em; letter-spacing: 0.04em; margin: 0; }
.rule { border: none; border-top: 1px solid currentColor; opacity: 0.25; width: 32%; margin: 1.2em auto; }
p { margin: 0; text-indent: 1.4em; text-align: justify; hyphens: auto; }
p.first { text-indent: 0; }
p.first::first-letter { font-size: 2.6em; float: left; line-height: 0.88; padding-right: 0.12em; padding-top: 0.04em; font-weight: bold; }
p.note-box { text-indent: 0; font-size: 0.9em; border-left: 3px solid currentColor; padding: 0.6em 1em; margin: 1.6em 0; opacity: 0.85; }
p.signoff { text-indent: 0; text-align: right; font-style: italic; margin-top: 1.4em; }
figure.plate, figure.photo {
  margin: 1.8em auto;
  text-align: center;
  page-break-inside: avoid;
}
figure.plate img, figure.photo img {
  max-width: 100%;
  max-height: 82vh;
  height: auto;
  display: block;
  margin: 0 auto;
  border: 1px solid rgba(128,128,128,0.35);
}
figcaption {
  font-size: 0.88em;
  font-style: italic;
  margin-top: 0.65em;
  line-height: 1.45;
  opacity: 0.88;
}
a.noteref {
  font-size: 0.76em;
  vertical-align: super;
  line-height: 0;
  text-decoration: none;
  padding: 0 0.12em;
  font-weight: bold;
}
aside.footnote {
  margin: 1.2em 0 1.6em;
  padding-top: 0.4em;
  border-top: 1px solid rgba(128,128,128,0.22);
}
aside.footnote p { text-indent: 0; margin: 0.55em 0; }
aside.footnote .fn-head { font-weight: bold; font-size: 0.92em; margin-bottom: 0.35em; }
a.backlink { text-decoration: none; margin-left: 0.4em; font-size: 0.88em; }
ul.illus-list { list-style: none; padding: 0; margin: 1.2em 0; }
ul.illus-list li { margin: 0.65em 0; line-height: 1.45; }
nav#toc ol { list-style: none; padding-left: 1.1em; }
nav#toc > ol { padding-left: 0; }
nav#toc li { margin: 0.35em 0; }
.cover-wrap { text-align: center; margin: 0; padding: 0; }
.cover-wrap img { max-width: 100%; max-height: 98vh; height: auto; }
"""

def xhtml_doc(title, body_html, extra_ns=False):
    ns = ' xmlns:epub="http://www.idpf.org/2007/ops"' if extra_ns else ''
    return f"""<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml"{ns} xml:lang="en" lang="en">
<head>
  <meta charset="utf-8"/>
  <title>{html.escape(title)}</title>
  <link rel="stylesheet" type="text/css" href="styles.css"/>
</head>
<body>
{body_html}
</body>
</html>
"""

def final_clean_para(p):
    # Clean the 3 stubborn fragments caught in final audit
    p = p.replace("THE PETRO SACRIFICE ag", "")
    p = p.replace("THE ALTAR OF SKULLS gl ", "")
    p = re.sub(r"^\.\s*\.\s*DEAD MEN WORKING IN THE CANE FIELDS”\s*Prerry", "Pretty", p)
    p = re.sub(r"^\.\s*\.\s*DEAD MEN WORKING IN THE CANE FIELDS”\s*", "", p)
    p = re.sub(r"[ \t]{2,}", " ", p).strip()
    return p

# Index notes per chapter id from NOTEBOOK
notes_by_chap = {}
for b in NOTEBOOK:
    if b["type"] == "note_start":
        cid = f"p{b['part']}-c{b['chap']}"
        notes_by_chap.setdefault(cid, []).append((b["note"], b["id"]))

# Track which note_ids got inline refs vs chapter-end box refs
backlink_target = {}

def render_chapter(ch):
    cid = ch["id"]
    paras = [final_clean_para(p) for p in ch["paragraphs"] if final_clean_para(p)]
    chap_notes = list(notes_by_chap.get(cid, []))
    next_note_idx = 0

    # Plates belonging to this chapter
    chap_plates = [pl for pl in PLATES if pl[2] == cid]
    # Compute insertion paragraph index for each plate
    plate_inserts = {}
    for pl in chap_plates:
        idx = max(1, min(len(paras) - 1, int(round(pl[3] * len(paras)))))
        plate_inserts.setdefault(idx, []).append(pl)

    parts = []
    if ch["num"]:
        parts.append(f'<div class="chap-header"><div class="chap-num">{html.escape(ch["num"])}</div><h2 class="chap-title">{html.escape(ch["title"])}</h2><hr class="rule"/></div>')
    else:
        parts.append(f'<div class="chap-header"><h2 class="chap-title">{html.escape(ch["title"])}</h2><hr class="rule"/></div>')

    for pi, p in enumerate(paras):
        esc = html.escape(p)
        # Wire inline '*' footnote markers to exact Notebook notes
        if "*" in esc and next_note_idx < len(chap_notes):
            def repl(_m):
                nonlocal next_note_idx
                if next_note_idx < len(chap_notes):
                    n_num, n_id = chap_notes[next_note_idx]
                    next_note_idx += 1
                    ref_id = f"ref-{n_id}"
                    backlink_target[n_id] = f"{cid}.xhtml#{ref_id}"
                    return f'<a epub:type="noteref" id="{ref_id}" href="notebook.xhtml#{n_id}" class="noteref">[{n_num}]</a>'
                return ""
            esc = re.sub(r"\s*\*", repl, esc)
        cls = ' class="first"' if pi == 0 else ''
        if cid == "foreword" and pi == len(paras) - 1 and ("September" in p or "New York" in p):
            cls = ' class="signoff"'
        parts.append(f"<p{cls}>{esc}</p>")

        if pi in plate_inserts:
            for num, fname, _, _, cap in plate_inserts[pi]:
                parts.append(
                    f'<figure class="plate" id="plate-{num:02d}">'
                    f'<img src="images/{fname}" alt="{html.escape(cap)}"/>'
                    f'<figcaption>{html.escape(cap)}</figcaption>'
                    f'</figure>'
                )

    # Any remaining notes for this chapter that lacked an OCR'd '*' get a clean Author's Notebook callout
    if next_note_idx < len(chap_notes):
        links = []
        while next_note_idx < len(chap_notes):
            n_num, n_id = chap_notes[next_note_idx]
            next_note_idx += 1
            ref_id = f"ref-{n_id}"
            backlink_target[n_id] = f"{cid}.xhtml#{ref_id}"
            links.append(f'<a epub:type="noteref" id="{ref_id}" href="notebook.xhtml#{n_id}">Note {n_num}</a>')
        parts.append(f'<p class="note-box"><strong>From the Author’s Notebook:</strong> See {", ".join(links)}.</p>')

    return xhtml_doc(f"{ch['num']}: {ch['title']}" if ch['num'] else ch['title'], "\n".join(parts), extra_ns=True)

def render_notebook():
    parts = ['<div class="chap-header"><div class="chap-num">Appendix</div><h2 class="chap-title">From the Author’s Notebook</h2><hr class="rule"/></div>']
    in_aside = False
    cur_note_id = None

    def close_aside():
        nonlocal in_aside, cur_note_id
        if in_aside:
            parts.append("</aside>")
            in_aside = False
            cur_note_id = None

    for b in NOTEBOOK:
        t = b["type"]
        if t == "part":
            close_aside()
            parts.append(f'<h3>{html.escape(b["text"])}</h3>')
        elif t == "chap":
            close_aside()
            parts.append(f'<h4>{html.escape(b["text"])}</h4>')
        elif t == "errata_hdr":
            close_aside()
            parts.append('<hr class="rule"/><h3>Errata &amp; Acknowledgements</h3>')
        elif t == "note_start":
            close_aside()
            nid = b["id"]
            cur_note_id = nid
            in_aside = True
            back = backlink_target.get(nid, f"p{b['part']}-c{b['chap']}.xhtml")
            parts.append(f'<aside epub:type="footnote" class="footnote" id="{nid}">')
            parts.append(f'<div class="fn-head">Note {b["note"]} <a class="backlink" href="{back}" title="Return to chapter">↩</a></div>')
        elif t == "p":
            txt = final_clean_para(b["text"])
            if txt:
                parts.append(f'<p>{html.escape(txt)}</p>')
    close_aside()
    return xhtml_doc("From the Author’s Notebook", "\n".join(parts), extra_ns=True)

# Build all XHTML files in memory
xhtml_files = {}

# Cover page
xhtml_files["cover.xhtml"] = xhtml_doc("Cover", '<div class="cover-wrap"><img src="images/cover.jpg" alt="The Magic Island by W. B. Seabrook (1929)"/></div>')

# Title page
xhtml_files["titlepage.xhtml"] = xhtml_doc("The Magic Island", """<div class="title-page">
  <div class="author">W. B. Seabrook</div>
  <h1>The Magic Island</h1>
  <hr class="rule"/>
  <div class="subtitle">Illustrated with Drawings by Alexander King<br/>and Photographs by the Author</div>
  <div class="imprint">The Literary Guild of America<br/>Harcourt, Brace and Company<br/>New York • 1929</div>
</div>""")

# Frontispiece
pl1 = PLATES[0]
xhtml_files["frontispiece.xhtml"] = xhtml_doc("Frontispiece", f"""<figure class="plate" id="plate-01">
  <img src="images/{pl1[1]}" alt="{html.escape(pl1[4])}"/>
  <figcaption><em>Frontispiece</em> — {html.escape(pl1[4])}</figcaption>
</figure>""")

# Copyright & Public Domain Colophon
xhtml_files["colophon.xhtml"] = xhtml_doc("Edition Note & Colophon", """<div class="colophon">
  <h3>1929 First Edition • Public Domain Digital Release</h3>
  <p>Originally published in New York in 1929 by Harcourt, Brace and Company, Inc., and The Literary Guild of America. Illustrations by Alexander King reproduced by the Knudsen Process. Printed in the United States of America by Quinn &amp; Boden Company, Inc., Rahway, N.J.</p>
  <p><strong>Public Domain Status:</strong> First published in the United States in 1929, this edition—including W. B. Seabrook’s complete text, Alexander King’s twenty full-page drawings, and the author’s sixteen photographic plates—entered the United States public domain on January 1, 2025.</p>
  <p><strong>About This Edition:</strong> Prepared from a 360 PPI archival scan of the 1929 Literary Guild first edition, with full OCR proofing, restored French and Haitian Creole diacritics, all 20 cropped Alexander King drawings placed in their chapters, all 16 author photograph plates rotated upright with transcribed captions, and bi-directional EPUB 3 links connecting the chapters to <em>From the Author’s Notebook</em>.</p>
</div>""")

# Dedication
xhtml_files["dedication.xhtml"] = xhtml_doc("Dedication", '<div class="dedication"><p class="first" style="text-align:center;text-indent:0;">To<br/><strong>MAMAN CÉLIE</strong><br/>for reasons which appear hereafter</p></div>')

# Part divider pages
for pnum, (plabel, ptitle) in PARTS.items():
    xhtml_files[f"part{pnum}.xhtml"] = xhtml_doc(f"{plabel}: {ptitle}", f'<div class="part-page"><div class="part-label">{plabel}</div><hr class="rule"/><h1 class="part-title">{ptitle}</h1></div>')

# Foreword + 25 Chapters (render BEFORE notebook so backlink_target is populated!)
for ch in CHAPTERS:
    xhtml_files[f"{ch['id']}.xhtml"] = render_chapter(ch)

# Author's Notebook
xhtml_files["notebook.xhtml"] = render_notebook()

# Photographic Gallery
photo_html = ['<div class="chap-header"><div class="chap-num">Plates</div><h2 class="chap-title">Photographs by the Author</h2><hr class="rule"/></div>']
for num, fname, cap in PHOTOS:
    photo_html.append(f'<figure class="photo" id="photo-{num:02d}"><img src="images/{fname}" alt="{html.escape(cap)}"/><figcaption><strong>Plate {num}.</strong> {html.escape(cap)}</figcaption></figure>')
xhtml_files["photographs.xhtml"] = xhtml_doc("Photographs by the Author", "\n".join(photo_html))

# List of Drawings
illus_items = []
for num, fname, cid, _, cap in PLATES:
    href = f"{cid}.xhtml#plate-{num:02d}"
    label = "Frontispiece" if num == 1 else f"Drawing {num}"
    illus_items.append(f'<li><a href="{href}"><strong>{label}:</strong> {html.escape(cap)}</a></li>')
xhtml_files["illustrations.xhtml"] = xhtml_doc(
    "List of Drawings by Alexander King",
    '<div class="chap-header"><h2 class="chap-title">List of Drawings by Alexander King</h2><hr class="rule"/></div><ul class="illus-list">\n' + "\n".join(illus_items) + "\n</ul>"
)

# Spine order
SPINE = ["cover.xhtml", "titlepage.xhtml", "frontispiece.xhtml", "colophon.xhtml", "dedication.xhtml", "foreword.xhtml"]
for pnum in (1, 2, 3, 4):
    SPINE.append(f"part{pnum}.xhtml")
    for ch in CHAPTERS:
        if ch["part"] == pnum:
            SPINE.append(f"{ch['id']}.xhtml")
SPINE.extend(["notebook.xhtml", "photographs.xhtml", "illustrations.xhtml"])

# Build nav.xhtml
def build_nav():
    items = [
        '<li><a href="titlepage.xhtml">Title Page</a></li>',
        '<li><a href="frontispiece.xhtml">Frontispiece</a></li>',
        '<li><a href="colophon.xhtml">Edition Note &amp; Colophon</a></li>',
        '<li><a href="dedication.xhtml">Dedication</a></li>',
        '<li><a href="foreword.xhtml">Foreword</a></li>',
    ]
    for pnum, (plabel, ptitle) in PARTS.items():
        sub = []
        for ch in CHAPTERS:
            if ch["part"] == pnum:
                sub.append(f'<li><a href="{ch["id"]}.xhtml">{html.escape(ch["num"])}: {html.escape(ch["title"])}</a></li>')
        items.append(f'<li><a href="part{pnum}.xhtml">{plabel}: {ptitle}</a><ol>' + "".join(sub) + '</ol></li>')
    items.extend([
        '<li><a href="notebook.xhtml">From the Author’s Notebook</a></li>',
        '<li><a href="photographs.xhtml">Photographs by the Author (16 Plates)</a></li>',
        '<li><a href="illustrations.xhtml">List of Drawings by Alexander King (20 Plates)</a></li>',
    ])
    body = '<nav epub:type="toc" id="toc"><h2>Table of Contents</h2><ol>\n' + "\n".join(items) + '\n</ol></nav>'
    return xhtml_doc("Table of Contents", body, extra_ns=True)

xhtml_files["nav.xhtml"] = build_nav()

# Build toc.ncx for older readers / Kobo compatibility
BOOK_UUID = "urn:uuid:7c3a8d9e-1929-4b5a-9c71-6e2f8a1d4b09"
def build_ncx():
    navpoints = []
    play = 1
    def add_np(label, src, children=None):
        nonlocal play
        p = play; play += 1
        ch_xml = "".join(children) if children else ""
        return f'<navPoint id="np-{p}" playOrder="{p}"><navLabel><text>{html.escape(label)}</text></navLabel><content src="{src}"/>{ch_xml}</navPoint>'
    navpoints.append(add_np("Title Page", "titlepage.xhtml"))
    navpoints.append(add_np("Foreword", "foreword.xhtml"))
    for pnum, (plabel, ptitle) in PARTS.items():
        subs = [add_np(f"{ch['num']}: {ch['title']}", f"{ch['id']}.xhtml") for ch in CHAPTERS if ch["part"] == pnum]
        navpoints.append(add_np(f"{plabel}: {ptitle}", f"part{pnum}.xhtml", subs))
    navpoints.append(add_np("From the Author’s Notebook", "notebook.xhtml"))
    navpoints.append(add_np("Photographs by the Author", "photographs.xhtml"))
    navpoints.append(add_np("List of Drawings by Alexander King", "illustrations.xhtml"))
    return f"""<?xml version="1.0" encoding="utf-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta name="dtb:uid" content="{BOOK_UUID}"/>
    <meta name="dtb:depth" content="2"/>
    <meta name="dtb:totalPageCount" content="0"/>
    <meta name="dtb:maxPageNumber" content="0"/>
  </head>
  <docTitle><text>The Magic Island</text></docTitle>
  <navMap>{"".join(navpoints)}</navMap>
</ncx>
"""

def build_opf(is_kepub=False):
    manifest = [
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
        '<item id="css" href="styles.css" media-type="text/css"/>',
        '<item id="cover-img" href="images/cover.jpg" media-type="image/jpeg" properties="cover-image"/>',
    ]
    for fname in SPINE:
        iid = fname.replace(".xhtml", "").replace("-", "_")
        manifest.append(f'<item id="doc_{iid}" href="{fname}" media-type="application/xhtml+xml"/>')
    for num, fname, *_ in PLATES:
        manifest.append(f'<item id="plate_{num:02d}" href="images/{fname}" media-type="image/jpeg"/>')
    for num, fname, *_ in PHOTOS:
        manifest.append(f'<item id="photo_{num:02d}" href="images/{fname}" media-type="image/jpeg"/>')

    spine_items = [f'<itemref idref="doc_{f.replace(".xhtml", "").replace("-", "_")}"/>' for f in SPINE]
    title_str = "The Magic Island (1929 Illustrated Edition)"
    kobo_meta = '<meta property="kobo:version">1.0</meta>' if is_kepub else ""

    return f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="pub-id" xml:lang="en">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="pub-id">{BOOK_UUID}</dc:identifier>
    <dc:title>{html.escape(title_str)}</dc:title>
    <dc:creator id="creator">W. B. Seabrook</dc:creator>
    <meta refines="#creator" property="role" scheme="marc:relators">aut</meta>
    <dc:contributor id="illus">Alexander King</dc:contributor>
    <meta refines="#illus" property="role" scheme="marc:relators">ill</meta>
    <dc:language>en</dc:language>
    <dc:date>1929</dc:date>
    <dc:publisher>Public Domain Digital Edition (1929 Literary Guild / Harcourt, Brace First Edition)</dc:publisher>
    <dc:subject>Haiti</dc:subject>
    <dc:subject>Vodou</dc:subject>
    <dc:subject>Travelogue</dc:subject>
    <dc:subject>Ethnography</dc:subject>
    <dc:description>Unabridged 1929 first edition of W. B. Seabrook’s Haitian travelogue The Magic Island, featuring all 20 drawings by Alexander King, all 16 author photograph plates, and linked notes from the Author’s Notebook.</dc:description>
    <meta property="dcterms:modified">2026-12-25T17:00:00Z</meta>
    <meta name="cover" content="cover-img"/>
    {kobo_meta}
  </metadata>
  <manifest>
    {chr(10).join("    " + m for m in manifest)}
  </manifest>
  <spine toc="ncx">
    {chr(10).join("    " + s for s in spine_items)}
  </spine>
</package>
"""

CONTAINER_XML = """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""

def koboify_xhtml(xml_str):
    """Wrap paragraph/heading/figcaption text in Kobo koboSpan elements cleanly using lxml."""
    parser = etree.XMLParser(remove_blank_text=False)
    root = etree.fromstring(xml_str.encode("utf-8"), parser=parser)
    NS = "http://www.w3.org/1999/xhtml"
    p_idx = 0
    for elem in root.iter(f"{{{NS}}}p", f"{{{NS}}}h1", f"{{{NS}}}h2", f"{{{NS}}}h3", f"{{{NS}}}h4", f"{{{NS}}}figcaption"):
        p_idx += 1
        s_idx = 0
        # Wrap direct text
        if elem.text and elem.text.strip():
            parts = re.split(r"(?<=[.!?])\s+", elem.text)
            elem.text = None
            insert_pos = 0
            for part in parts:
                if not part:
                    continue
                s_idx += 1
                sp = etree.Element(f"{{{NS}}}span")
                sp.set("class", "koboSpan")
                sp.set("id", f"kobo.{p_idx}.{s_idx}")
                sp.text = part + (" " if insert_pos < len(parts) - 1 else "")
                elem.insert(insert_pos, sp)
                insert_pos += 1
        # Wrap tails of child elements (e.g. after <a> noterefs)
        children = list(elem)
        for ch in children:
            if ch.tag == f"{{{NS}}}span" and ch.get("class") == "koboSpan":
                continue
            if ch.tail and ch.tail.strip():
                tail = ch.tail
                ch.tail = None
                s_idx += 1
                sp = etree.Element(f"{{{NS}}}span")
                sp.set("class", "koboSpan")
                sp.set("id", f"kobo.{p_idx}.{s_idx}")
                sp.text = tail
                ch.addnext(sp)
    return '<?xml version="1.0" encoding="utf-8"?>\n' + etree.tostring(root, encoding="unicode")

def write_package(out_path, is_kepub=False):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with zipfile.ZipFile(out_path, "w") as zf:
        # 1. Uncompressed mimetype MUST be first
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", CONTAINER_XML, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/content.opf", build_opf(is_kepub=is_kepub), compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/toc.ncx", build_ncx(), compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/styles.css", CSS, compress_type=zipfile.ZIP_DEFLATED)

        for fname, content in xhtml_files.items():
            if is_kepub and fname not in ("nav.xhtml", "cover.xhtml"):
                content = koboify_xhtml(content)
            zf.writestr(f"OEBPS/{fname}", content, compress_type=zipfile.ZIP_DEFLATED)

        # Images (already compressed JPEGs -> ZIP_STORED or ZIP_DEFLATED; ZIP_DEFLATED is fine)
        zf.write(f"{BASE}/cover.jpg", "OEBPS/images/cover.jpg", compress_type=zipfile.ZIP_STORED)
        for _, fname, *_ in PLATES:
            zf.write(f"{BASE}/assets/plates/{fname}", f"OEBPS/images/{fname}", compress_type=zipfile.ZIP_STORED)
        for _, fname, *_ in PHOTOS:
            zf.write(f"{BASE}/assets/photos/{fname}", f"OEBPS/images/{fname}", compress_type=zipfile.ZIP_STORED)

epub_path = f"{BASE}/editions/The-Magic-Island-1929.epub"
kepub_path = f"{BASE}/editions/The-Magic-Island-1929.kepub.epub"
write_package(epub_path, is_kepub=False)
write_package(kepub_path, is_kepub=True)
print(f"Built EPUB:  {epub_path} ({os.path.getsize(epub_path):,} bytes)")
print(f"Built KEPUB: {kepub_path} ({os.path.getsize(kepub_path):,} bytes)")
print(f"Wired {len(backlink_target)} bi-directional Author's Notebook footnote links.")
