"""Draws the "Deal Speed (draft)" mockups of black-jack.fig: the settings sheet with a new
"Dealing speed" row under the felt picker, in two styles. One SVG per screen, 1080x1920.

Usage: python make_settings_mockup.py <out_dir>
(needs fonttools; uses the helpers of ../multiplayer/make_mockups.py and ../app_icon/make_icons.py)
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "multiplayer"))
import make_mockups as mm
from make_mockups import Canvas, base, bet_controls, chip, circle, polygon, H, W, GOLD, IVORY, NIGHT, MUTED, REG, SLAB, PLAYFAIR, width_of

FELTS = [  # name, inner, mid (as FeltSwatch draws them)
    ("Classic Green", "#23784F", "#12482F"),
    ("Emerald Teal", "#1F7C76", "#114B49"),
    ("Royal Blue", "#2A5E9E", "#163863"),
    ("Casino Red", "#992E3C", "#5C1721"),
    ("Royal Purple", "#683F97", "#3C225C"),
    ("Midnight Charcoal", "#4A5057", "#2A2E33"),
]
SPEEDS = ["Normal", "Fast", "Fastest"]
SECONDS = ["0.4 s a card", "0.25 s", "0.15 s"]


def table_behind(c):
    base(c, [], "DEALER", credits="500")
    c.text("Place your bet", PLAYFAIR, 56, 540, 892, IVORY)
    c.path(circle(540, 1060, 110), "none", 0.55, GOLD, 3)
    bet_controls(c)
    c.path(polygon([(0, 0), (W, 0), (W, H), (0, H)]), "#000000", 0.62)


def swatches(c, top):
    for i, (name, inner, mid) in enumerate(FELTS):
        row, col = divmod(i, 3)
        cx = 128 + 48 + 108 + col * (216 + 37) + 32
        cx = [252, 540, 828][col]
        cy = top + 84 + row * 244
        picked = name == "Casino Red"
        if picked:
            c.path(circle(cx, cy, 81), "none", 1.0, GOLD, 6)
        else:
            c.path(circle(cx, cy, 83), "none", 0.2, IVORY, 2)
        c.path(circle(cx, cy, 70), mid)
        c.path(circle(cx, cy, 58), inner)
        c.text(name, REG, 24, cx, cy + 84 + 30, GOLD if picked else IVORY)
    return top + 2 * 244 - 20


def segmented(c, top, picked):
    """A: one joined pill with three parts; the picked part is solid gold."""
    left, width, height = 128, 824, 104
    c.box(left, top, width, height, 52, NIGHT, 0.8, GOLD, 2, 0.5)
    part = width / 3.0
    for i, word in enumerate(SPEEDS):
        x = left + i * part
        if i == picked:
            c.box(x + 6, top + 6, part - 12, height - 12, 46, GOLD)
        elif i > 0 and i - 1 != picked:
            c.path(polygon([(x - 1, top + 26), (x + 1, top + 26), (x + 1, top + height - 26), (x - 1, top + height - 26)]), IVORY, 0.18)
        c.text(word, SLAB, 34, x + part / 2.0, top + height / 2.0, NIGHT if i == picked else IVORY)
    return top + height


def cards_icon(c, cx, cy, count, color, opacity):
    """Small fanned cards: one for Normal, two for Fast, three for Fastest."""
    w, h, step = 34, 48, 18
    left = cx - (w + (count - 1) * step) / 2.0
    for i in range(count):
        c.box(left + i * step, cy - h / 2.0, w, h, 4, color, opacity, NIGHT if color == GOLD else None, 2, 0.9)


def three_buttons(c, top, picked):
    """B: three separate option panels, each with a little stack of cards and the speed's name."""
    left, gap, height = 128, 20, 156
    width = (824 - 2 * gap) / 3.0
    for i, word in enumerate(SPEEDS):
        x = left + i * (width + gap)
        if i == picked:
            c.box(x, top, width, height, 28, "#3D331C", 0.95, GOLD, 3)
        else:
            c.box(x, top, width, height, 28, NIGHT, 0.4, IVORY, 2, 0.2)
        cards_icon(c, x + width / 2.0, top + 56, i + 1, GOLD if i == picked else IVORY, 1.0 if i == picked else 0.75)
        c.text(word, SLAB, 32, x + width / 2.0, top + 120, GOLD if i == picked else IVORY)
    return top + height


def star(cx, cy, r):
    import math
    points = []
    for i in range(10):
        radius = r if i % 2 == 0 else r * 0.45
        angle = math.radians(-90 + 36 * i)
        points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    return polygon(points)


def shield(cx, cy, r):
    return [("M", [(cx, cy - r)]), ("L", [(cx + r * 0.85, cy - r * 0.62)]), ("L", [(cx + r * 0.85, cy + r * 0.05)]),
            ("C", [(cx + r * 0.85, cy + r * 0.55), (cx + r * 0.4, cy + r * 0.85), (cx, cy + r)]),
            ("C", [(cx - r * 0.4, cy + r * 0.85), (cx - r * 0.85, cy + r * 0.55), (cx - r * 0.85, cy + r * 0.05)]),
            ("L", [(cx - r * 0.85, cy - r * 0.62)]), ("Z", [])]


def link_button(c, x, y, w, h, word, icon):
    c.box(x, y, w, h, 20, NIGHT, 0.8, GOLD, 2)
    text_w = width_of(SLAB, word, 32)
    left = x + (w - (36 + 14 + text_w)) / 2.0
    if icon == "star":
        c.path(star(left + 18, y + h / 2.0, 19), GOLD)
    else:
        c.path(shield(left + 18, y + h / 2.0, 18), "none", 1.0, GOLD, 4)
    c.text(word, SLAB, 32, left + 36 + 14, y + h / 2.0, IVORY, "l")


def sheet(key, style, picked=1, links=False):
    c = Canvas(key)
    table_behind(c)
    body = 96 + 20 + 44 + 20 + 30 + 20 + 468 + 20 + 26 + 20 + 44 + 20 + 30 + 20 + (104 if style == "a" else 156) + 20 + 128
    if links:
        body += 26 + 20 + 104 + 20 + 40 + 20 + 30 + 20
    height = 48 + body + 48
    top = (H - height) / 2.0
    c.box(80, top + 12, 920, height, 40, "#000000", 0.3)
    c.box(80, top, 920, height, 40, "#101216", 0.96, GOLD, 2, 0.5)
    y = top + 48
    c.text("Settings", PLAYFAIR, 72, 540, y + 48, IVORY)
    y += 96 + 20
    c.text("Table felt", SLAB, 34, 128, y + 22, GOLD, "l")
    y += 44 + 20
    c.text("The table changes as soon as you tap a color", REG, 24, 128, y + 15, MUTED, "l")
    y += 30 + 20
    swatches(c, y)
    y += 468 + 20
    c.path(polygon([(128, y + 12), (952, y + 12), (952, y + 14), (128, y + 14)]), IVORY, 0.12)
    y += 26 + 20
    c.text("Dealing speed", SLAB, 34, 128, y + 22, GOLD, "l")
    y += 44 + 20
    c.text("How fast cards are dealt, at every table", REG, 24, 128, y + 15, MUTED, "l")
    y += 30 + 20
    y = (segmented if style == "a" else three_buttons)(c, y, picked) + 20
    if links:
        c.path(polygon([(128, y + 12), (952, y + 12), (952, y + 14), (128, y + 14)]), IVORY, 0.12)
        y += 26 + 20
        link_button(c, 128, y, 402, 104, "Rate us", "star")
        link_button(c, 550, y, 402, 104, "Privacy policy", "shield")
        y += 104 + 20
        c.text("Privacy choices", SLAB, 30, 540, y + 20, IVORY)
        c.path(polygon([(540 - 106, y + 40), (540 + 106, y + 40), (540 + 106, y + 42), (540 - 106, y + 42)]), IVORY, 0.5)
        y += 40 + 20
        c.text("Blackjack Tables Offline  ·  v0.1", REG, 24, 540, y + 15, MUTED)
        y += 30 + 20
    c.box(128, y, 824, 128, 20, GOLD)
    c.text("Done", SLAB, 42, 540, y + 64, NIGHT)
    return c


SCREENS = {
    "1_a_segmented": lambda: sheet("sa", "a"),
    "2_b_three_buttons": lambda: sheet("sb", "b"),
    "3_a_with_links": lambda: sheet("sc", "a", links=True),
}

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, make in SCREENS.items():
        text = make().svg()
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(text)
        print(name + ".svg", "%d KB" % (len(text) / 1024))
