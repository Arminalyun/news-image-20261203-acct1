#!/usr/bin/env python3
"""Build the news-image-20261203 entry: 'THE WORLD IN ONE DAY'.

Fresh code written for 3 December 2026. Renders a 1024x1024 flat-vector
newspaper front page with Pillow: 3 big heroes, 6 small heroes, 4 scenes,
a 15-dot world map, a 29-item ALSO list, a UTC timeline, a DATE CHECK bar
and a sources footer. Deterministic: no clock, no randomness, no network.
Run: python3 build.py  ->  writes entry.png next to this file.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 227)
INK = (26, 26, 26)
INK_SOFT = (74, 74, 74)
NAVY = (24, 58, 112)
NAVY_DARK = (16, 40, 80)
RED = (182, 38, 38)
CREAM = (250, 246, 236)
GOLD = (198, 154, 44)
TEAL = (12, 122, 122)
RULE = (26, 26, 26)
LIGHT_LINE = (190, 180, 160)

REGION_COLORS = {
    "N. America": (23, 94, 168),
    "S. America": (41, 148, 90),
    "W. Europe": (24, 58, 112),
    "E. Europe": (182, 38, 38),
    "Middle East": (198, 96, 24),
    "Africa": (146, 96, 44),
    "S. Asia": (116, 76, 158),
    "E. Asia": (12, 122, 122),
    "SE Asia": (178, 52, 120),
    "Oceania": (64, 130, 170),
}
REGIONS = list(REGION_COLORS.keys())

# ---------------------------------------------------------------- fonts
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(size, bold=False, serif=False):
    path = (SERIF_B if serif else SANS_B) if bold else (SERIF if serif else SANS)
    return ImageFont.truetype(path, size)


def tw(draw, text, f):
    return draw.textlength(text, font=f)


def wrap(draw, text, f, width):
    """Greedy word wrap; returns list of lines that fit `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, f, fill=INK, leading=None):
    if leading is None:
        leading = f.size + 3
    for line in lines:
        draw.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def tracked(draw, cx, y, text, f, fill=INK, gap=3):
    """Draw `text` centered on cx with letter tracking."""
    widths = [draw.textlength(ch, font=f) for ch in text]
    total = sum(widths) + gap * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=f, fill=fill)
        x += w + gap
    return total


def kicker_chip(draw, x, y, text, fg, bg=None):
    """Small caps region tag; returns width used."""
    f = font(9, bold=True)
    w = draw.textlength(text, font=f) + 10
    if bg is not None:
        draw.rounded_rectangle([x, y, x + w, y + 14], radius=2, fill=bg)
        draw.text((x + 5, y + 2), text, font=f, fill=fg)
    else:
        draw.text((x, y + 2), text, font=f, fill=fg)
    return w


def hline(draw, x0, x1, y, width=1, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- data
# (n, region, headline, deck, scene painter key, big number, number caption)
BIG = [
    dict(n=1, region="E. Europe",
         title="Drone hits Kyiv mall, four killed",
         deck="A Russian drone struck the Oasis mall in Obolon minutes "
              "after an all-clear, on the third straight day of daytime "
              "strikes. More than 30 people were hurt.",
         scene="kyiv", bignum="4 DEAD", bigcap="30+ HURT IN KYIV"),
    dict(n=2, region="W. Europe",
         title="November passes 2°C for the first time",
         deck="Copernicus puts November 2.05°C above pre-industrial "
              "levels — the first month ever past 2°C. One month is not "
              "the Paris average, but the margin keeps shrinking.",
         scene="heat", bignum="2.05°C", bigcap="FIRST MONTH EVER"),
    dict(n=3, region="E. Asia",
         title="Kim ends three-day state visit to China",
         deck="Kim Jong Un toured Tianjin port and a smart factory before "
              "boarding his armoured train home, closing a three-day "
              "state visit that put the two allies' ties on display.",
         scene="kim", bignum="3 DAYS", bigcap="TIANJIN PORT"),
]

SMALL = [
    dict(n=4, region="Africa",
         title="Boat capsizes off Mauritania; up to 224 feared dead",
         deck="A migrant boat sank off the coast; 171 people survived. "
              "It is one of the deadliest crossings of the year.",
         scene="boat", bignum="224", bigcap="FEARED DEAD"),
    dict(n=5, region="S. Asia",
         title="India votes to grow parliament to 850 seats",
         deck="The upper house backed the bill 177–65. State legislatures "
              "must still ratify it before the 2029 elections.",
         scene="india", bignum="850", bigcap="SEATS · 177–65"),
    dict(n=6, region="S. Asia",
         title="Nepal lists 3,915 flood missing as dead",
         deck="Officials classified 3,292 Nepalis and 623 foreigners "
              "from the August glacier floods as dead. Toll now 5,366.",
         scene="nepal", bignum="3,915", bigcap="MISSING → DEAD"),
    dict(n=7, region="N. America",
         title="Senate grills Nvidia chief on China chips",
         deck="Jensen Huang vowed a probe into chips allegedly diverted "
              "to China and warned blunt bans would aid rivals.",
         scene="nvidia", bignum="HUANG", bigcap="SENATE HEARING"),
    dict(n=8, region="N. America",
         title="Europa Clipper sweeps past Earth",
         deck="NASA's probe flew about 3,200 km off Africa, calibrating "
              "nine instruments on its way to Jupiter.",
         scene="clipper", bignum="3,200 KM", bigcap="OFF AFRICA"),
    dict(n=9, region="Middle East",
         title="Winter storm floods 67 Gaza tent camps",
         deck="Heavy rain swamped displaced families' shelters, "
              "affecting 4,902 families across the strip.",
         scene="gaza", bignum="67", bigcap="CAMPS FLOODED"),
]

SCENES = [
    dict(n=10, region="Middle East",
         title="Debris hits Riyadh tower; 4 hurt",
         deck="Houthi missile debris struck an office tower.",
         scene="riyadh", bignum="4 HURT"),
    dict(n=11, region="W. Europe",
         title="EU agrees to curb Russian visas",
         deck="An eight-step plan cuts non-essential travel.",
         scene="visa", bignum="8 STEPS"),
    dict(n=12, region="N. America",
         title="US jobless claims lowest since 1969",
         deck="Weekly filings fell to 181,000.",
         scene="claims", bignum="181,000"),
    dict(n=13, region="Africa",
         title="Ethiopia backs presidency overhaul",
         deck="Parliament ratified the change; election in 2027.",
         scene="ethiopia", bignum="2027"),
]

# ALSO items: (n, region, one-line headline, short tag)
ALSO = [
    (14, "W. Europe", "El Niño strongest since 1950", "WMO"),
    (15, "Africa", "Rebels force 1,700+ to flee DR Congo", "IRC"),
    (16, "S. America", "Brazil enacts security amendment", "CONGRESS"),
    (17, "Oceania", "M5.3 quake shakes Queensland coast", "MACKAY"),
    (18, "W. Europe", "EU faults Meta over AI scam ads", "COMMISSION"),
    (19, "N. America", "Trump signs energy permitting law", "WHITE HOUSE"),
    (20, "Oceania", "BHP & Lundin approve $8.7b mine", "COPPER-GOLD"),
    (21, "W. Europe", "Brent falls 2.5% to $92.94", "US SUPPLY"),
    (22, "N. America", "Wall St mixed; Nasdaq +0.3%", "CLOSE"),
    (23, "E. Asia", "Yen breaches 161 per dollar", "FX TALKS"),
    (24, "Middle East", "Six MPs back Eisenkot vs Netanyahu", "KNESSET"),
    (25, "Middle East", "Hezbollah supporters clash in Beirut", "ARMY"),
    (26, "Middle East", "Guards allege Hormuz mine; US doubts", "NO PROOF"),
    (27, "SE Asia", "Malaysia court clears Muhyiddin", "SEDITION"),
    (28, "W. Europe", "Chess Game 8 drawn; Sindarov 5–3", "GENEVA"),
    (29, "E. Europe", "Drone strike hits Kharkiv homes", "KHARKIV"),
    (30, "SE Asia", "Myanmar airstrikes kill 59+ in 3 days", "WITNESSES"),
    (31, "SE Asia", "Duterte faces ICC crimes hearing", "THE HAGUE"),
    (32, "E. Asia", "Pentagon: China tests space weapons", "REPORT"),
    (33, "SE Asia", "Papua riots leave 12 dead", "INDONESIA"),
    (34, "W. Europe", "Norway names Nobel Peace winner", "OSLO"),
    (35, "Middle East", "LNG tankers reroute around Hormuz", "SHIPPING"),
    (36, "N. America", "Haiti retakes Carrefour power plant", "JOINT FORCE"),
    (37, "E. Asia", "Japan rejects China claim at Senkaku", "PATROLS"),
    (38, "SE Asia", "Cambodia seizes 3 N. Korean ships", "US DOCUMENT"),
    (39, "W. Europe", "Denmark joins France nuclear pact", "PARIS"),
    (40, "N. America", "NSA warns AI threatens encryption", "POST-QUANTUM"),
    (41, "W. Europe", "15,754 reach Canary Islands in Nov", "IOM"),
    (42, "Oceania", "Australia approves biggest coal mine", "HVO · NSW"),
]

UTC_EVENTS = [
    ("08:00", "Nepal: 3,915 declared dead"),
    ("10:00", "Kyiv mall hit"),
    ("13:00", "India bill 177–65"),
    ("15:00", "Nvidia faces Senate"),
    ("18:00", "Gaza camps flood"),
    ("21:00", "Clipper flies by"),
]

DATE_CHECK = ("NOT 3 DEC:  Mexico M6.8 quake 30 Nov  ·  Michael Caine died 1 Dec, aged 93  ·  "
              "Hasina return delayed to 4 Dec  ·  US cut UAE branch of United Bank Pakistan, 4 Dec")

# Map dots: (story n, lon, lat, label, label side 'l'/'r', label dy,
#            display offset dx, display offset dy)
# Offsets nudge clustered dots apart on the map (cartographic practice);
# the leader line still points at the true-ish spot.
DOTS = [
    (1, 30.5, 50.5, "KYIV", "r", -9, 0, 0),
    (4, 17.0, 20.9, "MAURITANIA", "l", 8, 0, 0),
    (5, 77.2, 28.6, "NEW DELHI", "r", 8, -6, 6),
    (6, 85.3, 27.7, "KATHMANDU", "r", -9, 6, -6),
    (7, -77.0, 38.9, "WASHINGTON", "r", -5, 0, 0),
    (9, 34.5, 31.5, "GAZA", "l", 2, -5, -5),
    (10, 46.7, 24.6, "RIYADH", "r", -2, 0, 0),
    (11, 4.4, 50.8, "BRUSSELS", "l", -9, -7, -5),
    (13, 38.7, 9.0, "ADDIS ABABA", "r", 7, 0, 0),
    (15, 15.3, -4.3, "KINSHASA", "r", 8, 0, 0),
    (17, 148.5, -21.3, "MACKAY", "l", 8, 0, 0),
    (27, 106.9, -6.7, "JAKARTA", "r", 7, 0, 0),
    (28, 6.1, 46.2, "GENEVA", "r", 9, 7, 7),
    (36, -72.3, 18.5, "PORT-AU-PRINCE", "r", 14, 0, 0),
    (38, 104.9, 11.5, "PHNOM PENH", "r", -9, 0, 0),
]

NUMBERS = [
    ("42", "STORIES"), ("10", "REGIONS"), ("2.05°C", "NOVEMBER HEAT"),
    ("4", "DEAD IN KYIV"), ("850", "SEATS IN INDIA"), ("181,000", "US JOBLESS CLAIMS"),
]

# ---------------------------------------------------------------- scenes
# Each painter draws a flat-vector illustration in (x, y, w, h) and puts a
# big-number chip at the bottom. All coordinates are local to the box.

def scene_kyiv(d, x, y, w, h, bignum, bigcap):
    # dusk sky bands, mall, drone, smoke, rubble, ambulance
    d.rectangle([x, y, x + w, y + h], fill=(58, 42, 78))
    d.rectangle([x, y + h * 0.45, x + w, y + h], fill=(40, 30, 58))
    d.ellipse([x + w * 0.78, y + 6, x + w * 0.92, y + 20], fill=(240, 170, 80))
    # mall block with glass facade
    mx, my, mw, mh = x + 14, y + 22, w - 90, h - 38
    d.rectangle([mx, my, mx + mw, my + mh], fill=(70, 70, 88))
    d.rectangle([mx, my, mx + mw, my + 8], fill=(52, 52, 66))
    for r in range(2):
        for c in range(6):
            wx0 = mx + 8 + c * (mw - 16) // 6
            wy0 = my + 13 + r * (mh - 18) // 2
            lit = (r + c) % 3 != 0
            d.rectangle([wx0, wy0, wx0 + (mw - 16) // 6 - 5, wy0 + (mh - 18) // 2 - 4],
                        fill=(252, 214, 110) if lit else (44, 44, 58))
    d.rectangle([mx + mw // 2 - 30, my + 1, mx + mw // 2 + 30, my + 11], fill=(250, 246, 236))
    d.text((mx + mw // 2 - 25, my + 2), "OASIS", font=font(8, bold=True), fill=(26, 26, 26))
    # fire glow at the impact point, right end of the roof
    d.ellipse([mx + mw - 26, my - 8, mx + mw - 6, my + 8], fill=(240, 110, 30))
    d.ellipse([mx + mw - 20, my - 3, mx + mw - 12, my + 5], fill=(252, 210, 60))
    # searchlight beams sweeping up from the roof
    d.line([(mx + 30, my), (mx + 6, y + 2)], fill=(250, 240, 180), width=2)
    d.line([(mx + mw - 60, my), (mx + mw - 84, y + 2)], fill=(250, 240, 180), width=2)
    # second drone, smaller, upper right, with motion trail
    dx2, dy2 = x + w - 66, y + 6
    d.line([(dx2 - 14, dy2 + 3), (dx2 - 2, dy2 + 3)], fill=(200, 200, 210), width=2)
    d.ellipse([dx2, dy2, dx2 + 11, dy2 + 6], fill=(16, 16, 16))
    d.ellipse([dx2 - 5, dy2 - 3, dx2 + 3, dy2 + 1], fill=(16, 16, 16))
    d.ellipse([dx2 + 8, dy2 - 3, dx2 + 16, dy2 + 1], fill=(16, 16, 16))
    # drone silhouette top left, flying in toward the mall, with motion trail
    dx, dy = x + 34, y + 8
    d.line([(dx - 20, dy + 4), (dx - 4, dy + 4)], fill=(200, 200, 210), width=2)
    d.ellipse([dx, dy, dx + 16, dy + 8], fill=(16, 16, 16))
    for ox in (-8, 12):
        d.ellipse([dx + ox, dy - 4, dx + ox + 12, dy + 1], fill=(16, 16, 16))
        d.line([(dx + 8, dy + 4), (dx + ox + 6, dy)], fill=(16, 16, 16), width=2)
    d.line([(dx + 8, dy + 8), (dx + 8, dy + 14)], fill=(16, 16, 16), width=2)
    # smoke plume
    for cx, cy, r in [(mx + mw - 30, my - 2, 12), (mx + mw - 14, my - 10, 15),
                      (mx + mw + 2, my - 18, 11)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 120, 130))
    # rubble + ambulance at street level
    ry = y + h - 14
    # dashed street lane marking, left of the ambulance
    for sx0 in range(x + 8, x + w - 84, 16):
        d.line([(sx0, ry + 8), (sx0 + 8, ry + 8)], fill=(220, 210, 160), width=2)
    d.polygon([(x + 8, ry), (x + 40, ry - 10), (x + 70, ry)], fill=(120, 118, 112))
    d.polygon([(x + 46, ry), (x + 78, ry - 7), (x + 104, ry)], fill=(96, 94, 88))
    d.rectangle([x + w - 74, ry - 12, x + w - 34, ry], fill=(250, 250, 250))
    d.rectangle([x + w - 74, ry - 12, x + w - 34, ry - 8], fill=(182, 38, 38))
    d.rectangle([x + w - 56, ry - 9, x + w - 48, ry - 3], fill=(182, 38, 38))
    d.ellipse([x + w - 68, ry - 4, x + w - 60, ry + 4], fill=(20, 20, 20))
    d.ellipse([x + w - 44, ry - 4, x + w - 36, ry + 4], fill=(20, 20, 20))
    # number chip sits fully inside the scene box (2px inset from the bottom)
    _numchip(d, x + 6, y + h - 32, bignum, bigcap, RED)


def scene_heat(d, x, y, w, h, bignum, bigcap):
    # red-hot background, globe, thermometer, rising bars
    d.rectangle([x, y, x + w, y + h], fill=(150, 30, 26))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(120, 22, 20))
    # globe left
    cx, cy, r = x + 52, y + h // 2 - 4, 34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 110, 190))
    d.ellipse([cx - 22, cy - 26, cx + 2, cy - 8], fill=(74, 160, 90))
    d.ellipse([cx - 6, cy + 4, cx + 24, cy + 24], fill=(74, 160, 90))
    d.ellipse([cx - 30, cy + 2, cx - 12, cy + 14], fill=(74, 160, 90))
    # thermometer right of globe
    tx = x + 108
    d.rounded_rectangle([tx, y + 12, tx + 14, y + h - 22], radius=7, fill=(250, 246, 236))
    d.rounded_rectangle([tx + 3, y + 18, tx + 11, y + h - 26], radius=5, fill=(240, 120, 60))
    d.ellipse([tx - 6, y + h - 34, tx + 20, y + h - 14], fill=(240, 120, 60))
    # rising bars + heat waves + rising arrow above the tallest bar
    bx = x + 148
    for i, bh in enumerate((16, 26, 38)):
        d.rectangle([bx + i * 26, y + h - 14 - bh, bx + i * 26 + 18, y + h - 14],
                    fill=(250, 210, 90) if i == 2 else (240, 150, 80))
        wx0 = bx + i * 26 + 4
        wy0 = y + h - 20 - bh
        d.line([(wx0, wy0), (wx0 + 4, wy0 - 3), (wx0 + 8, wy0), (wx0 + 12, wy0 - 3)],
               fill=(250, 220, 140), width=1)
    ax, ay = bx + 2 * 26 + 9, y + h - 14 - 38 - 12
    d.line([(ax, ay + 8), (ax, ay)], fill=(250, 240, 180), width=2)
    d.polygon([(ax - 4, ay + 3), (ax + 4, ay + 3), (ax, ay - 3)], fill=(250, 240, 180))
    _numchip(d, x + w - 112, y + 6, bignum, bigcap, (20, 20, 20), text=(255, 255, 255))


def scene_kim(d, x, y, w, h, bignum, bigcap):
    # port sky, cranes, containers, armoured train, flags
    d.rectangle([x, y, x + w, y + h], fill=(186, 214, 228))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(140, 160, 170))
    # distant skyline behind the cranes
    for sx0, sh in [(x + 62, 18), (x + 92, 26), (x + 128, 14), (x + 164, 22)]:
        d.rectangle([sx0, y + h * 0.55 - sh, sx0 + 22, y + h * 0.55],
                    fill=(160, 180, 190))
    # small ship at anchor on the left of the quay
    d.polygon([(x + 8, y + h - 52), (x + 86, y + h - 52), (x + 78, y + h - 42),
               (x + 16, y + h - 42)], fill=(90, 100, 115))
    d.rectangle([x + 40, y + h - 64, x + 44, y + h - 52], fill=(90, 100, 115))
    d.rectangle([x + 30, y + h - 58, x + 58, y + h - 52], fill=(200, 210, 220))
    # gantry cranes
    for cx0 in (x + 18, x + 210):
        d.rectangle([cx0, y + 8, cx0 + 4, y + h * 0.55], fill=(60, 70, 80))
        d.rectangle([cx0 + 34, y + 8, cx0 + 38, y + h * 0.55], fill=(60, 70, 80))
        d.rectangle([cx0 - 8, y + 8, cx0 + 46, y + 14], fill=(60, 70, 80))
        d.line([(cx0 + 19, y + 14), (cx0 + 19, y + 30)], fill=(60, 70, 80), width=2)
        d.rectangle([cx0 + 13, y + 30, cx0 + 25, y + 38], fill=(198, 96, 24))
    # container stacks
    cols = [(220, 60, 40), (30, 110, 140), (198, 96, 24)]
    for i, (r_, g_, b_) in enumerate(cols):
        d.rectangle([x + 120 + i * 34, y + h - 52, x + 120 + i * 34 + 30, y + h - 34],
                    fill=(r_, g_, b_))
    # armoured train
    ty = y + h - 34
    d.rectangle([x + 10, ty, x + w - 10, ty + 22], fill=(34, 90, 52))
    d.rectangle([x + 10, ty + 4, x + w - 10, ty + 8], fill=(198, 154, 44))
    for i in range(7):
        wx0 = x + 22 + i * 40
        d.rectangle([wx0, ty + 10, wx0 + 22, ty + 18], fill=(250, 230, 150))
    for i in range(8):
        cx0 = x + 24 + i * 38
        d.ellipse([cx0, ty + 22, cx0 + 10, ty + 30], fill=(20, 20, 20))
    # flags on the train roof
    d.line([(x + 30, ty - 16), (x + 30, ty)], fill=(20, 20, 20), width=2)
    d.polygon([(x + 30, ty - 16), (x + 48, ty - 12), (x + 30, ty - 8)], fill=(222, 40, 40))
    d.line([(x + w - 34, ty - 16), (x + w - 34, ty)], fill=(20, 20, 20), width=2)
    d.polygon([(x + w - 34, ty - 16), (x + w - 16, ty - 12), (x + w - 34, ty - 8)],
              fill=(20, 60, 160))
    _numchip(d, x + w - 96, y + 6, bignum, bigcap, NAVY_DARK)


def scene_boat(d, x, y, w, h, bignum, bigcap):
    d.rectangle([x, y, x + w, y + h], fill=(70, 130, 180))
    d.rectangle([x, y, x + w, y + 26], fill=(150, 200, 230))
    d.ellipse([x + w - 26, y + 4, x + w - 8, y + 22], fill=(250, 220, 120))
    # gulls in the sky
    for gx, gy in [(x + 18, y + 10), (x + 38, y + 16)]:
        d.line([(gx - 5, gy), (gx, gy - 3), (gx + 5, gy)], fill=(255, 255, 255), width=1)
    # capsized hull
    d.polygon([(x + 14, y + 52), (x + 78, y + 52), (x + 66, y + 66), (x + 26, y + 66)],
              fill=(120, 60, 30))
    d.rectangle([x + 40, y + 44, x + 44, y + 52], fill=(90, 45, 20))
    # broken-off hull fragment drifting right
    d.polygon([(x + 84, y + 62), (x + 94, y + 62), (x + 90, y + 70), (x + 86, y + 70)],
              fill=(100, 50, 25))
    # waves
    for wy in (y + 70, y + 82, y + 94):
        for wx0 in range(x + 4, x + w - 10, 22):
            d.arc([wx0, wy, wx0 + 18, wy + 10], 180, 360, fill=(250, 250, 250), width=2)
    # life ring + figures
    d.ellipse([x + w - 34, y + 58, x + w - 14, y + 78], outline=(240, 90, 30), width=4)
    d.ellipse([x + w - 28, y + 64, x + w - 20, y + 72], fill=(70, 130, 180))
    for fx, fy in [(x + 22, y + 74), (x + 60, y + 86), (x + 84, y + 76), (x + 44, y + 92)]:
        d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=(250, 200, 150))
    _numchip(d, x + 6, y + 6, bignum, bigcap, NAVY_DARK)


def scene_india(d, x, y, w, h, bignum, bigcap):
    d.rectangle([x, y, x + w, y + h], fill=(240, 225, 190))
    # flag bands top
    d.rectangle([x, y, x + w, y + 8], fill=(255, 153, 51))
    d.rectangle([x, y + 8, x + w, y + 14], fill=(250, 250, 250))
    d.rectangle([x, y + 14, x + w, y + 22], fill=(19, 136, 8))
    # parliament: dome + columns + finial flag
    bx, by = x + 6, y + 56
    d.rectangle([bx, by, bx + 60, by + 44], fill=(190, 170, 140))
    d.ellipse([bx + 15, by - 18, bx + 45, by + 6], fill=(150, 120, 80))
    d.rectangle([bx + 27, by - 26, bx + 33, by - 16], fill=(150, 120, 80))
    d.line([(bx + 30, by - 34), (bx + 30, by - 26)], fill=(60, 60, 60), width=1)
    d.polygon([(bx + 30, by - 34), (bx + 40, by - 31), (bx + 30, by - 28)],
              fill=(255, 153, 51))
    for i in range(3):
        cx0 = bx + 7 + i * 18
        d.rectangle([cx0, by + 8, cx0 + 8, by + 40], fill=(250, 246, 236))
    # small tree right of the parliament, below the voting board
    d.rectangle([x + w - 18, y + 62, x + w - 15, y + 76], fill=(120, 80, 40))
    d.ellipse([x + w - 26, y + 50, x + w - 8, y + 66], fill=(41, 148, 90))
    d.ellipse([x + w - 22, y + 56, x + w - 12, y + 64], fill=(60, 170, 110))
    # voting board top right
    vx, vy = x + w - 40, y + 26
    d.rectangle([vx, vy, vx + 34, vy + 26], fill=(26, 26, 26))
    d.text((vx + 2, vy + 3), "177-65", font=font(9, bold=True), fill=(250, 210, 90))
    d.text((vx + 2, vy + 15), "PASSED", font=font(7, bold=True), fill=(250, 250, 250))
    # number chip sits fully inside the scene box (2px inset from the bottom)
    _numchip(d, x + 6, y + h - 32, bignum, bigcap, (19, 136, 8))


def scene_nepal(d, x, y, w, h, bignum, bigcap):
    d.rectangle([x, y, x + w, y + h], fill=(170, 200, 225))
    # mountains
    d.polygon([(x, y + 62), (x + 34, y + 14), (x + 68, y + 62)], fill=(110, 120, 140))
    d.polygon([(x + 22, y + 14), (x + 34, y + 30), (x + 46, y + 14)], fill=(250, 250, 250))
    d.polygon([(x + 40, y + 62), (x + 74, y + 22), (x + w, y + 62)], fill=(90, 100, 120))
    d.polygon([(x + 64, y + 22), (x + 74, y + 36), (x + 84, y + 22)], fill=(250, 250, 250))
    # glacier lake + flood water over houses
    d.ellipse([x + w - 34, y + 52, x + w - 8, y + 66], fill=(60, 130, 190))
    wy = y + h - 26
    d.rectangle([x, y + 62, x + w, y + h], fill=(70, 140, 200))
    # winding river line through the flood water
    rx = x + 4
    d.line([(rx, wy + 8), (rx + 14, wy + 12), (rx + 28, wy + 8), (rx + 42, wy + 12),
            (rx + 56, wy + 8), (rx + 70, wy + 12), (rx + 84, wy + 8)],
           fill=(190, 220, 245), width=1)
    for hx in (x + 10, x + 40, x + 68):
        d.rectangle([hx, wy + 4, hx + 18, wy + 20], fill=(180, 120, 70))
        d.polygon([(hx - 2, wy + 4), (hx + 9, wy - 4), (hx + 20, wy + 4)], fill=(150, 50, 40))
    for wx0 in range(x + 2, x + w - 8, 18):
        d.arc([wx0, wy + 16, wx0 + 14, wy + 24], 180, 360, fill=(250, 250, 250), width=2)
    _numchip(d, x + 6, y + 6, bignum, bigcap, NAVY_DARK)


def _numchip(d, x, y, bignum, bigcap, bg, text=(255, 255, 255)):
    """Dark chip carrying the scene's big number + caption.
    With an empty caption it is a compact single-line chip (smaller type
    so it never crowds a narrow scene)."""
    f1 = font(11, bold=True) if not bigcap else font(13, bold=True)
    f2 = font(8, bold=True)
    w1 = d.textlength(bignum, font=f1)
    if bigcap:
        w = int(max(w1, d.textlength(bigcap, font=f2))) + 14
        d.rounded_rectangle([x, y, x + w, y + 30], radius=3, fill=bg)
        d.text((x + 7, y + 2), bignum, font=f1, fill=text)
        d.text((x + 7, y + 17), bigcap, font=f2, fill=text)
    else:
        w = int(w1) + 12
        d.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=bg)
        d.text((x + 6, y + 2), bignum, font=f1, fill=text)

def scene_nvidia(d, x, y, w, h, bignum, bigcap):
    # hearing room: warm wood panelling, desk, witness in a dark suit
    d.rectangle([x, y, x + w, y + h], fill=(168, 132, 84))
    d.rectangle([x, y, x + w, y + 10], fill=(140, 105, 60))
    d.rectangle([x + w // 2 - 34, y + 12, x + w // 2 + 34, y + h - 30],
                fill=(205, 180, 140))
    # wood panel seam lines
    for sx in (x + w // 2 - 17, x + w // 2 + 17):
        d.line([(sx, y + 14), (sx, y + h - 32)], fill=(185, 160, 120), width=1)
    # hearing desk + wood panel
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(120, 80, 40))
    d.rectangle([x, y + h - 34, x + w, y + h - 30], fill=(90, 60, 30))
    # documents on the desk, right side
    d.rectangle([x + w - 34, y + h - 28, x + w - 12, y + h - 20], fill=(250, 246, 236))
    d.line([(x + w - 31, y + h - 25), (x + w - 15, y + h - 25)], fill=(150, 150, 150), width=1)
    d.line([(x + w - 31, y + h - 22), (x + w - 19, y + h - 22)], fill=(150, 150, 150), width=1)
    # witness silhouette: skin head, dark suit, white shirt
    wx, wy = x + w // 2, y + 30
    d.ellipse([wx - 11, wy, wx + 11, wy + 22], fill=(232, 192, 152))
    d.polygon([(wx - 22, y + h - 34), (wx - 12, wy + 20), (wx + 12, wy + 20),
               (wx + 22, y + h - 34)], fill=(38, 38, 48))
    d.polygon([(wx - 6, wy + 20), (wx, wy + 32), (wx + 6, wy + 20)],
              fill=(250, 250, 250))
    # microphones
    for mx0 in (wx - 26, wx + 20, wx + 34):
        d.line([(mx0, y + h - 34), (mx0 + 4, y + h - 52)], fill=(20, 20, 20), width=2)
        d.ellipse([mx0, y + h - 58, mx0 + 8, y + h - 50], fill=(20, 20, 20))
    # chip on the desk
    cx0, cy0 = x + 8, y + h - 26
    d.rectangle([cx0, cy0, cx0 + 18, cy0 + 18], fill=(30, 140, 60))
    d.rectangle([cx0 + 4, cy0 + 4, cx0 + 14, cy0 + 14], fill=(20, 90, 40))
    for px in (cx0 - 3, cx0 + 18):
        d.line([(px, cy0 + 4), (px, cy0 + 14)], fill=(200, 200, 200), width=2)
    # nameplate
    d.rectangle([wx - 18, y + h - 30, wx + 18, y + h - 18], fill=(250, 246, 236))
    d.text((wx - 14, y + h - 28), "HUANG", font=font(7, bold=True), fill=(26, 26, 26))
    _numchip(d, x + 6, y + 6, bignum, bigcap, (30, 140, 60))


def scene_clipper(d, x, y, w, h, bignum, bigcap):
    # Deep-space scene, everything strictly inside the (x, y, w, h) box:
    # stars, Jupiter top right, spacecraft centre, Earth as a disc in the
    # lower right corner (never an ellipse spilling past the box edge).
    d.rectangle([x, y, x + w, y + h], fill=(8, 10, 26))
    # stars
    for sx, sy, r in [(x + 8, y + 10, 1), (x + 30, y + 26, 1), (x + 88, y + 8, 2),
                      (x + 70, y + 40, 1), (x + 16, y + 48, 1), (x + 92, y + 60, 1),
                      (x + 48, y + 14, 1), (x + 60, y + 58, 1), (x + 12, y + 66, 1)]:
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255))
    # faint orbit arc across the scene (clipped to the box)
    d.arc([x + 4, y + 16, x + w - 4, y + 78], 200, 340, fill=(90, 110, 150), width=1)
    # Jupiter top right
    jx, jy, jr = x + w - 20, y + 18, 14
    d.ellipse([jx - jr, jy - jr, jx + jr, jy + jr], fill=(210, 170, 120))
    d.rectangle([jx - jr, jy - 3, jx + jr, jy + 1], fill=(180, 130, 90))
    d.rectangle([jx - jr, jy + 5, jx + jr, jy + 8], fill=(230, 200, 160))
    # spacecraft: bus + two solar panels + dish antenna
    px, py = x + 34, y + 34
    d.polygon([(px, py - 6), (px + 16, py), (px, py + 6), (px - 16, py)], fill=(180, 190, 200))
    d.rectangle([px - 34, py - 3, px - 16, py + 3], fill=(40, 90, 200))
    d.rectangle([px + 16, py - 3, px + 34, py + 3], fill=(40, 90, 200))
    d.line([(px - 34, py - 3), (px - 34, py + 3)], fill=(120, 170, 255), width=1)
    d.line([(px - 16, py), (px + 16, py)], fill=(120, 170, 255), width=1)
    d.line([(px, py - 6), (px + 6, py - 14)], fill=(200, 210, 220), width=2)
    d.ellipse([px + 2, py - 18, px + 12, py - 10], outline=(200, 210, 220), width=1)
    # Earth disc, lower right, fully inside the box
    ex, ey, er = x + w - 24, y + h - 24, 19
    d.ellipse([ex - er, ey - er, ex + er, ey + er], fill=(46, 110, 190))
    d.ellipse([ex - 12, ey - 14, ex + 2, ey - 2], fill=(74, 160, 90))
    d.ellipse([ex - 2, ey + 2, ex + 14, ey + 14], fill=(74, 160, 90))
    d.ellipse([ex - 16, ey + 4, ex - 6, ey + 12], fill=(74, 160, 90))
    d.arc([ex - er, ey - er, ex + er, ey + er], 200, 320, fill=(180, 210, 240), width=1)
    _numchip(d, x + 6, y + 6, bignum, bigcap, (40, 90, 200))


def scene_gaza(d, x, y, w, h, bignum, bigcap):
    d.rectangle([x, y, x + w, y + h], fill=(120, 128, 140))
    # storm cloud lower right (clear of the number chip at top left)
    d.ellipse([x + w - 32, y + 40, x + w - 4, y + 54], fill=(88, 96, 108))
    d.ellipse([x + w - 42, y + 46, x + w - 20, y + 56], fill=(100, 108, 120))
    # rain streaks
    for rx in range(x + 6, x + w - 4, 12):
        d.line([(rx, y + 8), (rx - 4, y + 26)], fill=(220, 230, 240), width=2)
    # clothesline with two cloths, above the tents
    d.line([(x + 4, y + 38), (x + w - 4, y + 34)], fill=(70, 70, 70), width=1)
    d.rectangle([x + 26, y + 39, x + 36, y + 48], fill=(180, 60, 60))
    d.rectangle([x + 56, y + 37, x + 66, y + 46], fill=(240, 240, 230))
    # tents row
    for i, tx0 in enumerate((x + 6, x + 36, x + 66)):
        ty = y + h - 34
        d.polygon([(tx0, ty), (tx0 + 13, ty - 16), (tx0 + 26, ty)], fill=(230, 220, 200))
        d.polygon([(tx0, ty), (tx0 + 13, ty - 16), (tx0 + 26, ty)],
                  outline=(90, 80, 70), width=1)
        d.line([(tx0 + 13, ty - 16), (tx0 + 13, ty)], fill=(90, 80, 70), width=1)
    # flood water + mud puddles
    wy = y + h - 18
    d.rectangle([x, y + h - 18, x + w, y + h], fill=(70, 120, 170))
    d.ellipse([x + 8, wy + 8, x + 26, wy + 14], fill=(50, 90, 130))
    d.ellipse([x + w - 30, wy + 6, x + w - 12, wy + 12], fill=(50, 90, 130))
    for wx0 in range(x + 2, x + w - 8, 16):
        d.arc([wx0, wy + 4, wx0 + 12, wy + 12], 180, 360, fill=(250, 250, 250), width=2)
    _numchip(d, x + 6, y + 6, bignum, bigcap, NAVY_DARK)


def scene_riyadh(d, x, y, w, h, bignum, bigcap):
    # Day sky, a second tower behind, the struck tower clear of the chip,
    # debris falling, street + car at the bottom. Chip top-left, tower
    # shifted down-right so its top is never hidden behind the chip.
    d.rectangle([x, y, x + w, y + h], fill=(200, 215, 230))
    d.ellipse([x + w - 14, y + 4, x + w - 2, y + 16], fill=(250, 230, 140))
    # rear tower, paler and shorter
    rx0, ry0 = x + 52, y + 30
    d.rectangle([rx0, ry0, rx0 + 16, y + h - 8], fill=(140, 155, 175))
    for r in range(4):
        d.rectangle([rx0 + 3, ry0 + 4 + r * 11, rx0 + 13, ry0 + 10 + r * 11],
                    fill=(205, 222, 240))
    # office tower (the struck one)
    tx0, ty0 = x + 12, y + 22
    d.rectangle([tx0, ty0, tx0 + 30, y + h - 8], fill=(90, 105, 125))
    for r in range(5):
        for c in range(3):
            d.rectangle([tx0 + 3 + c * 10, ty0 + 4 + r * 11,
                         tx0 + 9 + c * 10, ty0 + 11 + r * 11],
                        fill=(200, 220, 240))
    # debris smoke + falling pieces, kept inside the right edge
    d.ellipse([tx0 + 24, ty0 - 2, tx0 + 40, ty0 + 12], fill=(150, 150, 158))
    d.ellipse([tx0 + 32, ty0 + 8, tx0 + 44, ty0 + 18], fill=(170, 170, 178))
    for px, py in [(x + w - 12, y + 34), (x + w - 18, y + 46), (x + w - 8, y + 54)]:
        d.polygon([(px, py), (px + 4, py + 3), (px, py + 6), (px - 4, py + 3)],
                  fill=(120, 120, 128))
    # street + small car at the bottom
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(120, 125, 135))
    d.rectangle([x + 8, y + h - 18, x + 26, y + h - 10], fill=(182, 38, 38))
    d.rectangle([x + 12, y + h - 22, x + 22, y + h - 18], fill=(182, 38, 38))
    d.ellipse([x + 11, y + h - 11, x + 15, y + h - 7], fill=(20, 20, 20))
    d.ellipse([x + 20, y + h - 11, x + 24, y + h - 7], fill=(20, 20, 20))
    _numchip(d, x + 4, y + 4, bignum, "", RED)


def scene_visa(d, x, y, w, h, bignum, bigcap):
    d.rectangle([x, y, x + w, y + h], fill=(30, 60, 140))
    # halo disc behind the circle of stars
    d.ellipse([x + 14, y + 17, x + w - 14, y + 63], fill=(45, 80, 170))
    # circle of stars
    import math
    cx, cy, r = x + w // 2, y + 40, 15
    for i in range(12):
        a = math.pi * 2 * i / 12 - math.pi / 2
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        d.polygon([(sx, sy - 4), (sx + 1.2, sy - 1.2), (sx + 4, sy), (sx + 1.2, sy + 1.2),
                   (sx, sy + 4), (sx - 1.2, sy + 1.2), (sx - 4, sy), (sx - 1.2, sy - 1.2)],
                  fill=(250, 210, 60))
    # second passport peeking out behind the main one
    px0, py0 = x + w // 2 - 16, y + h - 34
    d.rectangle([px0 + 5, py0 - 4, px0 + 37, py0 + 24], fill=(110, 25, 35))
    # passport book
    d.rectangle([px0, py0, px0 + 32, py0 + 28], fill=(140, 30, 40))
    d.rectangle([px0 + 3, py0 + 3, px0 + 29, py0 + 25], outline=(250, 210, 60), width=1)
    d.text((px0 + 5, py0 + 9), "VISA", font=font(9, bold=True), fill=(250, 210, 60))
    d.line([(px0 + 5, py0 + 20), (px0 + 27, py0 + 20)], fill=(250, 210, 60), width=1)
    d.line([(px0 + 5, py0 + 23), (px0 + 22, py0 + 23)], fill=(250, 210, 60), width=1)
    _numchip(d, x + 4, y + 6, bignum, "", NAVY_DARK)


def scene_claims(d, x, y, w, h, bignum, bigcap):
    d.rectangle([x, y, x + w, y + h], fill=(235, 240, 245))
    # chart frame sits BELOW the number chip (chip ends at y+18),
    # so the frame's top edge is never hidden behind it
    gx0, gy0, gx1, gy1 = x + 8, y + 22, x + w - 8, y + h - 26
    pts = [(gx0 + 2, gy0 + 6), (gx0 + 13, gy0 + 10), (gx0 + 24, gy0 + 9),
           (gx0 + 35, gy0 + 18), (gx0 + 46, gy0 + 22), (gx1 - 2, gy1 - 4)]
    # soft green area under the falling line (drawn first, frame stays crisp)
    d.polygon(pts + [(gx1 - 2, gy1), (gx0 + 2, gy1)], fill=(200, 230, 205))
    d.rectangle([gx0, gy0, gx1, gy1], outline=(150, 160, 170), width=1)
    for gy in (gy0 + (gy1 - gy0) // 3, gy0 + 2 * (gy1 - gy0) // 3):
        d.line([(gx0, gy), (gx1, gy)], fill=(210, 218, 226), width=1)
    d.line(pts, fill=(30, 140, 60), width=3)
    d.ellipse([pts[-1][0] - 3, pts[-1][1] - 3, pts[-1][0] + 3, pts[-1][1] + 3],
              fill=(30, 140, 60))
    d.text((gx0 + 2, gy1 + 3), "LOWEST SINCE 1969", font=font(7, bold=True), fill=(30, 140, 60))
    _numchip(d, x + 4, y + 2, bignum, "", (30, 140, 60))


def scene_ethiopia(d, x, y, w, h, bignum, bigcap):
    d.rectangle([x, y, x + w, y + h], fill=(240, 228, 200))
    # flag stripes
    d.rectangle([x, y, x + w, y + 7], fill=(7, 137, 48))
    d.rectangle([x, y + 7, x + w, y + 14], fill=(252, 221, 9))
    d.rectangle([x, y + 14, x + w, y + 21], fill=(218, 18, 27))
    # parliament + ballot box
    bx, by = x + 12, y + 48
    d.rectangle([bx, by, bx + 50, by + 26], fill=(200, 180, 150))
    d.polygon([(bx - 4, by), (bx + 25, by - 12), (bx + 54, by)], fill=(160, 130, 95))
    for i in range(3):
        cx0 = bx + 6 + i * 16
        d.rectangle([cx0, by + 6, cx0 + 8, by + 22], fill=(250, 246, 236))
    # steps under the parliament
    d.line([(bx - 6, by + 26), (bx + 56, by + 26)], fill=(160, 130, 95), width=2)
    d.line([(bx - 8, by + 29), (bx + 58, by + 29)], fill=(160, 130, 95), width=1)
    # flag pole, right of the parliament
    d.line([(x + w - 8, y + 24), (x + w - 8, y + 48)], fill=(60, 60, 60), width=2)
    d.rectangle([x + w - 22, y + 24, x + w - 8, y + 29], fill=(7, 137, 48))
    d.rectangle([x + w - 22, y + 29, x + w - 8, y + 34], fill=(252, 221, 9))
    d.rectangle([x + w - 22, y + 34, x + w - 8, y + 39], fill=(218, 18, 27))
    # crowd heads along the bottom
    for cx0 in (x + 10, x + 22, x + 34):
        d.ellipse([cx0 - 3, y + h - 8, cx0 + 3, y + h - 2], fill=(120, 80, 50))
    # ballot box + slip
    kx0, ky0 = x + w - 26, y + h - 30
    d.rectangle([kx0, ky0, kx0 + 20, ky0 + 22], fill=(24, 58, 112))
    d.rectangle([kx0 + 4, ky0 - 8, kx0 + 16, ky0 + 2], fill=(250, 250, 250))
    d.line([(kx0 + 6, ky0 - 4), (kx0 + 14, ky0 - 4)], fill=(24, 58, 112), width=2)
    _numchip(d, x + 4, y + 24, bignum, "", NAVY_DARK)


SCENES_FN = {
    "kyiv": scene_kyiv, "heat": scene_heat, "kim": scene_kim,
    "boat": scene_boat, "india": scene_india, "nepal": scene_nepal,
    "nvidia": scene_nvidia, "clipper": scene_clipper, "gaza": scene_gaza,
    "riyadh": scene_riyadh, "visa": scene_visa, "claims": scene_claims,
    "ethiopia": scene_ethiopia,
}


# ---------------------------------------------------------------- map
def draw_map(d, x, y, w, h, land_polys):
    """Equirectangular world map, lat -58..84, with 15 numbered dots.
    Dots are repelled apart (min 14px) and labels are shifted vertically
    until clear of each other, so no dot or label ever overlaps another.
    Fully deterministic."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 238))
    lat0, lat1 = 84.0, -58.0

    def proj(lon, lat):
        px = x + (lon + 180.0) / 360.0 * w
        py = y + (lat0 - lat) / (lat0 - lat1) * h
        return px, py

    # graticule every 30 deg
    for lon in range(-150, 181, 30):
        px, _ = proj(lon, 0)
        d.line([(px, y), (px, y + h)], fill=(190, 205, 218), width=1)
    for lat in range(-30, 61, 30):
        _, py = proj(0, lat)
        d.line([(x, py), (x + w, py)], fill=(190, 205, 218), width=1)
    # land
    for poly in land_polys:
        for ring in poly:
            pts = [proj(lon, lat) for lon, lat in ring]
            if len(pts) >= 3:
                d.polygon(pts, fill=(196, 178, 138))
    # dot positions with display offsets, then deterministic repulsion
    dots = []
    for n, lon, lat, label, side, dy, odx, ody in DOTS:
        px, py = proj(lon, lat)
        dots.append([n, px + odx, py + ody, label, side, dy])
    for _ in range(4):
        moved = False
        for i in range(len(dots)):
            for j in range(i + 1, len(dots)):
                dx = dots[j][1] - dots[i][1]
                dy = dots[j][2] - dots[i][2]
                dist2 = dx * dx + dy * dy
                if 0 < dist2 < 14 * 14:
                    dist = dist2 ** 0.5
                    push = (14 - dist) / 2
                    ux, uy = dx / dist, dy / dist
                    dots[i][1] -= ux * push
                    dots[i][2] -= uy * push
                    dots[j][1] += ux * push
                    dots[j][2] += uy * push
                    moved = True
        if not moved:
            break
    # label boxes, shifted vertically until clear of earlier labels
    fnum = font(8, bold=True)
    flab = font(7, bold=True)
    labels = []  # (n, px, py, lx, ly, lw, side)
    placed = []  # (x0, y0, x1, y1)
    for n, px, py, label, side, dy in dots:
        lw = d.textlength(label, font=flab)
        lh = 9
        if side == "r":
            lx, ly = px + 10, py + dy
        else:
            lx, ly = px - 10 - lw, py + dy
        lx = max(x + 1, min(lx, x + w - lw - 1))
        ly = max(y + 1, min(ly, y + h - lh - 1))

        def overlaps(ax0, ay0, ax1, ay1):
            for bx0, by0, bx1, by1 in placed:
                if not (ax1 + 2 < bx0 or ax0 - 2 > bx1 or
                        ay1 + 2 < by0 or ay0 - 2 > by1):
                    return True
            return False

        step = 0
        while overlaps(lx, ly, lx + lw, ly + lh) and step < 8:
            step += 1
            shift = -10 * ((step + 1) // 2) if step % 2 == 1 else 10 * (step // 2)
            ly = max(y + 1, min(py + dy + shift, y + h - lh - 1))
        placed.append((lx, ly, lx + lw, ly + lh))
        labels.append((n, px, py, lx, ly, lw, side, label))
    # leader lines first, then dots + numbers + labels on top
    for n, px, py, lx, ly, lw, side, label in labels:
        if side == "r":
            d.line([(px + 6, py), (lx - 2, ly + 4)], fill=NAVY_DARK, width=1)
        else:
            d.line([(px - 6, py), (lx + lw + 2, ly + 4)], fill=NAVY_DARK, width=1)
    for n, px, py, lx, ly, lw, side, label in labels:
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=NAVY_DARK,
                  outline=(255, 255, 255), width=1)
        t = str(n)
        twd = d.textlength(t, font=fnum)
        d.text((px - twd / 2, py - 6), t, font=fnum, fill=(255, 255, 255))
        d.text((lx, ly), label, font=flab, fill=NAVY_DARK)

# ---------------------------------------------------------------- layout
W, H = 1024, 1024
M = 24
CW = W - 2 * M
X0 = M

sys.path.insert(0, HERE)
from land import LAND_POLYS  # noqa: E402


def fit_lines(draw, text, sizes, width, max_lines):
    """Try (size, bold, serif) in order; first whose wrap fits max_lines."""
    for size, bold, serif in sizes:
        f = font(size, bold=bold, serif=serif)
        lines = wrap(draw, text, f, width)
        if len(lines) <= max_lines:
            return f, lines
    f = font(sizes[-1][0], bold=sizes[-1][1], serif=sizes[-1][2])
    return f, wrap(draw, text, f, width)[:max_lines]


def draw_big_hero(d, x, y, w, h, item):
    SCENES_FN[item["scene"]](d, x, y, w, 76, item["bignum"], item["bigcap"])
    ty = y + 82
    col = REGION_COLORS[item["region"]]
    kicker_chip(d, x, ty, "%02d · %s" % (item["n"], item["region"]), col)
    ty += 14
    tf, tlines = fit_lines(d, item["title"],
                           [(19, True, True), (18, True, True), (17, True, True)],
                           w, 2)
    ty = draw_lines(d, x, ty, tlines, tf, INK, leading=tf.size + 2)
    ty += 2
    df, dlines = fit_lines(d, item["deck"],
                           [(12, False, False), (11, False, False), (10, False, False)],
                           w, 3)
    draw_lines(d, x, ty, dlines, df, INK_SOFT, leading=df.size + 3)
    print("hero %d: title %d lines, deck %d lines" % (item["n"], len(tlines), len(dlines)))


def draw_small_hero(d, x, y, w, h, item):
    iw = 96
    SCENES_FN[item["scene"]](d, x, y, iw, h, item["bignum"], item.get("bigcap", ""))
    tx = x + iw + 8
    tw_ = w - iw - 8
    ty = y + 2
    col = REGION_COLORS[item["region"]]
    kicker_chip(d, tx, ty, "%02d · %s" % (item["n"], item["region"]), col)
    ty += 14
    tf, tlines = fit_lines(d, item["title"],
                           [(15, True, True), (14, True, True), (13, True, True)],
                           tw_, 2)
    ty = draw_lines(d, tx, ty, tlines, tf, INK, leading=tf.size + 2)
    ty += 2
    df, dlines = fit_lines(d, item["deck"],
                           [(11, False, False), (10, False, False), (9, False, False)],
                           tw_, 3)
    draw_lines(d, tx, ty, dlines, df, INK_SOFT, leading=df.size + 3)
    print("small %d: title %d lines, deck %d lines" % (item["n"], len(tlines), len(dlines)))


def draw_scene_item(d, x, y, w, h, item):
    iw = 74
    SCENES_FN[item["scene"]](d, x, y, iw, h, item["bignum"], item.get("bigcap", ""))
    tx = x + iw + 6
    tw_ = w - iw - 6
    ty = y + 1
    col = REGION_COLORS[item["region"]]
    kicker_chip(d, tx, ty, "%02d · %s" % (item["n"], item["region"]), col)
    ty += 13
    tf, tlines = fit_lines(d, item["title"],
                           [(12, True, True), (11, True, True)], tw_, 2)
    ty = draw_lines(d, tx, ty, tlines, tf, INK, leading=tf.size + 2)
    ty += 1
    df, dlines = fit_lines(d, item["deck"],
                           [(10, False, False), (9, False, False)], tw_, 2)
    draw_lines(d, tx, ty, dlines, df, INK_SOFT, leading=df.size + 2)
    print("scene %d: title %d lines, deck %d lines" % (item["n"], len(tlines), len(dlines)))


def draw_also(d, x, y, w, h):
    d.text((x, y), "ALSO ON THURSDAY 3 DECEMBER", font=font(12, bold=True), fill=INK)
    ly = y + 17
    lx = x
    fl = font(9)
    for name in REGIONS:
        d.ellipse([lx, ly + 2, lx + 7, ly + 9], fill=REGION_COLORS[name])
        lx += 10
        d.text((lx, ly), name, font=fl, fill=INK_SOFT)
        lx += d.textlength(name, font=fl) + 8
    iy = ly + 15
    col_w = (w - 12) // 2
    fnum = font(10, bold=True)
    fhead = font(10, bold=True)
    ftag = font(10)
    per = (len(ALSO) + 1) // 2
    for ci in range(2):
        cx = x + ci * (col_w + 12)
        cy = iy
        for n, region, head, tag in ALSO[ci * per:(ci + 1) * per]:
            d.text((cx, cy), "%d." % n, font=fnum, fill=REGION_COLORS[region])
            tx = cx + d.textlength("42. ", font=fnum)
            d.text((tx, cy), head, font=fhead, fill=INK)
            tx2 = tx + d.textlength(head, font=fhead)
            d.text((tx2 + 4, cy), "· " + tag, font=ftag, fill=INK_SOFT)
            cy += 11
    return cy


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # double outer frame: 2px rule + 1px hairline inset
    d.rectangle([X0 - 10, 14, X0 + CW + 10, 1010], outline=RULE, width=2)
    d.rectangle([X0 - 6, 18, X0 + CW + 6, 1006], outline=LIGHT_LINE, width=1)
    y = M
    # masthead with diamond ornaments flanking the kicker
    kicker_w = tracked(d, W // 2, y, "THE WORLD IN ONE DAY", font(15, bold=True), INK, gap=4)
    dx = W // 2 - kicker_w // 2
    for ox in (dx - 16, W // 2 + kicker_w // 2 + 16):
        d.polygon([(ox, y + 3), (ox + 4, y + 7), (ox, y + 11), (ox - 4, y + 7)], fill=INK)
    y += 22
    date_f = font(40, bold=True, serif=True)
    dt = "THURSDAY, 3 DECEMBER 2026"
    dw = d.textlength(dt, font=date_f)
    dx0 = (W - dw) / 2
    d.text((dx0, y), dt, font=date_f, fill=INK)
    # hairlines flanking the date at its mid-height
    hline(d, X0, dx0 - 14, y + 20, 1, LIGHT_LINE)
    hline(d, dx0 + dw + 14, X0 + CW, y + 20, 1, LIGHT_LINE)
    y += 48
    hline(d, X0, X0 + CW, y, 2)
    hline(d, X0, X0 + CW, y + 3, 1)
    y += 10
    # UTC strip
    d.text((X0, y + 15), "THE DAY IN UTC", font=font(10, bold=True), fill=NAVY)
    ax0, ax1 = X0 + 118, X0 + CW
    ay = y + 22
    d.line([(ax0, ay), (ax1, ay)], fill=LIGHT_LINE, width=1)
    slot = (ax1 - ax0) / len(UTC_EVENTS)
    # hairline separators between time slots so captions stay in their lane
    for i in range(1, len(UTC_EVENTS)):
        sx = ax0 + slot * i
        d.line([(sx, ay - 10), (sx, ay + 10)], fill=LIGHT_LINE, width=1)
    for i, (t, label) in enumerate(UTC_EVENTS):
        cx = ax0 + slot * (i + 0.5)
        d.ellipse([cx - 5, ay - 5, cx + 5, ay + 5], fill=NAVY)
        tf = font(10, bold=True)
        d.text((cx - d.textlength(t, font=tf) / 2, y + 4), t, font=tf, fill=INK)
        lf = font(8)
        d.text((cx - d.textlength(label, font=lf) / 2, y + 29), label, font=lf, fill=INK_SOFT)
    y += 44 + 7
    # numbers strip with cell separators and a gold rule underneath
    d.rectangle([X0, y, X0 + CW, y + 50], fill=NAVY)
    cell = CW / len(NUMBERS)
    for i in range(1, len(NUMBERS)):
        sx = X0 + cell * i
        d.line([(sx, y + 8), (sx, y + 42)], fill=(120, 140, 170), width=1)
    d.rectangle([X0, y + 50, X0 + CW, y + 52], fill=GOLD)
    for i, (num, cap) in enumerate(NUMBERS):
        cx = X0 + cell * (i + 0.5)
        nf = font(20, bold=True, serif=True)
        d.text((cx - d.textlength(num, font=nf) / 2, y + 6), num, font=nf, fill=CREAM)
        cf = font(9, bold=True)
        d.text((cx - d.textlength(cap, font=cf) / 2, y + 32), cap, font=cf, fill=(200, 210, 230))
    y += 50 + 7
    # 3 big heroes, with hairlines in the column gaps
    hw = (CW - 14) // 3
    for i, item in enumerate(BIG):
        draw_big_hero(d, X0 + i * (hw + 7), y, hw, 184, item)
    for i in range(1, 3):
        gx = X0 + i * (hw + 7) - 4
        d.line([(gx, y + 4), (gx, y + 180)], fill=LIGHT_LINE, width=1)
    hline(d, X0, X0 + CW, y + 184 + 3, 1, LIGHT_LINE)
    y += 184 + 7
    # 6 small heroes, 2 rows x 3
    sw = (CW - 14) // 3
    for r in range(2):
        for c in range(3):
            item = SMALL[r * 3 + c]
            draw_small_hero(d, X0 + c * (sw + 7), y + r * (108 + 7), sw, 108, item)
    for i in range(1, 3):
        gx = X0 + i * (sw + 7) - 4
        d.line([(gx, y + 4), (gx, y + 2 * 108 + 7 - 4)], fill=LIGHT_LINE, width=1)
    hline(d, X0, X0 + CW, y + 108 + 3, 1, LIGHT_LINE)
    y += 2 * 108 + 7 + 7
    # 4 scenes, with hairlines in the column gaps
    scw = (CW - 21) // 4
    for i, item in enumerate(SCENES):
        draw_scene_item(d, X0 + i * (scw + 7), y, scw, 82, item)
    for i in range(1, 4):
        gx = X0 + i * (scw + 7) - 4
        d.line([(gx, y + 4), (gx, y + 78)], fill=LIGHT_LINE, width=1)
    hline(d, X0, X0 + CW, y + 82 + 3, 1, LIGHT_LINE)
    y += 82 + 7
    # map band: map + ALSO, with a hairline between them
    draw_map(d, X0, y, 300, 200, LAND_POLYS)
    d.line([(X0 + 306, y + 4), (X0 + 306, y + 196)], fill=LIGHT_LINE, width=1)
    draw_also(d, X0 + 312, y, CW - 312, 200)
    y += 200 + 7
    # DATE CHECK bar
    d.rectangle([X0, y, X0 + CW, y + 28], fill=(250, 235, 235))
    d.text((X0 + 8, y + 8), "DATE CHECK", font=font(10, bold=True), fill=RED)
    lx = X0 + 8 + d.textlength("DATE CHECK  ", font=font(10, bold=True))
    d.text((lx, y + 8), DATE_CHECK, font=font(10), fill=INK)
    y += 28 + 7
    # footer
    hline(d, X0, X0 + CW, y, 2)
    hline(d, X0, X0 + CW, y + 3, 1)
    y += 9
    f1 = font(10)
    l1 = ("SOURCES: REUTERS · AP · BBC · COPERNICUS · WMO · NASA · AFP · STRAITS TIMES · "
          "ANADOLU · YONHAP · FIDE · NSA · IOM")
    d.text(((W - d.textlength(l1, font=f1)) / 2, y), l1, font=f1, fill=INK_SOFT)
    y += 15
    f2 = font(11, bold=True)
    l2 = "42 STORIES · 13 SCENES · 10 REGIONS · 15 MAP DOTS · THURSDAY 3 DECEMBER 2026"
    d.text(((W - d.textlength(l2, font=f2)) / 2, y), l2, font=f2, fill=INK)
    y += 13
    print("final y = %d (bottom margin %d)" % (y, H - y))
    assert y <= H - 16, "page overflow: final y %d" % y
    return img


def main():
    img = render()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    size = os.path.getsize(out)
    print("wrote %s (%d bytes, %.1f KiB)" % (out, size, size / 1024))
    assert size <= 1048576, "entry.png over 1 MiB"
    assert img.size == (1024, 1024)


if __name__ == "__main__":
    main()
