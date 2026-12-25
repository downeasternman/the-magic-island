#!/usr/bin/env python3
import os, re, sys, zipfile
from lxml import etree

def validate_epub(path, expect_kobo=False):
    errors = []
    warnings = []
    if not os.path.exists(path):
        return [f"Missing file: {path}"], []
    size_mb = os.path.getsize(path) / (1024 * 1024)
    if size_mb > 95:
        errors.append(f"File too large for GitHub: {size_mb:.2f} MB")

    with zipfile.ZipFile(path, "r") as zf:
        infos = zf.infolist()
        if not infos or infos[0].filename != "mimetype":
            errors.append("mimetype is not the first ZIP entry")
        elif infos[0].compress_type != zipfile.ZIP_STORED:
            errors.append("mimetype is compressed (must be ZIP_STORED)")
        elif zf.read("mimetype").decode("utf-8") != "application/epub+zip":
            errors.append("mimetype content invalid")

        names = set(zf.namelist())
        if "META-INF/container.xml" not in names:
            errors.append("Missing META-INF/container.xml")
            return errors, warnings

        # Parse OPF
        cont = etree.fromstring(zf.read("META-INF/container.xml"))
        opf_path = cont.xpath("string(//*[local-name()='rootfile']/@full-path)")
        if opf_path not in names:
            errors.append(f"OPF not found: {opf_path}")
            return errors, warnings

        opf_dir = os.path.dirname(opf_path)
        opf = etree.fromstring(zf.read(opf_path))
        manifest = {}
        for item in opf.xpath("//*[local-name()='manifest']/*[local-name()='item']"):
            iid = item.get("id")
            href = item.get("href")
            full = os.path.normpath(os.path.join(opf_dir, href))
            manifest[iid] = full
            if full not in names:
                errors.append(f"Manifest item missing in ZIP: {full}")

        spine_ids = [ir.get("idref") for ir in opf.xpath("//*[local-name()='spine']/*[local-name()='itemref']")]
        for sid in spine_ids:
            if sid not in manifest:
                errors.append(f"Spine idref not in manifest: {sid}")

        # Parse every XHTML file, collect IDs, verify all href/src resolve, check for leftover headers
        ids_by_file = {}
        links_to_check = []
        kobo_spans = 0
        header_hits = 0

        for iid, full in manifest.items():
            if not full.endswith(".xhtml"):
                continue
            raw = zf.read(full)
            try:
                doc = etree.fromstring(raw)
            except Exception as e:
                errors.append(f"Malformed XML in {full}: {e}")
                continue
            file_ids = set(doc.xpath("//@id"))
            ids_by_file[full] = file_ids

            if expect_kobo:
                kobo_spans += len(doc.xpath("//*[@class='koboSpan']"))

            # Check links & images
            for el in doc.xpath("//*[@href or @src]"):
                attr = el.get("href") or el.get("src")
                if attr.startswith(("http://", "https://", "mailto:")):
                    continue
                target_file, _, frag = attr.partition("#")
                resolved = os.path.normpath(os.path.join(os.path.dirname(full), target_file)) if target_file else full
                links_to_check.append((full, attr, resolved, frag))

            # Check for leftover running headers in chapter prose
            if os.path.basename(full).startswith(("p1-", "p2-", "p3-", "p4-")):
                txt = "".join(doc.itertext())
                if re.search(r"\b(THE PETRO SACRIFICE ag|THE ALTAR OF SKULLS gl|See Appendix, page)\b", txt):
                    header_hits += 1
                    errors.append(f"Leftover header/footer in {full}")

        for src_file, attr, resolved, frag in links_to_check:
            if resolved not in names:
                errors.append(f"Broken link/src in {src_file}: {attr} -> {resolved}")
            elif frag and resolved in ids_by_file and frag not in ids_by_file[resolved]:
                errors.append(f"Broken fragment in {src_file}: {attr} (id '{frag}' not found in {resolved})")

        if expect_kobo and kobo_spans < 500:
            errors.append(f"Expected >=500 koboSpan elements in KEPUB, found {kobo_spans}")

    print(f"=== VALIDATION: {os.path.basename(path)} ({size_mb:.2f} MB) ===")
    print(f"  Manifest items: {len(manifest)} | Spine items: {len(spine_ids)} | Links checked: {len(links_to_check)}")
    if expect_kobo:
        print(f"  Kobo spans: {kobo_spans:,}")
    print(f"  Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors[:20]:
        print("  ERROR:", e)
    return errors, warnings

e1, _ = validate_epub("/workspace/the-magic-island/editions/The-Magic-Island-1929.epub", expect_kobo=False)
e2, _ = validate_epub("/workspace/the-magic-island/editions/The-Magic-Island-1929.kepub.epub", expect_kobo=True)
sys.exit(1 if (e1 or e2) else 0)
