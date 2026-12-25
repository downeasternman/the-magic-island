#!/usr/bin/env python3
import os, subprocess
from PIL import Image, ImageDraw, ImageFont

PDF = "/home/box/agent-data/agents/6dcc21dc-8ed7-4f62-9c5a-4d8b8d63b5fd/attachments/200bbeb47f10e8758981b58ac6538a16753a41e57891564c5d4ed3031ab75b85.pdf"
os.makedirs("/workspace/the-magic-island/work/raw_plates", exist_ok=True)
os.makedirs("/workspace/the-magic-island/work/raw_photos", exist_ok=True)

PLATE_PAGES = [8, 25, 39, 48, 58, 67, 77, 88, 98, 107, 117, 130, 137, 153, 197, 236, 253, 264, 297, 330]
PHOTO_PAGES = list(range(365, 381))

def render_pages(pages, out_dir, dpi=240):
    paths = []
    for p in pages:
        prefix = os.path.join(out_dir, f"p{p:03d}")
        out_png = f"{prefix}.png"
        if not os.path.exists(out_png):
            subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(p), "-l", str(p), "-singlefile", PDF, prefix], check=True)
        paths.append((p, out_png))
    return paths

plates = render_pages(PLATE_PAGES, "/workspace/the-magic-island/work/raw_plates", dpi=240)
photos = render_pages(PHOTO_PAGES, "/workspace/the-magic-island/work/raw_photos", dpi=240)

def make_contact(items, out_path, cols=5, thumb_w=260, thumb_h=410):
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + 26)), (240, 240, 240))
    draw = ImageDraw.Draw(sheet)
    for i, (p, path) in enumerate(items):
        r, c = divmod(i, cols)
        im = Image.open(path).convert("RGB")
        im.thumbnail((thumb_w - 8, thumb_h - 8))
        x = c * thumb_w + (thumb_w - im.width) // 2
        y = r * (thumb_h + 26) + 22 + (thumb_h - im.height) // 2
        sheet.paste(im, (x, y))
        draw.text((c * thumb_w + 8, r * (thumb_h + 26) + 4), f"#{i+1} PDF p.{p}", fill=(20, 20, 20))
    sheet.save(out_path, "JPEG", quality=82)

make_contact(plates, "/workspace/the-magic-island/work/plates_contact.jpg", cols=5)
make_contact(photos, "/workspace/the-magic-island/work/photos_contact.jpg", cols=4)
print(f"Rendered {len(plates)} plates and {len(photos)} photo pages.")
