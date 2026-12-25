#!/usr/bin/env python3
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

# 1. Fix photo-11.jpg (PDF p.375) so both Above and Below photos are included
im = Image.open("/workspace/the-magic-island/work/raw_photos/p375.png").convert("RGB")
g = np.array(im.convert("L"))
h, w = g.shape
mx, my_top, my_bot = int(w * 0.035), int(h * 0.03), int(h * 0.96)
sub = g[my_top:my_bot, mx:w-mx]
paper = np.percentile(sub, 93)
dark = sub < (paper - 28)
row_frac = dark.mean(axis=1)
sh = sub.shape[0]
y0_rel = int(np.where(row_frac > 0.08)[0][0])
# Scan for caption gap starting at 80% of page height
y1_rel = None
gap_run = 0
for y in range(int(sh * 0.80), sh):
    if row_frac[y] < 0.025:
        gap_run += 1
        if gap_run >= 10:
            y1_rel = y - gap_run + 1
            break
    else:
        gap_run = 0
if y1_rel is None:
    y1_rel = int(sh * 0.86)
col_frac = dark[y0_rel:y1_rel, :].mean(axis=0)
cols = np.where(col_frac > 0.06)[0]
x0_rel, x1_rel = int(cols[0]), int(cols[-1]) + 1
bbox = (max(0, mx+x0_rel-4), max(0, my_top+y0_rel-4), min(w, mx+x1_rel+4), min(h, my_top+y1_rel+4))
cropped = im.crop(bbox).convert("L")
arr = np.array(cropped, dtype=np.float32)
lo, hi = np.percentile(arr, 1.5), np.percentile(arr, 98.5)
arr = np.clip((arr - lo) / max(hi - lo, 40), 0.0, 1.0) * 242.0 + 8.0
out = Image.fromarray(arr.astype(np.uint8), mode="L")
ow, oh = out.size
scale = 1350 / max(ow, oh)
out = out.resize((int(round(ow * scale)), int(round(oh * scale))), Image.Resampling.LANCZOS)
out.save("/workspace/the-magic-island/assets/photos/photo-11.jpg", "JPEG", quality=86, progressive=True, optimize=True)
print("Fixed photo-11.jpg:", out.size)

# 2. Build publication-grade 1000x1500 cover.jpg
W, H = 1000, 1500
# Deep obsidian-mahogany background
bg = Image.new("RGB", (W, H), (14, 11, 13))
draw = ImageDraw.Draw(bg)

# Subtle radial vignette/texture
yy, xx = np.mgrid[0:H, 0:W]
cx, cy = W * 0.5, H * 0.52
dist = np.sqrt(((xx - cx) / (W * 0.65))**2 + ((yy - cy) / (H * 0.55))**2)
glow = np.clip(1.0 - dist, 0.0, 1.0) ** 1.8
bg_arr = np.array(bg, dtype=np.float32)
bg_arr[:, :, 0] += glow * 26  # subtle warm crimson/ember underglow
bg_arr[:, :, 1] += glow * 14
bg_arr[:, :, 2] += glow * 10
bg = Image.fromarray(np.clip(bg_arr, 0, 255).astype(np.uint8))
draw = ImageDraw.Draw(bg)

GOLD = (214, 178, 102)
GOLD_DIM = (146, 118, 66)
CRIMSON = (168, 42, 42)
IVORY = (242, 234, 218)

# Outer Art Deco / 1929 Literary Guild double gold border
draw.rectangle([32, 32, W - 32, H - 32], outline=GOLD_DIM, width=2)
draw.rectangle([44, 44, W - 44, H - 44], outline=GOLD, width=3)
# Corner ornaments
for x, y in [(44, 44), (W-44, 44), (44, H-44), (W-44, H-44)]:
    draw.rectangle([x-7, y-7, x+7, y+7], fill=(14, 11, 13), outline=GOLD, width=2)

# Load best available serif fonts
def pick_font(candidates, size):
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

SERIF_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/opentype/urw-base35/C059-Bold.otf",
]
SERIF_REG = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/opentype/urw-base35/C059-Roman.otf",
]
SERIF_ITAL = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
    "/usr/share/fonts/opentype/urw-base35/C059-Italic.otf",
]

f_author = pick_font(SERIF_REG, 32)
f_the = pick_font(SERIF_ITAL, 34)
f_title = pick_font(SERIF_BOLD, 78)
f_sub = pick_font(SERIF_ITAL, 25)
f_credit = pick_font(SERIF_REG, 22)
f_ed = pick_font(SERIF_REG, 19)

def draw_centered(y, text, font, fill, tracking=0):
    if tracking == 0:
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        draw.text(((W - tw) // 2, y), text, font=font, fill=fill)
    else:
        widths = [draw.textbbox((0, 0), ch, font=font)[2] - draw.textbbox((0, 0), ch, font=font)[0] for ch in text]
        total = sum(widths) + tracking * (len(text) - 1)
        x = (W - total) // 2
        for ch, cw in zip(text, widths):
            draw.text((x, y), ch, font=font, fill=fill)
            x += cw + tracking

# Top author line
draw_centered(86, "W. B. SEABROOK", f_author, GOLD, tracking=7)

# Thin crimson rule
draw.line([(310, 140), (690, 140)], fill=CRIMSON, width=2)

# Title block
draw_centered(158, "The", f_the, IVORY)
draw_centered(202, "MAGIC ISLAND", f_title, IVORY, tracking=5)

# Decorative divider
draw.line([(160, 308), (470, 308)], fill=GOLD_DIM, width=1)
draw.polygon([(500, 301), (507, 308), (500, 315), (493, 308)], fill=CRIMSON, outline=GOLD)
draw.line([(530, 308), (840, 308)], fill=GOLD_DIM, width=1)

# Central artwork: Alexander King's Frontispiece (plate-01.jpg) toned warm ivory-and-ink inside gold/crimson frame
plate = Image.open("/workspace/the-magic-island/assets/plates/plate-01.jpg").convert("L")
# Resize plate to fit cleanly in 660x830 frame
art_w, art_h = 640, 810
plate = plate.resize((art_w, art_h), Image.Resampling.LANCZOS)
# Warm archival parchment tint on highlights, deep charcoal ink on darks
p_arr = np.array(plate, dtype=np.float32) / 255.0
rgb = np.zeros((art_h, art_w, 3), dtype=np.uint8)
rgb[:, :, 0] = np.clip(12 + p_arr * 228, 0, 255)
rgb[:, :, 1] = np.clip(10 + p_arr * 214, 0, 255)
rgb[:, :, 2] = np.clip(12 + p_arr * 188, 0, 255)
art_im = Image.fromarray(rgb)

ax = (W - art_w) // 2
ay = 348
# Frame around artwork
draw.rectangle([ax - 12, ay - 12, ax + art_w + 12, ay + art_h + 12], fill=(22, 16, 17), outline=GOLD, width=2)
draw.rectangle([ax - 5, ay - 5, ax + art_w + 5, ay + art_h + 5], outline=CRIMSON, width=2)
bg.paste(art_im, (ax, ay))

# Bottom credits block
draw_centered(1204, "Illustrated with Drawings by Alexander King", f_sub, IVORY)
draw_centered(1242, "and Photographs by the Author", f_sub, IVORY)

draw.line([(260, 1298), (740, 1298)], fill=GOLD_DIM, width=1)
draw_centered(1322, "THE 1929 FIRST EDITION  •  HAITI", f_credit, GOLD, tracking=4)
draw_centered(1366, "UNABRIDGED PUBLIC DOMAIN EDITION WITH AUTHOR’S NOTEBOOK", f_ed, (182, 168, 146), tracking=2)

bg.save("/workspace/the-magic-island/cover.jpg", "JPEG", quality=92, progressive=True, optimize=True)
print("Saved cover.jpg:", bg.size)
