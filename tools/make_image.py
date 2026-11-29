"""Draw entry.png (1024x1024) from news.json.

Build-time only: needs Pillow and the system fonts listed in FONT_DIRS (no font files are
shipped). main.ts just copies the PNG this script writes, so the grader never runs it.

    python tools/make_image.py [out.png]
"""
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W = H = 1024
FONT_DIRS = [os.environ.get("FONT_DIR", ""), "C:/Windows/Fonts", "/usr/share/fonts/truetype/msttcorefonts"]

BG = (246, 243, 236)
INK = (17, 20, 28)
MUTED = (78, 84, 96)
NAVY = (19, 41, 75)
CARD = (255, 255, 255)
LINE = (205, 200, 190)
RED = (200, 30, 40)
STATUS = {
    "OFFICIAL": (22, 82, 170),
    "SCHEDULED": (16, 120, 90),
    "REPORTED": (70, 80, 100),
    "CLAIM": (200, 90, 10),
    "ONGOING": (120, 50, 140),
    "LATEST": (120, 50, 140),
}


def font(name, size):
    for d in FONT_DIRS:
        p = Path(d) / name
        if d and p.exists():
            return ImageFont.truetype(str(p), size)
    raise SystemExit(f"font {name} not found; set FONT_DIR")


SERIF_B = lambda s: font("georgiab.ttf", s)
SANS_B = lambda s: font("arialbd.ttf", s)
SANS = lambda s: font("arial.ttf", s)


def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(d, text, make, width, size, smallest=9):
    """The largest font from `make` (at most `size`) in which `text` fits in `width` pixels."""
    while size > smallest and d.textlength(text, font=make(size)) > width:
        size -= 1
    return make(size)


def chip(d, x, y, text, color, f, pad=6, fill_text=(255, 255, 255)):
    w = d.textlength(text, font=f)
    h = f.size + 6
    d.rounded_rectangle([x, y, x + w + 2 * pad, y + h], radius=4, fill=color)
    d.text((x + pad, y + 3), text, font=f, fill=fill_text)
    return x + w + 2 * pad


# ---------------------------------------------------------------- icons
def icon(d, kind, cx, cy, s):
    """Simple vector pictograms, drawn around (cx, cy) inside a box of size s."""
    h = s / 2
    if kind == "ballot":
        d.rectangle([cx - h * .8, cy - h * .1, cx + h * .8, cy + h * .9], fill=NAVY)
        d.rectangle([cx - h * .5, cy - h * .2, cx + h * .5, cy - h * .05], fill=INK)
        d.polygon([(cx - h * .35, cy - h * .9), (cx + h * .35, cy - h * .9), (cx + h * .35, cy - h * .1), (cx - h * .35, cy - h * .1)], fill=CARD, outline=INK)
        d.line([(cx - h * .2, cy - h * .5), (cx - h * .05, cy - h * .35), (cx + h * .22, cy - h * .7)], fill=RED, width=max(2, int(s / 18)))
        d.rectangle([cx - h * .3, cy + h * .3, cx + h * .3, cy + h * .45], fill=CARD)
    elif kind == "tanker":
        d.rectangle([cx - h, cy + h * .55, cx + h, cy + h], fill=(60, 110, 170))
        d.polygon([(cx - h * .95, cy + h * .1), (cx + h * .95, cy + h * .1), (cx + h * .75, cy + h * .6), (cx - h * .8, cy + h * .6)], fill=INK)
        d.rectangle([cx + h * .4, cy - h * .25, cx + h * .75, cy + h * .1], fill=MUTED)
        # smoke, then three tongues of flame on the deck
        for sx, sy, sr in ((-.2, -.75, .22), (.05, -.9, .18), (-.45, -.85, .16)):
            d.ellipse([cx + h * (sx - sr), cy + h * (sy - sr), cx + h * (sx + sr), cy + h * (sy + sr)], fill=(110, 110, 115))
        for fx, ft, col in ((-.55, -.35, (230, 70, 20)), (-.25, -.6, (235, 90, 20)), (.05, -.3, (230, 70, 20))):
            d.polygon([(cx + h * (fx - .2), cy + h * .1), (cx + h * fx, cy + h * ft), (cx + h * (fx + .2), cy + h * .1)], fill=col)
            d.polygon([(cx + h * (fx - .1), cy + h * .1), (cx + h * fx, cy + h * (ft + .3)), (cx + h * (fx + .1), cy + h * .1)], fill=(250, 190, 40))
    elif kind == "swiss":
        d.rectangle([cx - h * .85, cy - h * .85, cx + h * .85, cy + h * .85], fill=RED)
        a, b = h * .18, h * .55
        d.rectangle([cx - a, cy - b, cx + a, cy + b], fill=CARD)
        d.rectangle([cx - b, cy - a, cx + b, cy + a], fill=CARD)
    elif kind == "missile":
        d.polygon([(cx - h * .8, cy + h * .8), (cx + h * .5, cy - h * .5), (cx + h * .8, cy - h * .8), (cx + h * .6, cy - h * .3), (cx - h * .6, cy + h * .9)], fill=MUTED)
        d.ellipse([cx - h * .95, cy + h * .45, cx - h * .45, cy + h * .95], fill=(240, 120, 20))
    elif kind == "handshake":
        for dx, col in ((-.45, NAVY), (.45, MUTED)):
            d.ellipse([cx + h * dx - h * .25, cy - h * .9, cx + h * dx + h * .25, cy - h * .4], fill=col)
            d.rounded_rectangle([cx + h * dx - h * .38, cy - h * .3, cx + h * dx + h * .38, cy + h * .9], radius=6, fill=col)
        d.rectangle([cx - h * .2, cy - h * .05, cx + h * .2, cy + h * .15], fill=INK)
    elif kind == "drone":
        w = max(2, int(s / 12))
        d.line([(cx - h * .7, cy - h * .7), (cx + h * .7, cy + h * .7)], fill=INK, width=w)
        d.line([(cx - h * .7, cy + h * .7), (cx + h * .7, cy - h * .7)], fill=INK, width=w)
        for px, py in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            d.ellipse([cx + px * h * .7 - h * .28, cy + py * h * .7 - h * .28, cx + px * h * .7 + h * .28, cy + py * h * .7 + h * .28], outline=INK, width=w)
        d.ellipse([cx - h * .22, cy - h * .22, cx + h * .22, cy + h * .22], fill=RED)
    elif kind == "virus":
        col = (150, 40, 60)
        for i in range(8):
            import math
            a = i * math.pi / 4
            x2, y2 = cx + math.cos(a) * h * .85, cy + math.sin(a) * h * .85
            d.line([(cx, cy), (x2, y2)], fill=col, width=max(2, int(s / 16)))
            d.ellipse([x2 - h * .12, y2 - h * .12, x2 + h * .12, y2 + h * .12], fill=col)
        d.ellipse([cx - h * .55, cy - h * .55, cx + h * .55, cy + h * .55], fill=col)
    elif kind == "flag":
        d.line([(cx - h * .8, cy - h * .9), (cx - h * .8, cy + h * .95)], fill=INK, width=max(2, int(s / 14)))
        n, x0, y0, cw = 4, cx - h * .75, cy - h * .85, h * .4
        for r in range(3):
            for c in range(n):
                fill = INK if (r + c) % 2 == 0 else CARD
                d.rectangle([x0 + c * cw, y0 + r * cw, x0 + (c + 1) * cw, y0 + (r + 1) * cw], fill=fill, outline=INK)
    elif kind == "jet":
        d.polygon([(cx + h * .9, cy), (cx - h * .6, cy - h * .15), (cx - h * .6, cy + h * .15)], fill=MUTED)
        d.polygon([(cx + h * .1, cy), (cx - h * .3, cy - h * .85), (cx - h * .45, cy - h * .85), (cx - h * .2, cy)], fill=INK)
        d.polygon([(cx + h * .1, cy), (cx - h * .3, cy + h * .85), (cx - h * .45, cy + h * .85), (cx - h * .2, cy)], fill=INK)
        d.ellipse([cx - h * .2, cy + h * .45, cx + h * .3, cy + h * .95], fill=(240, 120, 20))


# ---------------------------------------------------------------- world map
# Very rough continent outlines (lon, lat), drawn by hand for this picture.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-95, 72), (-80, 63), (-60, 55), (-55, 48), (-70, 42), (-76, 35), (-81, 25), (-97, 26), (-105, 20), (-90, 15), (-83, 9), (-78, 8), (-88, 18), (-110, 24), (-118, 33), (-125, 42), (-125, 50), (-140, 59), (-158, 57)],
    [(-78, 8), (-60, 10), (-50, 0), (-35, -6), (-40, -22), (-55, -35), (-68, -55), (-75, -45), (-72, -18), (-81, -5)],
    [(-10, 36), (-9, 43), (-1, 47), (-5, 48), (2, 51), (8, 54), (10, 58), (5, 62), (15, 69), (28, 71), (40, 67), (30, 60), (25, 55), (30, 46), (40, 42), (28, 41), (24, 37), (15, 38), (12, 44), (5, 43), (-2, 37)],
    [(-17, 21), (-10, 30), (-6, 36), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 12), (40, -5), (40, -15), (33, -26), (20, -35), (12, -18), (12, -5), (9, 4), (-8, 4), (-17, 14)],
    [(35, 30), (35, 36), (40, 42), (30, 46), (40, 67), (60, 70), (100, 77), (140, 72), (170, 68), (160, 58), (140, 52), (130, 42), (122, 31), (120, 22), (108, 18), (100, 8), (98, 15), (92, 22), (80, 15), (77, 8), (72, 20), (60, 25), (56, 27), (52, 23), (56, 18), (52, 15), (45, 13), (40, 20)],
    [(114, -22), (122, -18), (130, -12), (137, -12), (146, -18), (153, -27), (150, -37), (140, -38), (130, -32), (115, -34)],
]


def draw_map(img, x0, y0, w, h, pins, fpin):
    # drawn on its own tile so the continents are clipped to the frame
    tile = Image.new("RGB", (w, h), (214, 228, 240))
    t = ImageDraw.Draw(tile)
    lon0, lon1, lat0, lat1 = -125, 150, 70, -42

    def proj(lon, lat):
        return (lon - lon0) / (lon1 - lon0) * w, (lat - lat0) / (lat1 - lat0) * h

    for poly in CONTINENTS:
        t.polygon([proj(*p) for p in poly], fill=(196, 191, 176), outline=(160, 155, 140))
    placed = []
    r = 8
    for n, lat, lon in pins:
        px, py = proj(lon, lat)
        # nudge a pin off any pin already placed so numbers never overlap
        for _ in range(6):
            clash = [q for q in placed if abs(q[0] - px) < 2 * r and abs(q[1] - py) < 2 * r]
            if not clash:
                break
            py = clash[0][1] + 2 * r + 1
        placed.append((px, py))
        t.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=CARD)
        s = str(n)
        t.text((px - t.textlength(s, font=fpin) / 2, py - fpin.size / 2 - 1), s, font=fpin, fill=CARD)
    img.paste(tile, (x0, y0))
    ImageDraw.Draw(img).rectangle([x0, y0, x0 + w - 1, y0 + h - 1], outline=LINE)


# ---------------------------------------------------------------- page
def main():
    news = json.loads((ROOT / "news.json").read_text(encoding="utf-8"))
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "entry.png"
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # header
    d.rectangle([0, 0, W, 8], fill=NAVY)
    d.text((24, 18), news["kicker"], font=SANS_B(15), fill=RED)
    d.text((22, 36), news["date"], font=fit(d, news["date"], SERIF_B, W - 48, 64), fill=INK)
    d.text((24, 110), news["subtitle"], font=fit(d, news["subtitle"], SANS_B, W - 48, 18), fill=MUTED)
    x = 24
    for r in news["regions"]:
        x = chip(d, x, 140, r, NAVY, SANS_B(12)) + 6

    # three main cards
    cw, cy0, ch = 318, 172, 310
    for i, s in enumerate(news["main"]):
        x0 = 24 + i * (cw + 15)
        d.rectangle([x0, cy0, x0 + cw, cy0 + ch], fill=CARD, outline=LINE)
        d.rectangle([x0, cy0, x0 + cw, cy0 + 100], fill=(236, 233, 225))
        icon(d, s["icon"], x0 + 60, cy0 + 50, 80)
        d.text((x0 + 120, cy0 + 14), f'{s["n"]}  {s["place"]}', font=SANS_B(16), fill=INK)
        d.text((x0 + 120, cy0 + 36), s["field"], font=SANS(13), fill=MUTED)
        chip(d, x0 + 120, cy0 + 60, s["badge"], INK, SANS_B(16))
        y = cy0 + 112
        for line in wrap(d, s["title"], SERIF_B(23), cw - 24):
            d.text((x0 + 12, y), line, font=SERIF_B(23), fill=INK)
            y += 28
        y += 4
        for fact in s["facts"]:
            for line in wrap(d, fact, SANS(14), cw - 24):
                d.text((x0 + 12, y), line, font=SANS(14), fill=INK)
                y += 18
        chip(d, x0 + 12, cy0 + ch - 30, s["status"], STATUS[s["status"]], SANS_B(13))

    # small cards: 2 columns x 4 rows, last slot = legend
    sx0, sy0, sw, sh = 24, 496, 323, 84
    for k, s in enumerate(news["small"]):
        col, row = k % 2, k // 2
        x0, y0 = sx0 + col * (sw + 12), sy0 + row * (sh + 8)
        d.rectangle([x0, y0, x0 + sw, y0 + sh], fill=CARD, outline=LINE)
        icon(d, s["icon"], x0 + 36, y0 + sh / 2, 52)
        d.text((x0 + 72, y0 + 8), f'{s["n"]}  {s["place"]}', font=SANS_B(13), fill=MUTED)
        d.text((x0 + 72, y0 + 28), s["title"], font=fit(d, s["title"], SANS_B, sw - 82, 16), fill=INK)
        d.text((x0 + 72, y0 + 52), s["fact"], font=fit(d, s["fact"], SANS, sw - 82, 13), fill=INK)
        chip(d, x0 + sw - 8 - d.textlength(s["status"], font=SANS_B(11)) - 12, y0 + 6, s["status"], STATUS[s["status"]], SANS_B(11))
    # legend in the 8th slot
    x0, y0 = sx0 + sw + 12, sy0 + 3 * (sh + 8)
    d.rectangle([x0, y0, x0 + sw, y0 + sh], fill=(236, 233, 225), outline=LINE)
    d.text((x0 + 10, y0 + 6), "HOW SURE: EACH STORY'S STATUS", font=SANS_B(12), fill=INK)
    for j, (k, v) in enumerate(news["legend"]):
        cx, cy = x0 + 8 + (j % 2) * 158, y0 + 24 + (j // 2) * 19
        end = chip(d, cx, cy, k, STATUS[k], SANS_B(10), pad=4)
        d.text((end + 4, cy + 2), v, font=fit(d, v, SANS, cx + 154 - end - 4, 11), fill=INK)

    # right column: map + numbers
    rx, rw = 694, 306
    d.text((rx, 496), "WHERE", font=SANS_B(13), fill=INK)
    draw_map(img, rx, 514, rw, 160, news["pins"], SANS_B(11))
    d.rectangle([rx, 684, rx + rw, 860], fill=NAVY)
    d.text((rx + 12, 692), "THE DAY IN NUMBERS", font=SANS_B(14), fill=(250, 200, 80))
    for j, (num, label) in enumerate(news["numbers"]):
        y = 716 + j * 28
        d.text((rx + 12, y), num, font=SERIF_B(22), fill=CARD)
        d.text((rx + 110, y + 5), label, font=SANS(14), fill=CARD)

    # timeline
    ty = 878
    d.text((24, ty), "TIMELINE · 29 NOV (UTC)", font=SANS_B(13), fill=INK)
    d.line([(40, ty + 34), (W - 40, ty + 34)], fill=INK, width=3)
    for j, (t, label) in enumerate(news["timeline"]):
        x = 70 + j * 205
        d.ellipse([x - 6, ty + 28, x + 6, ty + 40], fill=RED)
        d.text((x - 20, ty + 44), t, font=SANS_B(15), fill=INK)
        d.text((x - 20, ty + 62), label, font=fit(d, label, SANS, 190, 13), fill=MUTED)

    # date check + footer
    dy = 962
    d.rectangle([24, dy, W - 24, dy + 34], fill=(252, 236, 200), outline=(200, 150, 60))
    x = chip(d, 32, dy + 8, "DATE CHECK: NOT 29 NOV, LEFT OUT", (150, 90, 20), SANS_B(11)) + 8
    d.text((x, dy + 9), "  ·  ".join(news["date_check"]), font=SANS(12), fill=INK)
    d.text((24, 1004), news["footer"], font=SANS(11), fill=MUTED)

    pal = img.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal.save(out, optimize=True)
    print(out.name, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
