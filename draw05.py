#!/usr/bin/env python3
"""Draw the 5 December 2026 news front page (1024x1024 PNG).

One-page newspaper: masthead, DATE CHECK bar, big-number strip, three
illustrated features, a world map with a numbered key, and a 30-row
two-column list (10 small illustrated stories + 20 briefs). All copy
comes from the verified stories in STORIES.md; nothing here is fetched
or invented at render time.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
W, H = 1024, 1024
MARGIN = 28

PAPER = (250, 247, 240)
INK = (26, 26, 26)
GREY = (107, 107, 107)
LIGHT_GREY = (214, 210, 200)
RED = (163, 22, 33)
BLUE = (20, 55, 90)
NAVY = (16, 42, 74)
SEA = (24, 68, 110)
WHITE = (255, 255, 255)
GOLD = (230, 200, 140)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


F_MAST = font(SERIF, 58)
F_DATE = font(SANS_B, 19)
F_BAR = font(SANS, 12)
F_BIG = font(SERIF, 30)
F_BIG_LAB = font(SANS_B, 11)
F_FEAT_H = font(SERIF, 17)
F_FEAT_B = font(SANS, 12)
F_TAG = font(SANS_B, 11)
F_LIST = font(SANS_B, 12)
F_SRC = font(SANS, 11)
F_MAP = font(SANS_B, 10)
F_KEY = font(SANS, 11)
F_KEY_H = font(SANS_B, 11)
F_FOOT = font(SANS, 11)
F_NUM = font(SANS_B, 11)


def wrap(text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_one_line(text, fnt, width):
    if fnt.getlength(text) <= width:
        return text
    words = text.split()
    while len(words) > 1 and fnt.getlength(" ".join(words) + " ...") > width:
        words.pop()
    return " ".join(words) + " ..."


# ---------------------------------------------------------------- data
FEATURES = [
    {
        "num": "01", "tag": "AFRICA · TUNISIA",
        "head": "23 migrants die as boat sinks off Tunisia",
        "brief": "At least 23 migrants, including four children, died "
                 "when their boat sank off Tunisia. 14-15 were rescued.",
        "src": "Reuters", "art": "boat",
    },
    {
        "num": "02", "tag": "ASIA · PAKISTAN",
        "head": "Militants seize hostages at Reko Diq mine",
        "brief": "Militants attacked Barrick's Reko Diq camp in "
                 "Balochistan and took hostages. A rescue operation is "
                 "under way.",
        "src": "Reuters", "art": "mine",
    },
    {
        "num": "03", "tag": "AMERICAS · USA",
        "head": "Fort Hood execution cleared for today",
        "brief": "The Supreme Court refused to halt Nidal Hasan's "
                 "execution. He dies by firing squad at 1 p.m. CT today.",
        "src": "Reuters", "art": "gavel",
    },
]

# small illustrated stories 04-13: (num, tag, headline, source, icon)
SMALLS = [
    ("04", "TEXAS", "Four deputies shot in hostage rescue", "USA Today", "shield"),
    ("05", "ODISHA", "Toxic liquor toll hits 32", "ObserverVoice", "bottle"),
    ("06", "USA", "Bolton sentenced to six months", "CNN", "gavel"),
    ("07", "ARIZONA", "Trump breaks ground at TSMC plant", "AZ Republic", "chip"),
    ("08", "WALL ST", "AI stocks plunge as Nvidia sinks 8%", "AP", "chart"),
    ("09", "RIYADH", "Saudi intercepts Houthi missile", "Reuters", "missile"),
    ("10", "HORMUZ", "US F-16 down; pilot rescued", "Reuters", "plane"),
    ("11", "PARIS", "Allies vow shadow-fleet crackdown", "AP", "ship"),
    ("12", "BRUSSELS", "EU pays Ukraine \u20ac1.79bn for defences", "EC", "coin"),
    ("13", "GAMBIA", "Gambians vote; Barrow seeks 3rd term", "The Point", "ballot"),
]

# briefs 14-33: (num, tag, headline, source)
BRIEFS = [
    ("14", "SWEDEN", "New 25-member coalition government", "Sweden Govt"),
    ("15", "OSCE", "Summit ends with no chair for 2027", "Rapporteur"),
    ("16", "BALKANS", "EU releases \u20ac338m to three states", "EC"),
    ("17", "SPACE", "EU Council backs space services agency", "Agence Eur."),
    ("18", "ENERGY", "EU plans stockpiling grid equipment", "LRT"),
    ("19", "TEHRAN", "Pezeshkian: Iran ready for US dialogue", "Reuters"),
    ("20", "GAZA", "Stabilisation force could enter in a month", "AP"),
    ("21", "ABU DHABI", "UAE hosts Greece PM Mitsotakis", "Reuters"),
    ("22", "MADAGASCAR", "Warrant issued for ex-president", "Reuters"),
    ("23", "SENEGAL", "Senegal protests CAF awards sweep", "AP"),
    ("24", "CAPE TOWN", "MPs act over 122-body funeral probe", "Sowetan"),
    ("25", "KENYA", "Ruto begins 10-day Mount Kenya tour", "Capital FM"),
    ("26", "IPOH", "Singapore, Malaysia leaders meet", "PMO Singapore"),
    ("27", "INDIA", "Narang takes charge as Olympic chief", "PTI"),
    ("28", "TOKYO", "Giant face balloon floats over park", "Dexerto"),
    ("29", "WASHINGTON", "Judge allows Kennedy Center closure", "Reuters"),
    ("30", "HAVANA", "Pilot held after Havana leaflet flight", "USA Today"),
    ("31", "MONTEVIDEO", "Lula draws Mercosur \u201cred line\u201d", "Reuters"),
    ("32", "ARKLATEX", "Tornado, blizzard threat looms today", "NWS"),
    ("33", "AUCKLAND", "Australia face NZ in Oceania finals", "FIBA"),
]

BIG_NUMBERS = [
    ("23", "DEAD, TUNISIA BOAT"),
    ("32", "ODISHA LIQUOR TOLL"),
    ("$265BN", "TSMC ARIZONA"),
    ("1,146,474", "GAMBIA VOTERS"),
    ("7.8%", "NVIDIA FALL"),
]

# map dots for stories 01-13: (num, lon, lat, dx, dy) offsets in px
DOTS = [
    ("01", 11.1, 35.5, 0, 0),
    ("02", 62.5, 29.0, 0, 0),
    ("03", -97.8, 31.0, -6, 0),
    ("04", -95.5, 30.3, 7, 5),
    ("05", 86.9, 21.5, 0, 0),
    ("06", -77.0, 38.9, -5, -4),
    ("07", -112.0, 33.4, 0, 0),
    ("08", -74.0, 40.7, 6, -3),
    ("09", 46.7, 24.7, 0, 0),
    ("10", 56.5, 26.5, 0, 0),
    ("11", 2.35, 48.9, -7, 0),
    ("12", 4.35, 50.85, 8, -2),
    ("13", -16.6, 13.5, 0, 0),
]

KEY = [
    "01 Mahdia, Tunisia", "02 Reko Diq, Pakistan", "03 Fort Hood, USA",
    "04 Conroe, Texas", "05 Odisha, India", "06 Washington, USA",
    "07 Phoenix, USA", "08 New York, USA", "09 Riyadh, Saudi Arabia",
    "10 Strait of Hormuz", "11 Paris, France", "12 Brussels, Belgium",
    "13 Banjul, Gambia",
]

# rough continent outlines in (lon, lat), for a stylised world map
LAND = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 26), (-85, 20), (-90, 15), (-95, 18), (-100, 22), (-110, 25),
     (-120, 32), (-125, 40), (-125, 48), (-140, 60), (-155, 58),
     (-165, 60), (-168, 66)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10),
     (-35, -15), (-40, -25), (-48, -30), (-55, -35), (-65, -40),
     (-70, -50), (-70, -55), (-75, -50), (-75, -40), (-80, -30),
     (-80, -20), (-80, -10), (-80, 10)],
    [(-17, 15), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (40, 15), (48, 11), (51, 10), (45, 0), (40, -10),
     (35, -20), (30, -30), (20, -35), (15, -30), (12, -18), (12, -5),
     (8, 4), (0, 5), (-8, 5), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (25, 65),
     (20, 70), (15, 70), (5, 60), (0, 55), (-5, 50), (-10, 45), (-10, 36)],
    [(30, 62), (40, 68), (60, 69), (80, 72), (100, 75), (120, 73),
     (140, 72), (160, 70), (178, 66), (170, 60), (160, 55), (150, 60),
     (140, 50), (130, 42), (127, 35), (120, 30), (110, 20), (105, 10),
     (100, 5), (95, 15), (90, 22), (85, 20), (80, 10), (75, 8),
     (70, 20), (60, 25), (55, 26), (50, 30), (45, 30), (40, 35),
     (35, 38), (30, 42), (30, 62)],
    [(114, -22), (114, -30), (120, -34), (130, -32), (140, -38),
     (150, -37), (153, -27), (150, -22), (145, -15), (142, -11),
     (135, -12), (130, -13), (125, -14), (120, -20), (114, -22)],
]


# ---------------------------------------------------------------- icons
def draw_icon(d, cx, cy, kind, color):
    s = 9  # half-size
    if kind == "shield":
        d.polygon([(cx, cy - s), (cx + s, cy - s + 3), (cx + s, cy + 2),
                   (cx, cy + s), (cx - s, cy + 2), (cx - s, cy - s + 3)],
                  fill=color)
    elif kind == "bottle":
        d.rectangle([cx - 4, cy - s, cx + 4, cy + s], fill=color)
        d.rectangle([cx - 2, cy - s - 4, cx + 2, cy - s], fill=color)
    elif kind == "gavel":
        d.rectangle([cx - s, cy - 5, cx + s, cy - 1], fill=color)
        d.line([cx, cy - 1, cx + 5, cy + s], fill=color, width=3)
        d.line([cx - s, cy + s, cx + s, cy + s], fill=color, width=2)
    elif kind == "chip":
        d.rectangle([cx - 6, cy - 6, cx + 6, cy + 6], outline=color, width=2)
        d.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=color)
        for dx in (-8, 0, 8):
            d.line([cx + dx, cy - 9, cx + dx, cy - 6], fill=color, width=2)
            d.line([cx + dx, cy + 6, cx + dx, cy + 9], fill=color, width=2)
    elif kind == "chart":
        d.line([cx - s, cy + 4, cx - 3, cy - 2, cx + 2, cy + 1, cx + s, cy - s],
               fill=color, width=2)
        d.polygon([(cx + s, cy - s), (cx + s - 5, cy - s), (cx + s, cy - s + 5)],
                  fill=color)
    elif kind == "missile":
        d.polygon([(cx, cy - s - 2), (cx + 4, cy - 2), (cx + 4, cy + 4),
                   (cx, cy + s), (cx - 4, cy + 4), (cx - 4, cy - 2)],
                  fill=color)
    elif kind == "plane":
        d.polygon([(cx - s, cy), (cx - 2, cy - 4), (cx + s, cy - 1),
                   (cx + s, cy + 1), (cx - 2, cy + 4)], fill=color)
    elif kind == "ship":
        d.polygon([(cx - s, cy + 1), (cx + s, cy + 1), (cx + s - 3, cy + s),
                   (cx - s + 3, cy + s)], fill=color)
        d.rectangle([cx - 5, cy - s + 2, cx + 5, cy], fill=color)
    elif kind == "coin":
        d.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=2)
        d.text((cx - 4, cy - 7), "\u20ac", font=F_NUM, fill=color)
    elif kind == "ballot":
        d.rectangle([cx - 6, cy - 2, cx + 6, cy + s], outline=color, width=2)
        d.line([cx - 8, cy - 6, cx - 1, cy + 1, cx + 8, cy - s], fill=color,
               width=2)


def draw_feature_art(d, box, kind):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "boat":
        d.rectangle(box, fill=SEA)
        d.ellipse([x0 + 18, y0 + 12, x0 + 52, y0 + 46], fill=(250, 247, 240))
        d.polygon([(x0 + 30, y0 + 58), (x0 + 120, y0 + 58), (x0 + 105, y0 + 75),
                   (x0 + 45, y0 + 75)], fill=WHITE)
        d.line([x0 + 75, y0 + 12, x0 + 75, y0 + 58], fill=WHITE, width=3)
        d.polygon([(x0 + 75, y0 + 14), (x0 + 75, y0 + 52),
                   (x0 + 108, y0 + 52)], fill=WHITE)
        for wy in (y0 + 62, y0 + 70):
            d.arc([x0 + 10, wy, x0 + 60, wy + 12], 0, 180, fill=WHITE, width=2)
            d.arc([x0 + 70, wy, x0 + 120, wy + 12], 0, 180, fill=WHITE,
                  width=2)
        d.ellipse([x1 - 46, y0 + 8, x1 - 16, y0 + 38], outline=(255, 120, 90),
                  width=4)
    elif kind == "mine":
        d.rectangle(box, fill=(74, 58, 40))
        d.polygon([(x0, y1), (cx - 60, y0 + 26), (cx + 30, y0 + 8),
                   (cx + 90, y0 + 30), (x1, y1)], fill=(52, 40, 28))
        d.polygon([(cx - 60, y0 + 26), (cx - 28, y0 + 10), (cx + 6, y0 + 22)],
                  fill=(250, 247, 240))
        d.line([cx + 30, y0 + 8, cx + 30, y0 + 30], fill=GOLD, width=2)
        d.polygon([(cx + 30, y0 + 8), (cx + 30, y0 + 20), (cx + 48, y0 + 14)],
                  fill=RED)
        d.pieslice([cx - 20, y1 - 56, cx + 20, y1 - 16], 180, 360,
                   fill=(12, 9, 6))
        d.pieslice([cx - 12, y1 - 44, cx + 12, y1 - 20], 180, 360,
                   fill=(255, 190, 90))
        for px, py in ((x0 + 22, y0 + 56), (x1 - 34, y0 + 22),
                       (x1 - 66, y0 + 62)):
            d.ellipse([px, py, px + 5, py + 5], fill=GOLD)
    else:  # gavel: courthouse with pediment, columns, base, gold gavel
        d.rectangle(box, fill=NAVY)
        d.polygon([(x0 + 30, y0 + 26), (x1 - 30, y0 + 26), (cx, y0 + 6)],
                  fill=WHITE)
        d.polygon([(cx - 7, y0 + 8), (cx + 7, y0 + 8), (cx, y0 + 22)],
                  fill=GOLD)
        for i, bx in enumerate((x0 + 34, x0 + 96, x0 + 158, x0 + 220)):
            d.rectangle([bx, y0 + 30, bx + 16, y1 - 26], fill=WHITE)
        d.line([x0 + 16, y1 - 24, x1 - 16, y1 - 24], fill=WHITE, width=3)
        d.rectangle([cx - 46, y1 - 20, cx + 30, y1 - 10], fill=GOLD)
        d.line([cx + 4, y1 - 15, cx + 34, y1 - 2], fill=GOLD, width=4)


# ---------------------------------------------------------------- render
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN

    # masthead
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=F_MAST)
    d.text(((W - tw) / 2, 12), title, font=F_MAST, fill=INK)
    date = "SATURDAY 5 DECEMBER 2026"
    dw = d.textlength(date, font=F_DATE)
    d.text(((W - dw) / 2, 74), date, font=F_DATE, fill=RED)
    d.line([x0, 100, x1, 100], fill=INK, width=2)
    d.line([x0, 104, x1, 104], fill=INK, width=1)

    # DATE CHECK bar
    bar = ("DATE CHECK: all 33 stories happened or were first reported on "
           "5 Dec 2026 (any time zone); * = scheduled today; "
           "\u2020 = carried \u2014 see STORIES.md")
    d.text((x0, 110), bar, font=F_BAR, fill=GREY)

    # big-number strip
    y = 128
    d.line([x0, y, x1, y], fill=LIGHT_GREY, width=1)
    cell_w = (x1 - x0) / 5
    for i, (num, lab) in enumerate(BIG_NUMBERS):
        cx = x0 + cell_w * i + cell_w / 2
        nw = d.textlength(num, font=F_BIG)
        d.text((cx - nw / 2, y + 5), num, font=F_BIG, fill=RED)
        lw = d.textlength(lab, font=F_BIG_LAB)
        d.text((cx - lw / 2, y + 40), lab, font=F_BIG_LAB, fill=INK)
        if i:
            d.line([x0 + cell_w * i, y + 6, x0 + cell_w * i, y + 52],
                   fill=LIGHT_GREY, width=1)
    d.line([x0, y + 58, x1, y + 58], fill=INK, width=2)

    # feature cards
    fy, fh = 194, 200
    cw = (x1 - x0 - 24) / 3
    for i, feat in enumerate(FEATURES):
        fx = x0 + i * (cw + 12)
        d.rectangle([fx, fy, fx + cw, fy + fh], outline=INK, width=1)
        draw_feature_art(d, (fx + 1, fy + 1, fx + cw - 1, fy + 80),
                         feat["art"])
        d.text((fx + 10, fy + 88),
               feat["num"] + "  " + feat["tag"] + "  \u2014  " + feat["src"],
               font=F_TAG, fill=RED)
        head_lines = wrap(feat["head"], F_FEAT_H, cw - 20)
        hy = fy + 104
        for line in head_lines[:2]:
            d.text((fx + 10, hy), line, font=F_FEAT_H, fill=INK)
            hy += 21
        brief_lines = wrap(feat["brief"], F_FEAT_B, cw - 20)
        by = fy + 104 + 21 * len(head_lines[:2]) + 2
        for line in brief_lines[:3]:
            d.text((fx + 10, by), line, font=F_FEAT_B, fill=INK)
            by += 15

    # world map strip with key
    my0, my1 = 402, 566
    d.rectangle([x0, my0, x1, my1], outline=INK, width=1)
    map_w, map_h = 420, 156
    mx0, my_top = x0 + 10, my0 + 6
    mx1, my_bot = mx0 + map_w, my_top + map_h

    def project(lon, lat):
        px = mx0 + (lon + 180) / 360 * (mx1 - mx0)
        py = my_top + (75 - lat) / 135 * (my_bot - my_top)
        return (px, py)

    for poly in LAND:
        d.polygon([project(lon, lat) for lon, lat in poly],
                  fill=(206, 202, 190), outline=(150, 146, 134))
    for num, lon, lat, dx, dy in DOTS:
        px, py = project(lon, lat)
        px += dx
        py += dy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=WHITE, width=1)
        nw = d.textlength(num, font=F_MAP)
        d.text((px - nw / 2, py - 6), num, font=F_MAP, fill=WHITE)
    kx = mx1 + 18
    d.text((kx, my0 + 8), "WORLD MAP \u2014 stories 01\u201313",
           font=F_KEY_H, fill=INK)
    for i, entry in enumerate(KEY):
        col = i // 7
        row = i % 7
        ex = kx + col * 250
        ey = my0 + 28 + row * 17
        d.text((ex, ey), entry, font=F_KEY, fill=INK)
    d.text((kx, my1 - 16), "Dots 03/04, 06/08 and 11/12 are offset",
           font=F_KEY, fill=GREY)

    # 30-row list: smalls 04-13 then briefs 14-33, two columns
    rows = [(n, t, h, s, ic) for (n, t, h, s, ic) in SMALLS]
    rows += [(n, t, h, s, None) for (n, t, h, s) in BRIEFS]
    ly = 574
    row_h = 27
    col_w = (x1 - x0 - 16) / 2
    for idx, (num, tag, head, src, icon) in enumerate(rows):
        col = idx // 15
        row = idx % 15
        rx = x0 + col * (col_w + 16)
        ry = ly + row * row_h
        d.ellipse([rx, ry + 2, rx + 19, ry + 21], fill=RED)
        nw = d.textlength(num, font=F_NUM)
        d.text((rx + (19 - nw) / 2, ry + 5), num, font=F_NUM, fill=WHITE)
        tx = rx + 24
        if icon:
            draw_icon(d, tx + 9, ry + 12, icon, BLUE)
            tx += 20
        line = f"{tag} \u2014 {head} ({src})"
        line = fit_one_line(line, F_LIST, col_w - (tx - rx) - 4)
        d.text((tx, ry + 4), line, font=F_LIST, fill=INK)
        if row < 14:
            d.line([rx, ry + row_h - 4, rx + col_w, ry + row_h - 4],
                   fill=(232, 228, 218), width=1)

    # footer
    d.line([x0, 986, x1, 986], fill=INK, width=1)
    foot = ("THE WORLD TODAY \u00b7 Saturday 5 December 2026 \u00b7 "
            "33 verified stories \u00b7 Sources in STORIES.md \u00b7 "
            "make.fun daily news image")
    fw = d.textlength(foot, font=F_FOOT)
    d.text(((W - fw) / 2, 992), foot, font=F_FOOT, fill=GREY)

    img.save(OUT, "PNG", optimize=True)
    data = open(OUT, "rb").read()
    print(f"saved {OUT}: {len(data)} bytes")
    print("sha256:", hashlib.sha256(data).hexdigest())
    print("size:", Image.open(OUT).size)


if __name__ == "__main__":
    render()
