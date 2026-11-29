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
    [(172, -34), (178, -38), (174, -42), (167, -46), (170, -41)],
    [(130, 31), (135, 34), (141, 38), (142, 44), (139, 40), (133, 35)],
]


def draw_map(img, x0, y0, w, h, pins, fpin):
    # drawn on its own tile so the continents are clipped to the frame
    tile = Image.new("RGB", (w, h), (214, 228, 240))
    t = ImageDraw.Draw(tile)
    lon0, lon1, lat0, lat1 = -128, 180, 72, -56

    def proj(lon, lat):
        return (lon - lon0) / (lon1 - lon0) * w, (lat - lat0) / (lat1 - lat0) * h

    for poly in CONTINENTS:
        t.polygon([proj(*p) for p in poly], fill=(196, 191, 176), outline=(160, 155, 140))
    placed = []
    r = 7
    for n, lat, lon in pins:
        px, py = proj(lon, lat)
        px, py = min(max(px, r + 1), w - r - 2), min(max(py, r + 1), h - r - 2)  # keep whole pin inside the frame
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

    # counts, worked out from the stories themselves
    stories = news["main"] + news["small"] + news["also"]
    per_region = {}
    for s in stories:
        per_region[s["region"]] = per_region.get(s["region"], 0) + 1
    fields = {s["field"] for s in stories}
    stats = f"{len(stories)} STORIES · {len(per_region)} REGIONS · {len(fields)} FIELDS"
    d.text((W - 24 - d.textlength(stats, font=SANS_B(15)), 18), stats, font=SANS_B(15), fill=NAVY)
    x = 24
    for r in sorted(per_region, key=lambda k: (-per_region[k], news["region_order"].index(k))):
        x = chip(d, x, 138, f"{r} {per_region[r]}", NAVY, SANS_B(12)) + 6

    # the day in UTC: one thin strip
    d.rectangle([24, 162, W - 24, 184], fill=INK)
    x = chip(d, 24, 162, "THE DAY IN UTC", RED, SANS_B(12), pad=8) + 6
    strip = "   ".join(f"{t} {label}" for t, label in news["utc"])
    fs = fit(d, strip, SANS, W - 32 - x, 13)
    for t, label in news["utc"]:
        d.text((x, 166), t, font=SANS_B(fs.size), fill=(250, 200, 80))
        x += d.textlength(t + " ", font=SANS_B(fs.size))
        d.text((x, 166), label, font=fs, fill=CARD)
        x += d.textlength(label + "   ", font=fs)

    # three main cards: band with icon, badge and status; title; two lines of fact
    cw, cy0, ch = 318, 194, 200
    for i, s in enumerate(news["main"]):
        x0 = 24 + i * (cw + 15)
        d.rectangle([x0, cy0, x0 + cw, cy0 + ch], fill=CARD, outline=LINE)
        d.rectangle([x0, cy0, x0 + cw, cy0 + 84], fill=(236, 233, 225))
        icon(d, s["icon"], x0 + 52, cy0 + 42, 70)
        d.text((x0 + 104, cy0 + 10), f'{s["n"]}  {s["place"]}', font=fit(d, f'{s["n"]}  {s["place"]}', SANS_B, cw - 112, 16), fill=INK)
        d.text((x0 + 104, cy0 + 31), s["field"], font=SANS(12), fill=MUTED)
        end = chip(d, x0 + 104, cy0 + 50, s["badge"], INK, SANS_B(15))
        chip(d, end + 6, cy0 + 53, s["status"], STATUS[s["status"]], SANS_B(11))
        y = cy0 + 92
        for line in wrap(d, s["title"], SERIF_B(23), cw - 24)[:2]:
            d.text((x0 + 12, y), line, font=SERIF_B(23), fill=INK)
            y += 28
        y += 4
        for fact in s["facts"][:2]:
            d.text((x0 + 12, y), fact, font=fit(d, fact, SANS, cw - 24, 14), fill=INK)
            y += 18

    # small cards: 2 columns x 4 rows, last slot = date check
    sx0, sy0, sw, sh = 24, 404, 323, 76
    for k, s in enumerate(news["small"]):
        col, row = k % 2, k // 2
        x0, y0 = sx0 + col * (sw + 12), sy0 + row * (sh + 8)
        d.rectangle([x0, y0, x0 + sw, y0 + sh], fill=CARD, outline=LINE)
        icon(d, s["icon"], x0 + 36, y0 + sh / 2, 52)
        stw = d.textlength(s["status"], font=SANS_B(11)) + 12
        head = f'{s["n"]}  {s["place"]}'
        d.text((x0 + 72, y0 + 7), head, font=fit(d, head, SANS_B, sw - 90 - stw, 13), fill=MUTED)
        d.text((x0 + 72, y0 + 27), s["title"], font=fit(d, s["title"], SANS_B, sw - 82, 16), fill=INK)
        d.text((x0 + 72, y0 + 50), s["fact"], font=fit(d, s["fact"], SANS, sw - 82, 13), fill=INK)
        chip(d, x0 + sw - 8 - stw, y0 + 6, s["status"], STATUS[s["status"]], SANS_B(11))
    # date check in the 8th slot: stories seen but left out as another day's news
    x0, y0 = sx0 + sw + 12, sy0 + 3 * (sh + 8)
    d.rectangle([x0, y0, x0 + sw, y0 + sh], fill=(252, 236, 200), outline=(200, 150, 60))
    chip(d, x0 + 8, y0 + 5, "DATE CHECK: NOT 29 NOV, LEFT OUT", (150, 90, 20), SANS_B(11))
    for j, line in enumerate(news["date_check"]):
        d.text((x0 + 10, y0 + 25 + j * 12), line, font=fit(d, line, SANS, sw - 20, 11), fill=INK)

    # right column: map + numbers
    rx, rw = 694, 306
    pins = [(s["n"], *s["pin"]) for s in stories if "pin" in s]
    draw_map(img, rx, sy0, rw, 166, pins, SANS_B(9))
    chip(d, rx + 4, sy0 + 4, "WHERE", INK, SANS_B(10), pad=4)
    ny0, ny1 = sy0 + 172, sy0 + 4 * sh + 3 * 8
    d.rectangle([rx, ny0, rx + rw, ny1], fill=NAVY)
    d.text((rx + 12, ny0 + 7), "THE DAY IN NUMBERS", font=SANS_B(14), fill=(250, 200, 80))
    for j, (num, label) in enumerate(news["numbers"]):
        y = ny0 + 28 + j * 24
        d.text((rx + 12, y), num, font=SERIF_B(20), fill=CARD)
        d.text((rx + 100, y + 4), label, font=fit(d, label, SANS, rw - 108, 14), fill=CARD)

    # the numbered list of the rest of the day
    ly = sy0 + 4 * sh + 3 * 8 + 12
    d.text((24, ly), "ALSO ON SUNDAY 29 NOVEMBER", font=SANS_B(15), fill=RED)
    d.line([(24 + d.textlength("ALSO ON SUNDAY 29 NOVEMBER", font=SANS_B(15)) + 10, ly + 9), (W - 24, ly + 9)], fill=LINE, width=1)
    items = news["also"]
    rows = (len(items) + 1) // 2
    colw, rowh = (W - 48 - 20) // 2, 21
    for k, s in enumerate(items):
        x0 = 24 + (k // rows) * (colw + 20)
        y0 = ly + 24 + (k % rows) * rowh
        num = f'{s["n"]}'
        d.text((x0, y0), num, font=SANS_B(13), fill=RED)
        x = x0 + 24
        d.text((x, y0), s["place"], font=SANS_B(13), fill=INK)
        x += d.textlength(s["place"] + "  ", font=SANS_B(13))
        d.text((x, y0 + 1), s["text"], font=fit(d, s["text"], SANS, x0 + colw - x, 12), fill=INK)

    # footer: status legend, then sources
    fy = H - 44
    x = 24
    d.text((x, fy + 2), "HOW SURE:", font=SANS_B(11), fill=INK)
    x += d.textlength("HOW SURE: ", font=SANS_B(11))
    for k, v in news["legend"]:
        x = chip(d, x, fy, k, STATUS[k], SANS_B(10), pad=4) + 4
        d.text((x, fy + 2), v, font=SANS(11), fill=MUTED)
        x += d.textlength(v, font=SANS(11)) + 12
    d.text((24, H - 22), news["footer"], font=fit(d, news["footer"], SANS, W - 48, 11), fill=MUTED)

    pal = img.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal.save(out, optimize=True)
    print(out.name, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
