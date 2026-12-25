#!/usr/bin/env python3
import json, os, re, collections

with open("/workspace/the-magic-island/work/raw_layout.txt", "r", encoding="utf-8") as f:
    PAGES = f.read().split("\x0c")[:-1]

assert len(PAGES) == 416

SKIP_PAGES = {
    25, 26, 39, 40, 47, 48, 57, 58, 67, 68, 77, 78, 87, 88, 97, 98,
    107, 108, 112, 113, 114, 117, 118, 129, 130, 137, 138, 153, 154,
    166, 167, 168, 197, 198, 212, 213, 214, 235, 236, 253, 254, 263, 264,
    297, 298, 329, 330, 337, 338,
    *range(365, 381),
}

SECTIONS = [
    {"id": "foreword", "part": 0, "num": "", "title": "Foreword", "pages": list(range(19, 21))},
    {"id": "p1-c1", "part": 1, "num": "Chapter I", "title": "Secret Fires", "pages": list(range(23, 34))},
    {"id": "p1-c2", "part": 1, "num": "Chapter II", "title": "The Way Is Opened and Closed", "pages": list(range(34, 50))},
    {"id": "p1-c3", "part": 1, "num": "Chapter III", "title": "The Petro Sacrifice", "pages": list(range(50, 71))},
    {"id": "p1-c4", "part": 1, "num": "Chapter IV", "title": "The “Ouanga” Charm", "pages": list(range(71, 82))},
    {"id": "p1-c5", "part": 1, "num": "Chapter V", "title": "Goat-Cry Girl-Cry", "pages": list(range(82, 102))},
    {"id": "p1-c6", "part": 1, "num": "Chapter VI", "title": "The God Incarnate", "pages": list(range(102, 112))},
    {"id": "p2-c1", "part": 2, "num": "Chapter I", "title": "The Altar of Skulls", "pages": list(range(115, 128))},
    {"id": "p2-c2", "part": 2, "num": "Chapter II", "title": "“… Dead Men Working in the Cane Fields”", "pages": list(range(128, 144))},
    {"id": "p2-c3", "part": 2, "num": "Chapter III", "title": "Toussel’s Pale Bride", "pages": list(range(144, 157))},
    {"id": "p2-c4", "part": 2, "num": "Chapter IV", "title": "Celestine with a Silver Dish", "pages": list(range(157, 166))},
    {"id": "p3-c1", "part": 3, "num": "Chapter I", "title": "A Blind Man Walking on Eggs", "pages": list(range(169, 176))},
    {"id": "p3-c2", "part": 3, "num": "Chapter II", "title": "A Nymph in Bronze", "pages": list(range(176, 184))},
    {"id": "p3-c3", "part": 3, "num": "Chapter III", "title": "“The Truth Is a Beautiful Thing”", "pages": list(range(184, 192))},
    {"id": "p3-c4", "part": 3, "num": "Chapter IV", "title": "“Ladies and Gentlemen, the President!”", "pages": list(range(192, 206))},
    {"id": "p3-c5", "part": 3, "num": "Chapter V", "title": "But the Truth Becomes Somewhat Tangled", "pages": list(range(206, 212))},
    {"id": "p4-c1", "part": 4, "num": "Chapter I", "title": "The White King of La Gonâve", "pages": list(range(215, 229))},
    {"id": "p4-c2", "part": 4, "num": "Chapter II", "title": "The Black Queen’s Court", "pages": list(range(229, 240))},
    {"id": "p4-c3", "part": 4, "num": "Chapter III", "title": "A Torn Scrap of Paper", "pages": list(range(240, 249))},
    {"id": "p4-c4", "part": 4, "num": "Chapter IV", "title": "Portrait of a “Gros Nègre”", "pages": list(range(249, 255))},
    {"id": "p4-c5", "part": 4, "num": "Chapter V", "title": "“Polynice and His White”", "pages": list(range(255, 269))},
    {"id": "p4-c6", "part": 4, "num": "Chapter VI", "title": "The “Danse Congo”", "pages": list(range(269, 277))},
    {"id": "p4-c7", "part": 4, "num": "Chapter VII", "title": "“No White Man Could Be as Dumb as That”", "pages": list(range(277, 289))},
    {"id": "p4-c8", "part": 4, "num": "Chapter VIII", "title": "Portrait of a Scientist", "pages": list(range(289, 299))},
    {"id": "p4-c9", "part": 4, "num": "Chapter IX", "title": "Morne La Selle Adventure", "pages": list(range(299, 322))},
    {"id": "p4-c10", "part": 4, "num": "Chapter X", "title": "The Soul of Haiti", "pages": list(range(322, 337))},
]

HEADER_KWS = [
    "THE VOODOO RITES", "BLACK SORCERY", "THE TRAGIC COMEDY", "TRAILS WINDING",
    "FROM THE AUTHOR", "NOTES ON PART", "SECRET FIRES", "THE WAY IS OPENED",
    "THE PETRO SACRIFICE", "OUANGA", "GOAT-CRY", "THE GOD INCARNATE",
    "THE ALTAR OF SKULLS", "DEAD MEN WORKING", "TOUSSEL", "CELESTINE",
    "BLIND MAN", "NYMPH IN BRONZE", "BEAUTIFUL THING", "THE PRESIDENT",
    "SOMEWHAT TANGLED", "WHITE KING", "BLACK QUEEN", "SCRAP OF PAPER",
    "GROS NEGRE", "POLYNICE", "DANSE CONGO", "AS DUMB AS THAT",
    "SCIENTIST", "MORNE LA SELLE", "SOUL OF HAITI", "THE TRUTH BECOMES"
]

def is_running_header(line):
    s = line.strip()
    if not s:
        return False
    if any(kw in s.upper() for kw in HEADER_KWS) and len(s) < 70:
        # Verify it is mostly uppercase or has a page number
        ups = sum(1 for c in s if c.isupper())
        lows = sum(1 for c in s if c.islower())
        if ups >= 6 and ups > lows * 2:
            return True
    if re.match(r"^\d{1,3}\.?\s+[A-Z“”‘’«»\s\-.,!?:;\x27]+$", s):
        return True
    if re.match(r"^[A-Z“”‘’«»\s\-.,!?:;\x27]+\s+\d{1,3}\.?$", s):
        return True
    return False

def is_page_num_line(line):
    return bool(re.match(r"^\s*[\dI]{1,3}\.?\s*$", line) and re.search(r"\d", line))

def is_appendix_foot_line(line):
    s = line.strip()
    return bool(re.match(r"^[\d*\s]*See\s+Appendix\b", s, re.I))

REPLACEMENTS = [
    ("““", "“"), ("””", "”"), ("’’", "”"), ("‘“", "“"), ("’”", "”"),
    ("\x27\x27", "”"), ("\x60\x60", "“"), ("\x27”", "”"), ("’\x27", "”"),
    ("¢he ", "the "), ("¢he.", "the."), ("¢he;", "the;"), ("¢he,", "the,"),
    ("¢ablettes", "tablettes"), ("¢i ", "ci "), ("a¢on", "açon"),
    ("¢wnnelle", "tonnelle"), ("¢a ", "ça "), ("¢a?", "ça?"), ("¢a!", "ça!"),
    ("papalo¢", "papaloi"), ("papaloZ", "papaloi"), ("#amaloé", "mamaloi"),
    ("sazaloi", "mamaloi"), ("zamaloé", "mamaloi"), ("amalot ", "mamaloi "),
    ("papaloy", "papaloi"), ("¢lairin", "clairin"), ("¢/aérin", "clairin"),
    ("fran¢aise", "française"), ("¢é pé vini", "té pé vini"), ("¢/éssage", "clissage"),
    ("z7zga", "zinga"), ("z¢mga", "zinga"), ("c@urs-de-beuf", "cœurs-de-bœuf"),
    ("@dHaite", "d’Haïti"), ("a¢ h.p.m.", "à 4 h. p.m."), ("T7ens!", "Tiens!"),
    ("Crest la pleine", "C’est la pleine"), ("Ti S6n", "Ti Sôn"),
    ("1909g", "1909"), ("1am ", "I am "), ("It 2s a god", "It is a god"),
    ("bow]", "bowl"), ("bowl]", "bowl"), ("Pé#it, pétet", "Pétit, pétit"),
    ("Colonel xX", "Colonel X"), ("Pointe-aRacquette", "Pointe-à-Raquette"),
    ("prisonerstripes", "prisoner-stripes"), ("#’r aller", "t’aller"),
    ("Of aléstisies Ze", "of Jesus."),
    ("Sacré Cceur", "Sacré Cœur"), ("Sacré-Cceur", "Sacré-Cœur"),
    ("Cceur", "Cœur"), ("cceur", "cœur"), ("papéer-maché", "papier-mâché"),
    ("Portau-Prince", "Port-au-Prince"), ("Nouwvelliste", "Nouvelliste"),
    ("cute des morts", "culte des morts"), ("bloodsacrificial", "blood-sacrificial"),
    ("Maman Celie", "Maman Célie"), ("Papa Theodore", "Papa Théodore"),
    ("La Gonave", "La Gonâve"), ("Cap Haitien", "Cap Haïtien"),
    ("gros négre", "gros nègre"), ("gros negre", "gros nègre"), ("Gros Negre", "Gros Nègre"),
    ("Petionville", "Pétionville"), ("Leonce Borno", "Léonce Borno"), ("Lfonce Borno", "Léonce Borno"),
    ("AngloSaxon", "Anglo-Saxon"), ("AntoineSimone", "Antoine Simone"),
    ("J have ", "I have "), ("J was ", "I was "), ("J saw ", "I saw "), ("J am ", "I am "),
    ("J had ", "I had "), ("J could ", "I could "), ("J did ", "I did "), ("J know ", "I know "),
    ("J think ", "I think "), ("J shall ", "I shall "), ("J should ", "I should "), ("J would ", "I would "),
    ("J felt ", "I felt "), ("J asked ", "I asked "), ("J told ", "I told "), ("J went ", "I went "),
    ("J said ", "I said "), (" IJ ", " I "), ("“IJ ", "“I "),
    ("Noy. 1, 1928", "Nov. 1, 1928"), ("W 25.8:", "W. B. S."), ("WB. oe", "W. B. S."),
    ("a-tatted", "a-tat-tat"),
    ("I am | told", "I am told"), ("of the | word", "of the word"), ("living | body", "living body"),
    ("sacred | crocodile", "sacred crocodile"), ("| think", "I think"), ("[ tiptoed", "I tiptoed"),
    ("with- | out", "without"), ("crowd- _ ing", "crowding"), ("tast_ ing", "tasting"),
    ("cham- » pagne", "champagne"), ("a _professional", "a professional"), ("un _bambou", "un bambou"),
    ("may ~ be", "may be"), ("anybody, _ Some", "anybody. Some"), ("con-tents |", "content."),
    ("do it. }", "do it."), ("»", ""), ("«", ""), ("®", ""),
    ("masonry%", "masonry."), ("2.6%:", ""), ("execution.) 1p", "execution.)"),
    ("THE PETRO SACRIFICE ag", ""), ("THE ALTAR OF SKULLS gl ", ""),
    (". . DEAD MEN WORKING IN THE CANE FIELDS” Prerry", "Pretty"),
    (". . DEAD MEN WORKING IN THE CANE FIELDS” ", ""),
    (" — ", "—"), ("— ", "—"), (" —", "—"),
]

def clean_ocr_text(text):
    for a, b in REPLACEMENTS:
        text = text.replace(a, b)
    opening_fixes = [
        (r"^Louts,", "Louis,"),
        (r"^Frnatry\b", "Finally"),
        (r"^Own the afternoon", "On the afternoon"),
        (r"^Ir Maman Célie", "If Maman Célie"),
        (r"^\. \. DEAD MEN WORKING IN THE CANE FIELDS”\s*", ""),
        (r"^Prerry\b", "Pretty"),
        (r"^Wuar proportion", "What proportion"),
        (r"^Tue chastely", "The chastely"),
        (r"^Tue night", "The night"),
        (r"^Tue leading", "The leading"),
        (r"^ConsTanT\b", "Constant"),
        (r"^Ir was a clear", "It was a clear"),
        (r"^I HAVE seen", "I have seen"),
        (r"^WHEN my city", "When my city"),
        (r"^g2 took\b", "it took"),
        (r"^8In The Bacchae", "Note: In The Bacchae"),
        (r"^21t is a historical fact", "Note: It is a historical fact"),
        (r"^1Fred Baker,", "Note: Fred Baker,"),
    ]
    for pat, rep in opening_fixes:
        text = re.sub(pat, rep, text)
    # Fix stray punctuation spaces
    text = re.sub(r"\s+([,;!?])", r"\1", text)
    text = re.sub(r"([a-z])\s+\.", r"\1.", text)
    text = re.sub(r"\s+[|}_=]\s+", " ", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()

# Strict word-boundary compound prefixes that legitimately keep a hyphen across line breaks
HYPHEN_KEEP = re.compile(r"\b(Port-au|Port|Cul-de|well|self|half|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|non|ex|semi|anti|all|one|two|three|four|five|six|seven|eight|nine|ten|so|mid|black|white|red|blue|dark|light|high|low|long|short|old|new|good|ill|full|blood|god|goat|girl|man|woman|hand|foot|head|eye|face|heart|night|day|moon|sun|fire|water|earth|wood|stone|iron|gold|silver|palm|cane|drum|snake|dead|living|magic|voodoo|creole|french|american|haitian|african|native|mountain|jungle|island|village|house|room|door|wall|floor|table|chair|bed|tree|leaf|flower|fruit|food|rum|wine|salt|oil|wax|cloth|silk|robe|coat|hat|shoe|ring|cross|star|bell|horn|pipe|knife|sword|gun|whip|rope|chain|bag|box|pot|jar|cup|dish|bowl|plate|skull|bone|grave|tomb|spirit|soul|mind|dream|sleep|death|life|love|hate|fear|joy|pain|cry|song|dance|chant|prayer|charm|spell|curse|rite|feast|king|queen|chief|priest|doctor|master|slave|servant|boy|child|son|daughter|mother|father|brother|sister|wife|husband|friend|guest|stranger|neighbor|people|crowd|mob|army|guard|police|marine|officer|soldier|general|president|minister|judge|lawyer|writer|author|book|page|word|name|voice|sound|noise|beat|rhythm|step|way|path|trail|road|street|town|city|bay|sea|river|lake|hill|peak|valley|plain|field|garden|yard|gate|fence|bridge|boat|ship|car|horse|mule|dog|cat|cock|hen|bird|bat|owl|frog|toad|fish|crab|ant|bee|fly|worm|bright|far|middle|straw|mud|bare|wide|matter|coal|home|Morne|consul|dining|match|social|drawing|Alice|monkey|flat|near|sixteenth|he|she|tom|conch|gourd|papier|sacré|sacre|grand|great|sweet|bitter|heavy|soft|hard|cold|hot|warm|cool|dry|wet|deep|shallow|thick|thin|big|little|small|large|young|tiny|huge|broad|narrow|steep|rough|smooth|sharp|dull|clean|dirty|pure|raw|wild|tame|free|open|closed|empty|quiet|still|loud|slow|fast|quick|swift|sudden|strange|weird|queer|odd|curious|simple|plain|real|true|false|fake|mock|pseudo|quasi|ultra|super|hyper|sub|inter|trans|cross|over|under|out|up|down|back|side|front|end|top|bottom|left|right|north|south|east|west|first|second|third|last|next|other|every|many|much|more|most|less|least|best|worst|better|worse|ever|never|always|often|seldom|almost|nearly|quite|rather|very|too|just|only|even|still|yet)-$", re.I)

def join_lines(segs):
    joined = ""
    for seg in segs:
        if not joined:
            joined = seg
        elif joined.endswith("-") and not joined.endswith("--") and not joined.endswith("—"):
            if HYPHEN_KEEP.search(joined):
                joined = joined + seg
            else:
                joined = joined[:-1] + seg
        else:
            joined = joined + " " + seg
    return joined

def extract_section(sec):
    paras = []
    cur = []
    notes_seen = []

    def flush():
        nonlocal cur
        if cur:
            cleaned = clean_ocr_text(join_lines(cur))
            # Drop pure noise single-token OCR lines like "/\"
            if cleaned and cleaned not in ("/\\", "J , =100", "[oo I -", "II5"):
                paras.append(cleaned)
            cur = []

    for idx_in_sec, pno in enumerate(sec["pages"]):
        if pno in SKIP_PAGES:
            continue
        raw = PAGES[pno - 1]
        lines = raw.splitlines()
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        if not lines:
            continue

        if idx_in_sec == 0:
            while lines and (
                lines[0].strip().startswith(("Chapter ", "CHAPTER ", "Foreword", "FOREWORD"))
                or (len(lines[0].strip()) < 55 and lines[0].strip() == lines[0].strip().upper() and not re.search(r"[a-z]{3,}", lines[0]))
                or lines[0].strip() in ("ce", "$9?", ". . DEAD", "MEN", "FIELDS”", "THE", "“OUANGA’", "CHARM", "TOUSSEL’S", "PALE", "BRIDE", "PORTRAIT", "OF A “GROS NEGRE”’", "“NO WHITE", "MAN", "COULD", "BE AS DUMB", "AS THAT”", "“DANSE CONGO”")
            ):
                lines.pop(0)
            while lines and not lines[0].strip():
                lines.pop(0)
        else:
            while lines and is_running_header(lines[0]):
                lines.pop(0)
                while lines and not lines[0].strip():
                    lines.pop(0)

        while lines and (is_page_num_line(lines[-1]) or is_appendix_foot_line(lines[-1]) or not lines[-1].strip()):
            if is_appendix_foot_line(lines[-1]):
                notes_seen.append((pno, lines[-1].strip()))
            lines.pop()

        cleaned_lines = []
        for l in lines:
            if is_running_header(l):
                continue
            m = re.search(r"\s*([\d*]\s*See\s+Appendix,\s*page\s*\d+\.?)$", l)
            if m:
                notes_seen.append((pno, m.group(1).strip()))
                l = l[:m.start()]
            elif is_appendix_foot_line(l):
                notes_seen.append((pno, l.strip()))
                continue
            cleaned_lines.append(l)

        indents = [len(l) - len(l.lstrip(" ")) for l in cleaned_lines if len(l.strip()) > 35]
        base_indent = min(indents) if indents else 0

        for li, l in enumerate(cleaned_lines):
            if not l.strip():
                continue
            indent = len(l) - len(l.lstrip(" "))
            s = l.strip()
            if indent >= base_indent + 2 and not (idx_in_sec == 0 and li == 0):
                flush()
            cur.append(s)

    flush()
    return {"id": sec["id"], "part": sec["part"], "num": sec["num"], "title": sec["title"], "paragraphs": paras, "notes_seen": notes_seen}

chapters = [extract_section(s) for s in SECTIONS]

# Now extract From the Author Notebook (PDF pp. 339-364 + 381-406)
NB_PAGES = list(range(339, 365)) + list(range(381, 407))
nb_lines = []
for pno in NB_PAGES:
    raw = PAGES[pno - 1]
    lines = raw.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    if pno == 339:
        # Skip title "From the Author's Notebook"
        while lines and lines[0].strip().startswith(("From", "the Author")):
            lines.pop(0)
    else:
        while lines and (is_running_header(lines[0]) or re.match(r"^\s*\d{3}\.?\s+FROM\s+THE", lines[0]) or re.match(r"^\s*NOTES\s+ON\s+PART", lines[0])):
            lines.pop(0)
            while lines and not lines[0].strip():
                lines.pop(0)
    while lines and (is_page_num_line(lines[-1]) or not lines[-1].strip()):
        lines.pop()
    indents = [len(l) - len(l.lstrip(" ")) for l in lines if len(l.strip()) > 35]
    base_indent = min(indents) if indents else 0
    for l in lines:
        if not l.strip() or is_running_header(l):
            continue
        nb_lines.append((pno, len(l) - len(l.lstrip(" ")) >= base_indent + 2, l.strip()))

# Parse Notebook into structured blocks: part headings, chapter headings, numbered notes, and errata
notebook_blocks = []
cur_segs = []
cur_part = 1
cur_chap = 1
cur_note = None

def flush_nb():
    global cur_segs
    if cur_segs:
        txt = clean_ocr_text(join_lines(cur_segs))
        if txt:
            notebook_blocks.append({"type": "p", "part": cur_part, "chap": cur_chap, "note": cur_note, "text": txt})
        cur_segs = []

ROMAN_MAP = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6}
part2_added = False
for pno, is_indented, s in nb_lines:
    if pno >= 391 and not part2_added:
        flush_nb()
        cur_part = 2
        part2_added = True
        notebook_blocks.append({"type": "part", "part": 2, "text": "Notes on Part Two: Black Sorcery"})
    if re.match(r"^NOTES\s+ON\s+PART\s+ONE$", s, re.I):
        flush_nb()
        cur_part = 1
        notebook_blocks.append({"type": "part", "part": 1, "text": "Notes on Part One: The Voodoo Rites"})
        continue
    if re.match(r"^NOTES\s+ON\s+PART\s+TWO$", s, re.I):
        flush_nb()
        cur_part = 2
        notebook_blocks.append({"type": "part", "part": 2, "text": "Notes on Part Two: Black Sorcery"})
        continue
    m_ch = re.match(r"^CHAPTER[,.]?\s+(I|II|III|IV|V|VI)\b", s)
    if m_ch:
        flush_nb()
        cur_chap = ROMAN_MAP[m_ch.group(1)]
        cur_note = None
        notebook_blocks.append({"type": "chap", "part": cur_part, "chap": cur_chap, "text": f"Chapter {m_ch.group(1)}"})
        continue
    if re.match(r"^ERRATA$", s):
        flush_nb()
        cur_note = None
        notebook_blocks.append({"type": "errata_hdr", "text": "Errata & Acknowledgements"})
        continue
    m_note = re.match(r"^([1-9])\.\s+(.*)$", s)
    if m_note and is_indented:
        flush_nb()
        cur_note = int(m_note.group(1))
        notebook_blocks.append({"type": "note_start", "part": cur_part, "chap": cur_chap, "note": cur_note, "id": f"note-p{cur_part}c{cur_chap}-n{cur_note}"})
        cur_segs.append(m_note.group(2))
        continue
    if is_indented:
        flush_nb()
    cur_segs.append(s)
flush_nb()

with open("/workspace/the-magic-island/work/chapters.json", "w", encoding="utf-8") as f:
    json.dump(chapters, f, ensure_ascii=False, indent=2)
with open("/workspace/the-magic-island/work/notebook.json", "w", encoding="utf-8") as f:
    json.dump(notebook_blocks, f, ensure_ascii=False, indent=2)

ch_words = sum(sum(len(p.split()) for p in ch["paragraphs"]) for ch in chapters)
nb_words = sum(len(b["text"].split()) for b in notebook_blocks if b["type"] == "p")
note_ids = [b["id"] for b in notebook_blocks if b["type"] == "note_start"]
print(f"Chapters: {len(chapters)} sections, {ch_words:,} words")
print(f"Notebook: {len(notebook_blocks)} blocks, {nb_words:,} words, {len(note_ids)} numbered notes")
print("Note IDs:", note_ids)

# Final anomaly check on chapters
all_ch = "\n".join(p for ch in chapters for p in ch["paragraphs"])
weird = collections.Counter(re.findall(r"[^A-Za-z0-9\s.,;:!?\x27\x22\-—–()&*éèêëàâäîïôöùûüçœæÉÈÊËÀÂÄÎÏÔÖÙÛÜÇŒÆ“”‘’…°/$\[\]]", all_ch))
print("Remaining weird chars in chapters:", weird.most_common(15))
hdr_hits = [p[:70] for ch in chapters for p in ch["paragraphs"] if re.search(r"\b(THE VOODOO RITES|BLACK SORCERY|THE PETRO SACRIFICE|THE ALTAR OF SKULLS|DEAD MEN WORKING)\b", p)]
print("Remaining ALL-CAPS header hits in chapters:", len(hdr_hits), hdr_hits[:5])