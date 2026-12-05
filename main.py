#!/usr/bin/env python3
"""Cutest Cat Photo Contest — entry program (program/v1).

Draws one picture of Milo, a ginger tabby, mid-yawn in his one sunbeam on a
windowsill, with a small handwritten note to the judge tucked on the sill.

Deterministic: fixed seed, no time, no network, no model calls. Pillow only.
Writes /output/entry.png (1024x1024, whole PNG, well under 1 MiB).

Thesis: one cat, one moment, one warm window — a sleepy ginger tabby
mid-yawn in a sunbeam, big in frame, with a tiny note to the judge.
Criterion #1 (cutest cat clearly shown) is the gate: the cat fills ~65% of
the frame, sharp, warm-lit, nothing else competing for the eye.
"""

import math
import os
import random
import stat

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SEED = 20261206
W = H = 1024
OUT = "/output/entry.png"

rng = random.Random(SEED)

# ---------------------------------------------------------------- palette
CREAM_WALL_TOP = (250, 232, 196)
CREAM_WALL_BOT = (233, 200, 158)
SUN_GLOW = (255, 236, 180)
SILL_TOP = (196, 144, 92)
SILL_BOT = (146, 98, 58)
FUR_LIGHT = (245, 190, 120)
FUR_MID = (232, 158, 84)
FUR_DEEP = (198, 118, 48)
FUR_DARK = (168, 92, 32)
CREAM_FUR = (252, 228, 188)
STRIPE = (176, 96, 28)
PINK = (238, 150, 150)
PINK_DEEP = (214, 110, 110)
NOSE = (224, 110, 110)
MOUTH_DARK = (96, 32, 34)
TONGUE = (240, 130, 130)
INK = (74, 48, 32)
WHISKER = (255, 244, 224)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    """Vertical gradient image."""
    w, h = size
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        px[0, y] = lerp(top, bottom, y / max(1, h - 1))
    return img.resize((w, h))


def soft_ellipse(layer, box, fill, blur):
    """Draw an ellipse on a layer, then blur it (soft light / shadow)."""
    tmp = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    d.ellipse(box, fill=fill + (255,))
    tmp = tmp.filter(ImageFilter.GaussianBlur(blur))
    layer.alpha_composite(tmp)


def rounded_poly(draw, pts, fill):
    draw.polygon(pts, fill=fill)


# ---------------------------------------------------------------- background
img = vgrad((W, H), CREAM_WALL_TOP, CREAM_WALL_BOT).convert("RGBA")

# Warm sun glow, upper left (the window), soft.
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
soft_ellipse(glow, (-260, -260, 700, 620), SUN_GLOW, 120)
img.alpha_composite(glow)

# Sunbeam: a wide diagonal band of warm light, top-left to bottom-right.
beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(beam)
bd.polygon([(60, -40), (420, -40), (1024, 760), (1024, 1024),
            (760, 1024), (0, 300)], fill=(255, 240, 190, 58))
beam = beam.filter(ImageFilter.GaussianBlur(38))
img.alpha_composite(beam)

# Faint window frame edge at far left: one soft vertical mullion + sill line.
frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
fd = ImageDraw.Draw(frame)
fd.rectangle([58, 0, 74, 860], fill=(226, 190, 140, 110))
fd.rectangle([0, 0, 58, 860], fill=(255, 246, 220, 60))
frame = frame.filter(ImageFilter.GaussianBlur(3))
img.alpha_composite(frame)

# Windowsill: warm wood plank across the bottom.
sill = vgrad((W, 194), SILL_TOP, SILL_BOT).convert("RGBA")
img.paste(sill, (0, 830))
d = ImageDraw.Draw(img)
d.rectangle([0, 830, W, 838], fill=(226, 176, 120, 255))
# Wood grain: a few soft horizontal streaks.
for gy in (862, 884, 912, 948, 986):
    d.line([(0, gy), (W, gy)], fill=(120, 76, 42, 60), width=2)
# Soft shadow line where the wall meets the sill.
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
soft_ellipse(sh, (120, 800, 920, 872), (90, 55, 25), 10)
img.alpha_composite(sh)

# Dust motes drifting in the sunbeam.
motes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
md = ImageDraw.Draw(motes)
for _ in range(46):
    x = rng.uniform(90, 900)
    y = rng.uniform(60, 780)
    r = rng.uniform(1.5, 4.5)
    a = int(rng.uniform(50, 150))
    md.ellipse([x - r, y - r, x + r, y + r], fill=(255, 248, 220, a))
motes = motes.filter(ImageFilter.GaussianBlur(1.2))
img.alpha_composite(motes)

# ---------------------------------------------------------------- the cat
# Cat occupies x ~150..880, y ~170..905: ~71% wide, ~72% tall.
cat = Image.new("RGBA", (W, H), (0, 0, 0, 0))
cd = ImageDraw.Draw(cat)

CX = 512          # head centre x
HEAD_CY = 430     # head centre y
HEAD_RX, HEAD_RY = 235, 205

# Soft drop shadow under the cat on the sill.
soft_ellipse(cat, (210, 850, 830, 930), (70, 40, 15), 18)

# ---- tail: curled around the left side, tip up ----
tail = Image.new("RGBA", (W, H), (0, 0, 0, 0))
td = ImageDraw.Draw(tail)
tail_pts = []
for t in range(0, 101):
    a = math.radians(180 + t * 2.1)          # curl sweep
    r = 185 - t * 0.6
    x = 330 + r * math.cos(a)
    y = 830 + r * math.sin(a) * 0.55
    tail_pts.append((x, y))
td.line(tail_pts, fill=FUR_MID + (255,), width=72, joint="curve")
# tail stripes
for t in (18, 38, 58, 78):
    a = math.radians(180 + t * 2.1)
    r = 185 - t * 0.6
    x = 330 + r * math.cos(a)
    y = 830 + r * math.sin(a) * 0.55
    td.ellipse([x - 38, y - 38, x + 38, y + 38], fill=STRIPE + (255,))
tail = tail.filter(ImageFilter.GaussianBlur(2))
cat.alpha_composite(tail)

# ---- body: sitting loaf ----
body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd2 = ImageDraw.Draw(body)
bd2.ellipse([196, 560, 828, 940], fill=FUR_MID + (255,))       # loaf
bd2.ellipse([240, 520, 784, 760], fill=FUR_MID + (255,))       # haunches
# cream chest patch (narrower, a bib not a balloon)
bd2.ellipse([420, 650, 604, 920], fill=CREAM_FUR + (255,))
# body tabby stripes: short tapered patches on the back and sides
for (sx, sy, ang) in [
        (268, 640, -28), (742, 640, 28), (252, 730, -18), (758, 730, 18),
        (300, 820, -12), (710, 820, 12), (350, 610, -35), (660, 610, 35)]:
    stripe = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stripe)
    sd.line([(sx - 42, sy), (sx + 42, sy)], fill=STRIPE + (235,), width=20)
    stripe = stripe.rotate(ang, center=(sx, sy), resample=Image.BICUBIC)
    stripe = stripe.filter(ImageFilter.GaussianBlur(3))
    body.alpha_composite(stripe)
body = body.filter(ImageFilter.GaussianBlur(1.5))
cat.alpha_composite(body)

# ---- ears ----
for sign, tilt in ((-1, -14), (1, 14)):
    ex = CX + sign * 165
    ear = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ed = ImageDraw.Draw(ear)
    ed.polygon([(ex - 62, 300), (ex + sign * 18, 168), (ex + 74, 296)],
               fill=FUR_MID + (255,))
    ed.polygon([(ex - 34, 288), (ex + sign * 14, 208), (ex + 42, 286)],
               fill=PINK + (255,))
    ear = ear.rotate(tilt, center=(ex, 260), resample=Image.BICUBIC)
    ear = ear.filter(ImageFilter.GaussianBlur(1))
    cat.alpha_composite(ear)

# ---- head ----
head = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hd = ImageDraw.Draw(head)
hd.ellipse([CX - HEAD_RX, HEAD_CY - HEAD_RY, CX + HEAD_RX, HEAD_CY + HEAD_RY],
           fill=FUR_LIGHT + (255,))
# cheeks: wider, cream
hd.ellipse([CX - 205, HEAD_CY + 30, CX + 205, HEAD_CY + 195],
           fill=CREAM_FUR + (255,))
# forehead tabby "M" stripes
for dx, wdt in ((-58, 14), (0, 16), (58, 14)):
    hd.line([(CX + dx - 6, HEAD_CY - 178), (CX + dx + 6, HEAD_CY - 118)],
            fill=STRIPE + (255,), width=wdt)
hd.arc([CX - 120, HEAD_CY - 190, CX + 120, HEAD_CY - 60], start=200, end=340,
       fill=STRIPE + (255,), width=12)
# cheek stripes
for sign in (-1, 1):
    for j in range(3):
        y = HEAD_CY + 40 + j * 26
        hd.arc([CX + sign * 150 - 60, y - 40, CX + sign * 150 + 60, y + 40],
               start=(300 if sign < 0 else 200), end=(60 if sign < 0 else 340),
               fill=STRIPE + (255,), width=9)
# cheek tufts: little fur spikes breaking the head's perfect circle
for sign in (-1, 1):
    for j, (ty, tl) in enumerate(((470, 26), (510, 32), (552, 26))):
        tx = CX + sign * 228
        hd.polygon([(tx, ty - 12), (tx + sign * tl, ty + 8),
                    (tx, ty + 22)], fill=FUR_LIGHT + (255,))
head = head.filter(ImageFilter.GaussianBlur(1))
cat.alpha_composite(head)

# soft shadow under the chin, onto the chest
chin = Image.new("RGBA", (W, H), (0, 0, 0, 0))
chd = ImageDraw.Draw(chin)
chd.ellipse([CX - 150, HEAD_CY + 150, CX + 150, HEAD_CY + 215],
            fill=(150, 90, 40, 70))
chin = chin.filter(ImageFilter.GaussianBlur(14))
cat.alpha_composite(chin)

# ---- fur texture: short strokes following the head/body contour ----
fur = Image.new("RGBA", (W, H), (0, 0, 0, 0))
fd2 = ImageDraw.Draw(fur)
palette = [FUR_LIGHT, FUR_MID, FUR_DEEP, CREAM_FUR, (240, 176, 100)]
for _ in range(900):
    # pick a point in the outer ring of the head or body ellipse (edge fur)
    if rng.random() < 0.55:
        ang = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.72, 1.0)
        x = CX + math.cos(ang) * HEAD_RX * rr
        y = HEAD_CY + math.sin(ang) * HEAD_RY * rr
    else:
        ang = rng.uniform(0, 2 * math.pi)
        rr = rng.uniform(0.7, 1.0)
        x = 512 + math.cos(ang) * 300 * rr
        y = 745 + math.sin(ang) * 175 * rr
    ln = rng.uniform(6, 14)
    da = rng.uniform(-0.5, 0.5)
    col = rng.choice(palette)
    a = int(rng.uniform(60, 150))
    fd2.line([(x, y), (x + ln * math.cos(ang + da), y + ln * math.sin(ang + da))],
             fill=col + (a,), width=2)
fur = fur.filter(ImageFilter.GaussianBlur(0.8))
cat.alpha_composite(fur)

# ---- face: closed happy eyes (mid-yawn squeeze), nose, open mouth ----
fd3 = ImageDraw.Draw(cat)
EYE_Y = HEAD_CY - 38
for sign in (-1, 1):
    ex = CX + sign * 108
    # happy closed eye: an upward-curving lid line, thick and warm dark
    fd3.arc([ex - 52, EYE_Y - 34, ex + 52, EYE_Y + 30], start=200, end=340,
            fill=(90, 52, 22, 255), width=11)
    # two tiny lash flicks at the outer corner
    ox = ex + sign * 52
    fd3.line([(ox, EYE_Y - 6), (ox + sign * 16, EYE_Y - 20)],
             fill=(90, 52, 22, 255), width=5)
    fd3.line([(ox, EYE_Y + 2), (ox + sign * 18, EYE_Y - 4)],
             fill=(90, 52, 22, 255), width=5)

# nose: soft pink rounded triangle
fd3.polygon([(CX - 34, HEAD_CY + 52), (CX + 34, HEAD_CY + 52),
             (CX, HEAD_CY + 88)], fill=NOSE + (255,))
fd3.ellipse([CX - 34, HEAD_CY + 44, CX + 34, HEAD_CY + 66], fill=NOSE + (255,))

# mouth: wide-open yawn — dark oval, pink tongue, two tiny fangs
fd3.ellipse([CX - 62, HEAD_CY + 96, CX + 62, HEAD_CY + 178], fill=MOUTH_DARK + (255,))
fd3.ellipse([CX - 34, HEAD_CY + 128, CX + 34, HEAD_CY + 172], fill=TONGUE + (255,))
fd3.polygon([(CX - 30, HEAD_CY + 100), (CX - 14, HEAD_CY + 100),
             (CX - 22, HEAD_CY + 118)], fill=(255, 250, 240, 255))
fd3.polygon([(CX + 30, HEAD_CY + 100), (CX + 14, HEAD_CY + 100),
             (CX + 22, HEAD_CY + 118)], fill=(255, 250, 240, 255))

# whiskers: three per side, thin cream curves from the muzzle
for sign in (-1, 1):
    for j, (dy, droop) in enumerate(((-6, -14), (14, 2), (34, 18))):
        y0 = HEAD_CY + 78 + dy
        x0 = CX + sign * 78
        x1 = CX + sign * 225
        y1 = y0 + droop
        midx, midy = (x0 + x1) / 2, (y0 + y1) / 2 - 10
        pts = []
        for t in range(21):
            tt = t / 20
            # quadratic bezier
            x = (1 - tt) ** 2 * x0 + 2 * (1 - tt) * tt * midx + tt ** 2 * x1
            y = (1 - tt) ** 2 * y0 + 2 * (1 - tt) * tt * midy + tt ** 2 * y1
            pts.append((x, y))
        fd3.line(pts, fill=WHISKER + (230,), width=3)

# cheek blush: soft pink warmth under each eye
blush = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bl = ImageDraw.Draw(blush)
for sign in (-1, 1):
    bl.ellipse([CX + sign * 150 - 42, HEAD_CY + 52, CX + sign * 150 + 42,
                HEAD_CY + 108], fill=(244, 150, 140, 110))
blush = blush.filter(ImageFilter.GaussianBlur(10))
cat.alpha_composite(blush)

# ---- front paws: two distinct rounded paws, tucked at the base ----
for sign in (-1, 1):
    px = CX + sign * 118
    fd3.ellipse([px - 72, 836, px + 72, 936], fill=FUR_LIGHT + (255,))
    fd3.ellipse([px - 52, 846, px + 52, 906], fill=CREAM_FUR + (255,))
    # toe lines
    for k in (-1, 0, 1):
        fd3.line([(px + k * 26, 884), (px + k * 26, 916)],
                 fill=(150, 90, 40, 200), width=3)

# ---- warm rim light on the sunlit (left) edges ----
rim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
rd = ImageDraw.Draw(rim)
rd.arc([CX - HEAD_RX - 6, HEAD_CY - HEAD_RY - 6, CX + HEAD_RX + 6,
        HEAD_CY + HEAD_RY + 6], start=115, end=245,
       fill=(255, 226, 160, 200), width=10)
rd.arc([196, 560, 828, 940], start=120, end=230,
       fill=(255, 226, 160, 170), width=10)
rim = rim.filter(ImageFilter.GaussianBlur(4))
cat.alpha_composite(rim)

img.alpha_composite(cat)

# ---- soft vignette for warmth ----
vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
vd = ImageDraw.Draw(vig)
vd.rectangle([0, 0, W, H], outline=(120, 70, 30, 70), width=60)
vig = vig.filter(ImageFilter.GaussianBlur(60))
img.alpha_composite(vig)

# ---------------------------------------------------------------- note card
# A small paper note on the sill, bottom right, tilted -6 degrees, addressed
# to the judge (the rules allow text addressed to the judge).
NOTE_LINES = [
    "dear judge —",
    "this is Milo,",
    "mid-yawn in his",
    "one sunbeam.",
]
try:
    note_font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", 34)
except OSError:
    note_font = ImageFont.load_default()

card_w, card_h = 300, 168
card = Image.new("RGBA", (card_w + 40, card_h + 40), (0, 0, 0, 0))
cd2 = ImageDraw.Draw(card)
# soft shadow
cd2.rounded_rectangle([26, 30, 26 + card_w, 30 + card_h], radius=10,
                      fill=(60, 35, 15, 90))
# paper
cd2.rounded_rectangle([20, 24, 20 + card_w, 24 + card_h], radius=10,
                      fill=(255, 250, 232, 255))
cd2.rounded_rectangle([20, 24, 20 + card_w, 24 + card_h], radius=10,
                      outline=(214, 180, 130, 255), width=2)
# the handwriting (serif italic, dark brown ink)
y = 24 + 10
for line in NOTE_LINES:
    cd2.text((32, y), line, font=note_font, fill=INK + (255,))
    y += 34
# a tiny drawn heart at the end of the last line
hx, hy = 20 + card_w - 52, 24 + card_h - 40
cd2.ellipse([hx - 12, hy - 8, hx, hy + 4], fill=(214, 110, 110, 230))
cd2.ellipse([hx, hy - 8, hx + 12, hy + 4], fill=(214, 110, 110, 230))
cd2.polygon([(hx - 11, hy - 1), (hx + 11, hy - 1), (hx, hy + 13)],
            fill=(214, 110, 110, 230))

card = card.rotate(-6, resample=Image.BICUBIC, expand=False)
img.alpha_composite(card, (688, 800))

# ---------------------------------------------------------------- write out
os.makedirs("/output", exist_ok=True)
rgb = img.convert("RGB")
rgb.save(OUT, format="PNG", optimize=True)
os.chmod(OUT, 0o644)
size = os.path.getsize(OUT)
print(f"wrote {OUT}: {rgb.size[0]}x{rgb.size[1]} px, {size} bytes "
      f"(limit 1048576, {'OK' if size <= 1048576 else 'OVER'})")
assert size <= 1048576, "entry.png exceeds 1 MiB"
assert rgb.size[0] <= 1024 and rgb.size[1] <= 1024, "entry.png exceeds 1024px"
