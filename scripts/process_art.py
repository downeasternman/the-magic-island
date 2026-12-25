#!/usr/bin/env python3
import os, numpy as np
from PIL import Image, ImageDraw

RAW_PLATES = "/workspace/the-magic-island/work/raw_plates"
RAW_PHOTOS = "/workspace/the-magic-island/work/raw_photos"
OUT_PLATES = "/workspace/the-magic-island/assets/plates"
OUT_PHOTOS = "/workspace/the-magic-island/assets/photos"
os.makedirs(OUT_PLATES, exist_ok=True)
os.makedirs(OUT_PHOTOS, exist_ok=True)

PLATE_PAGES = [8, 25, 39, 48, 58, 67, 77, 88, 98, 107, 117, 130, 137, 153, 197, 236, 253, 264, 297, 330]
PHOTO_PAGES = list(range(365, 381))
LANDSCAPE_PHOTOS = {366, 368, 371, 374, 376, 377, 378, 379}

def find_frame_bbox(im, is_photo=False):
    """Find tight bounding box of the artwork/photo frame, stopping cleanly BEFORE the bottom caption."""
    g = np.array(im.convert("L"))
    h, w = g.shape
    mx = int(w * 0.035)
    my_top = int(h * 0.03)
    # Ignore very bottom margin
    my_bot = int(h * 0.96)
    sub = g[my_top:my_bot, mx:w-mx]

    # Estimate paper brightness from outer border pixels (top/bottom/left/right 3% strips inside sub)
    paper = np.percentile(sub, 93)
    # Slightly gentler threshold for plates (charcoal wash) vs photos (black rule border)
    thresh = paper - (22 if not is_photo else 28)
    dark = sub < thresh

    row_frac = dark.mean(axis=1)
    # Smooth row_frac slightly
    # The main artwork/photo is one large contiguous vertical region starting near the top
    # and separated from the bottom caption by a horizontal white gap (row_frac < 0.025 for >= 12px)
    sh = sub.shape[0]
    # Find top of main art (first row with > 8% dark)
    top_candidates = np.where(row_frac > 0.08)[0]
    y0_rel = int(top_candidates[0]) if len(top_candidates) > 0 else 0

    # Walk down from 60% of sub height to find the first clean horizontal white gap (>= 12 rows with row_frac < 0.025)
    start_scan = max(y0_rel + int(sh * 0.55), int(sh * 0.60))
    y1_rel = None
    gap_run = 0
    for y in range(start_scan, sh):
        if row_frac[y] < 0.025:
            gap_run += 1
            if gap_run >= 10:
                y1_rel = y - gap_run + 1
                break
        else:
            gap_run = 0

    if y1_rel is None:
        # Fallback: scan upward from bottom 16%
        non_empty = np.where(row_frac[:int(sh * 0.85)] > 0.08)[0]
        y1_rel = int(non_empty[-1]) + 1 if len(non_empty) > 0 else int(sh * 0.83)

    # Now find horizontal extent strictly within [y0_rel:y1_rel]
    art_band = dark[y0_rel:y1_rel, :]
    col_frac = art_band.mean(axis=0)
    cols = np.where(col_frac > 0.06)[0]
    if len(cols) > 0:
        x0_rel, x1_rel = int(cols[0]), int(cols[-1]) + 1
    else:
        x0_rel, x1_rel = 0, sub.shape[1]

    pad = 4
    return (
        max(0, mx + x0_rel - pad),
        max(0, my_top + y0_rel - pad),
        min(w, mx + x1_rel + pad),
        min(h, my_top + y1_rel + pad),
    )

def clean_bw(im, max_dim=1300):
    g = im.convert("L")
    arr = np.array(g, dtype=np.float32)
    lo = np.percentile(arr, 1.5)
    hi = np.percentile(arr, 98.5)
    if hi - lo < 40:
        hi = lo + 40
    arr = np.clip((arr - lo) / (hi - lo), 0.0, 1.0)
    arr = arr * 242.0 + 8.0
    out = Image.fromarray(arr.astype(np.uint8), mode="L")
    w, h = out.size
    if max(w, h) > max_dim:
        scale = max_dim / max(w, h)
        out = out.resize((int(round(w * scale)), int(round(h * scale))), Image.Resampling.LANCZOS)
    return out

plate_thumbs = []
for idx, p in enumerate(PLATE_PAGES, 1):
    im = Image.open(os.path.join(RAW_PLATES, f"p{p:03d}.png")).convert("RGB")
    bbox = find_frame_bbox(im, is_photo=False)
    cropped = im.crop(bbox)
    cleaned = clean_bw(cropped, max_dim=1280)
    out_path = os.path.join(OUT_PLATES, f"plate-{idx:02d}.jpg")
    cleaned.save(out_path, "JPEG", quality=86, progressive=True, optimize=True)
    plate_thumbs.append((idx, p, out_path, cleaned.size))

photo_thumbs = []
for idx, p in enumerate(PHOTO_PAGES, 1):
    im = Image.open(os.path.join(RAW_PHOTOS, f"p{p:03d}.png")).convert("RGB")
    if p in LANDSCAPE_PHOTOS:
        im = im.rotate(-90, expand=True)
    bbox = find_frame_bbox(im, is_photo=True)
    cropped = im.crop(bbox)
    cleaned = clean_bw(cropped, max_dim=1350)
    out_path = os.path.join(OUT_PHOTOS, f"photo-{idx:02d}.jpg")
    cleaned.save(out_path, "JPEG", quality=86, progressive=True, optimize=True)
    photo_thumbs.append((idx, p, out_path, cleaned.size))

def make_contact(items, out_path, cols=5, thumb_w=250, thumb_h=340):
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + 26)), (235, 235, 235))
    draw = ImageDraw.Draw(sheet)
    for i, (idx, p, path, sz) in enumerate(items):
        r, c = divmod(i, cols)
        im = Image.open(path).convert("RGB")
        im.thumbnail((thumb_w - 10, thumb_h - 10))
        x = c * thumb_w + (thumb_w - im.width) // 2
        y = r * (thumb_h + 26) + 22 + (thumb_h - im.height) // 2
        sheet.paste(im, (x, y))
        draw.text((c * thumb_w + 8, r * (thumb_h + 26) + 4), f"#{idx:02d} p.{p} ({sz[0]}x{sz[1]})", fill=(10, 10, 10))
    sheet.save(out_path, "JPEG", quality=84)

make_contact(plate_thumbs, "/workspace/the-magic-island/work/plates_cropped_contact2.jpg", cols=5, thumb_w=250, thumb_h=340)
make_contact(photo_thumbs, "/workspace/the-magic-island/work/photos_cropped_contact2.jpg", cols=4, thumb_w=320, thumb_h=320)
print("Re-cropped 20 plates and 16 photos cleanly!")
