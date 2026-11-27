#!/usr/bin/env python3
"""Render entry.png: a one-image newspaper front page for Thursday 26 Nov 2026.

Draws a dense broadsheet front page with PIL: masthead, lead story, a large
equirectangular world map (Natural Earth 110m land outlines, public domain,
via the world-atlas dataset) with numbered pins, one headline card per
verified story, and a ticker strip. Every story is listed in
../fact-sheet.md with its dated 26 Nov 2026 source.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (250, 247, 240)
INK = (17, 19, 24)
MUTED = (92, 94, 98)
OCEAN = (198, 216, 226)
LAND = (240, 231, 205)
LAND_EDGE = (122, 112, 86)
GRID = (172, 192, 202)
RED = (176, 28, 36)
NAVY = (24, 42, 74)
CARD_BG = (255, 254, 249)
CARD_EDGE = (172, 162, 138)
PIN_BG = (176, 28, 36)

NOTO = "/usr/share/fonts/truetype/noto"
DEJAVU = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    """First existing font from the preferred list, else Pillow's default."""
    for path in (
        os.path.join(NOTO, name),
        os.path.join(DEJAVU, name),
        os.path.join(NOTO, "NotoSans-Regular.ttf"),
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


SERIF_B = lambda s: font("NotoSerif-Bold.ttf", s)  # noqa: E731
SERIF = lambda s: font("NotoSerif-Regular.ttf", s)  # noqa: E731
SANS_B = lambda s: font("NotoSans-Bold.ttf", s)  # noqa: E731
SANS = lambda s: font("NotoSans-Regular.ttf", s)  # noqa: E731


def wrap(draw, text, fnt, width):
    """Greedy word wrap returning a list of lines fitting `width` pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, width, fill, spacing=3, max_lines=None):
    """Draw wrapped text; return the y just below the last line."""
    lines = wrap(draw, text, fnt, width)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


# ---- world map: decode the TopoJSON land outlines into lon/lat polygons ----
def load_land():
    """Return a list of polygons; each is a list of (lon, lat) rings."""
    with open(os.path.join(HERE, "assets", "world-110m.json")) as fh:
        topo = json.load(fh)
    scale = topo["transform"]["scale"]
    translate = topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        pts, x, y = [], 0, 0
        for dx, dy in arc:  # arcs are delta-encoded, quantized
            x += dx
            y += dy
            pts.append((x * scale[0] + translate[0],
                        y * scale[1] + translate[1]))
        arcs.append(pts)
    polys = []
    for geom in topo["objects"]["land"]["geometries"]:
        for poly in geom["arcs"]:
            rings = []
            for ring in poly:
                pts = []
                for idx in ring:
                    seg = arcs[idx] if idx >= 0 else list(reversed(arcs[~idx]))
                    pts.extend(seg)
                rings.append(pts)
            polys.append(rings)
    return polys


LAND_POLYS = load_land()

# Map frame: full width, equirectangular, cropped to lat 83..-58.
MAP_X0, MAP_X1 = 24, 1000
MAP_Y0, MAP_Y1 = 182, 494
LAT_TOP, LAT_BOT = 83.0, -58.0


def project(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * (MAP_Y1 - MAP_Y0)
    return x, y


def draw_map(draw):
    draw.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=OCEAN,
                   outline=INK, width=2)
    # faint graticule every 30 degrees
    for lon in range(-150, 181, 30):
        x, _ = project(lon, 0)
        draw.line([(x, MAP_Y0), (x, MAP_Y1)], fill=GRID, width=1)
    for lat in range(-60, 91, 30):
        _, y = project(0, lat)
        draw.line([(MAP_X0, y), (MAP_X1, y)], fill=GRID, width=1)
    for rings in LAND_POLYS:
        for ring in rings:
            pts = [project(lon, lat) for lon, lat in ring]
            if len(pts) > 2:
                draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # equator label, small
    _, eq_y = project(0, 0)
    draw.text((MAP_X0 + 6, eq_y + 3), "EQUATOR", font=SANS(9), fill=MUTED)


# ---- the day's verified stories (see ../fact-sheet.md for sources) ----
# (number, kicker, headline, deck, lat, lon)
STORIES = [
    (1, "KUWAIT", "Iranian drones kill two Italians in Kuwait",
     "Rheinmetall technicians hit at an air-defence station; a Kuwaiti "
     "captain and a Pakistani worker were also hurt.", 29.37, 47.98),
    (2, "KYIV", "Russian missiles hit Kyiv; seven wounded",
     "Ballistic strikes hit a shopping centre and two buildings; 113 drones "
     "flew overnight. A couple died in Kharkiv.", 50.45, 30.52),
    (3, "GAZA", "Israel kills Hamas deputy minister",
     "Nine Palestinians killed overnight, including Khaled Abu Nada and "
     "his wife — a third straight night of strikes.", 31.42, 34.35),
    (4, "JAZAN", "Houthi-blamed strike hits Saudi refinery",
     "A projectile killed a Nepali worker and halted some operations. The "
     "coalition blames the Houthis.", 16.89, 42.55),
    (5, "BRUSSELS", "EU budget summit ends with no deal",
     "Leaders broke off the 2028–2034 budget talks late Thursday; the "
     "€1.78tn compromise pleased nobody.", 50.85, 4.35),
    (6, "BUNIA", "Congo Ebola cases pass 12,000",
     "12,021 confirmed, nearly half dead — the fastest-growing Ebola "
     "outbreak ever. Fighting disrupts the response.", 1.57, 30.25),
    (7, "BANGKOK", "Blast and fire at Bangkok refinery",
     "Seven hurt, four seriously, at Bangchak's Phra Khanong plant. Fire "
     "out in 30 minutes; all units shut.", 13.76, 100.50),
    (8, "CAIRO", "Tanker explosion in Cairo kills 31",
     "A car hit a tanker on the ring road; it overturned and caught fire. "
     "Lawmakers demand accountability.", 30.04, 31.24),
    (9, "NEW YORK", "Thanksgiving storm cuts power to 900,000",
     "A nor'easter lashed the East Coast with 70 mph gusts. The 100th "
     "Macy's parade moves to Saturday.", 40.71, -74.01),
    (10, "BISSAU", "Guinea-Bissau delays elections two years",
     "Military leaders push the vote to November 2028, breaking the "
     "one-year transition promised after the coup.", 11.86, -15.58),
    (11, "MOMBASA", "Kenya convicts cult leader of terror charges",
     "Paul Mackenzie, jailed 200 years for murdering nearly 200 children, "
     "is convicted over the cult killings.", -4.05, 39.67),
    (12, "BELGRADE", "Serbia sets presidential election",
     "The vote is called for 27 December, after the student movement won "
     "October's parliamentary polls.", 44.82, 20.46),
    (13, "BUCHAREST", "Romania charges far-right leader Simion",
     "Prosecutors charge George Simion with inciting violence against "
     "election officials.", 44.43, 26.10),
    (14, "BAGHDAD", "Iraq closes two Kurdistan border crossings",
     "Baghdad shuts the al-Waleed and Bashta crossings with Syria and "
     "Iran, asserting control over Kurdistan.", 33.31, 44.36),
    (15, "DHAKA", "Garment workers clash with police in Gazipur",
     "Protests over the 36% wage rise rolled on; workers say $139 a month "
     "is too little. Brands shift orders to India.", 23.81, 90.41),
    (16, "CARACAS", "Venezuela seeks US–Qatar loans to clear arrears",
     "Bridge loans would clear $1.42bn owed to CAF and unlock fresh "
     "multilateral financing.", 10.48, -66.90),
]

TICKERS = [
    "WASHINGTON — US approves $621.9m F-16 package for Ukraine",
    "Trump demands probe into GDP data",
    "NEW YORK — Court upholds Mamdani rent freeze",
]


def draw_pins(draw):
    # Several pins sit almost on top of each other at this scale (the
    # Belgrade/Bucharest/Kyiv triangle; Cairo/Gaza; Baghdad/Kuwait), so
    # nudge those markers apart with a short leader line from the true
    # location to the offset marker.
    offsets = {1: (17, -4), 2: (16, -20), 3: (-24, -18), 4: (12, 14),
               6: (-10, -10), 8: (-17, 14), 11: (13, 11), 12: (-15, 11),
               13: (22, -2), 14: (2, -18)}
    for num, _kick, _head, _deck, lat, lon in STORIES:
        x, y = project(lon, lat)
        dx, dy = offsets.get(num, (0, 0))
        px, py = x + dx, y + dy
        if (dx, dy) != (0, 0):
            draw.line([(x, y), (px, py)], fill=INK, width=1)
            draw.ellipse([x - 2, y - 2, x + 2, y + 2], fill=INK)
        r = 10
        draw.ellipse([px - r, py - r, px + r, py + r], fill=PIN_BG,
                     outline=(255, 255, 255), width=2)
        label = str(num)
        tw = draw.textlength(label, font=SANS_B(11))
        draw.text((px - tw / 2, py - 7), label, font=SANS_B(11),
                  fill=(255, 255, 255))


# ---- page composition ----
def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Masthead: black band, wire-service style, date big on the right
    draw.rectangle([0, 0, W, 84], fill=INK)
    draw.text((24, 14), "THE WORLD WIRE", font=SERIF_B(54),
              fill=(250, 247, 240))
    draw.text((1000, 10), "THURSDAY", font=SANS_B(16),
              fill=(240, 200, 90), anchor="ra")
    draw.text((1000, 30), "26 NOVEMBER 2026", font=SANS_B(30),
              fill=(250, 247, 240), anchor="ra")
    draw.text((1000, 64), "ONE DAY • ONE PAGE • SIXTEEN STORIES",
              font=SANS(11), fill=(200, 200, 205), anchor="ra")

    # Red date strip: the day, named big, a second time
    draw.rectangle([0, 84, W, 118], fill=RED)
    draw.text((24, 92), "THURSDAY 26 NOVEMBER 2026", font=SANS_B(22),
              fill=(255, 255, 255))
    draw.text((1000, 96), "THE DAY'S WORLD NEWS", font=SANS_B(15),
              fill=(255, 255, 255), anchor="ra")

    # Lead story strip
    lead = STORIES[0]
    draw.rectangle([24, 126, 1000, 174], fill=CARD_BG, outline=CARD_EDGE,
                   width=1)
    draw.rectangle([24, 126, 32, 174], fill=RED)
    draw.text((44, 132), "LEAD  •  1 — KUWAIT", font=SANS_B(13), fill=RED)
    draw.text((44, 148), lead[2], font=SERIF_B(22), fill=INK)
    draw_wrapped(draw, 660, 132, lead[3], SANS(12), 328, MUTED,
                 spacing=2, max_lines=3)

    # Map + pins
    draw_map(draw)
    draw_pins(draw)
    draw.text((24, 500), "EVERY PIN IS A STORY BELOW  •  MAP: NATURAL EARTH 110M",
              font=SANS(10), fill=MUTED)

    # Headline cards: all 16 stories in a 4x4 grid
    cols, card_w, card_h, gap = 4, 238, 111, 6
    x0, y0 = 24, 518
    for i, (num, kicker, head, deck, _lat, _lon) in enumerate(STORIES):
        col, row = i % cols, i // cols
        cx = x0 + col * (card_w + gap)
        cy = y0 + row * (card_h + gap)
        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=CARD_BG,
                       outline=CARD_EDGE, width=1)
        draw.rectangle([cx, cy, cx + card_w, cy + 3],
                       fill=RED if num == 1 else NAVY)
        # number chip + kicker on one line
        draw.rectangle([cx + 7, cy + 9, cx + 29, cy + 31], fill=PIN_BG)
        tw = draw.textlength(str(num), font=SANS_B(13))
        draw.text((cx + 18 - tw / 2, cy + 12), str(num), font=SANS_B(13),
                  fill=(255, 255, 255))
        draw.text((cx + 36, cy + 12), kicker, font=SANS_B(12), fill=RED)
        draw_wrapped(draw, cx + 8, cy + 36, head, SANS_B(13), card_w - 16,
                     INK, spacing=1, max_lines=2)
        draw_wrapped(draw, cx + 8, cy + 68, deck, SANS(11), card_w - 16,
                     MUTED, spacing=1, max_lines=3)

    # Ticker strip
    ty = 984
    draw.rectangle([0, ty, W, H], fill=INK)
    draw.text((24, ty + 5), "ALSO", font=SANS_B(12), fill=(240, 200, 90))
    ticker = "   •   ".join(TICKERS)
    draw.text((80, ty + 6), ticker, font=SANS_B(10),
              fill=(250, 247, 240))
    draw.text((W // 2, ty + 24), "THE WORLD WIRE — THURSDAY 26 NOVEMBER 2026",
              font=SANS(10), fill=(170, 170, 178), anchor="ma")

    img.save(os.path.join(HERE, "entry.png"), optimize=True)
    print(f"wrote entry.png {os.path.getsize(os.path.join(HERE, 'entry.png'))} bytes")


if __name__ == "__main__":
    main()
