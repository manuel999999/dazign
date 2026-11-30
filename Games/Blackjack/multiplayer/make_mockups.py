"""Draws the "Other Players (draft)" mockups of black-jack.fig as SVG, one file per screen.

Usage: python make_mockups.py <out_dir>
(needs the fonttools package; uses the drawing helpers of ../app_icon/make_icons.py)

Each screen is 1080x1920, the game's design size, so every number here is a real layout
number. The screens are imported into OpenPencil with import_svg. Paths only, as in
make_icons.py: no <use>, no <text> (letters are font outlines), no clipPath, no gradient strokes.

Layout A: the other players sit in a row above you, and you play last.
Layout B: you sit in the middle, the others in a column on each side.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "app_icon"))
import make_icons as mi
from make_icons import (mul, move, scale, turn, apply, rrect, circle, polygon, ring_sector, suit,
                        Face, Icon, GOLD, IVORY, NIGHT, RED, INK, FACE, EDGE, SLAB, PLAYFAIR, PLAYFAIR_COURT)
from fontTools.svgLib.path import parse_path

# One decimal is enough at this size, and quadratic curves (what the fonts hold) stay
# quadratic: both keep the files small.
mi.num = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")
mi.Collect._qCurveToOne = lambda self, a, b: self.cmds.append(("Q", [a, b]))

W, H = 1080, 1920
MUTED = "#B9B2A3"
REG = Face("roboto_slab.ttf", 400)
ICONS = "/Users/SpaceSheep/Documents/Godot/blackjack/assets/art/icons/"
FELT = ("#BF4250", "#992E3C", "#5C1721", "#300B11", "#130406")
CHIPS = {10: ("#C62828", "#A81F1F"), 50: ("#1F7A4A", "#17603A"), 100: ("#1B1D22", "#2B2E36"), 500: ("#6B2C91", "#572178")}
HIT, STAND, DOUBLE, SPLIT = "#2B8552", "#666B78", "#C7872E", "#2966AD"


def shade(color, factor):
    """The colour made darker (factor below 1) or mixed towards white (above 1)."""
    rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    if factor <= 1:
        rgb = [v * factor for v in rgb]
    else:
        rgb = [v + (255 - v) * (factor - 1) for v in rgb]
    return "#%02X%02X%02X" % tuple(int(round(v)) for v in rgb)


def outline(face, string, size, tracking=0.0):
    return face.text("".join(ch if ord(ch) in face.cmap else " " for ch in string), size, tracking)


def symbol(name):
    pen = mi.Collect(None)
    for d in re.findall(r'\sd="([^"]+)"', open(ICONS + name + ".svg").read()):
        parse_path(d, pen)
    return pen.cmds

SYMBOLS = {name: symbol(name) for name in ("settings", "hit", "stand", "split")}


class Canvas(Icon):
    def __init__(self, key, w=W, h=H):
        super().__init__(key); self.w, self.h = w, h

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
                '<defs>%s</defs>%s</svg>') % (self.w, self.h, self.w, self.h, "".join(self.defs), "".join(self.body))

    def box(self, x, y, w, h, r, fill, opacity=1.0, stroke=None, width=0, stroke_opacity=1.0):
        r = min(r, w / 2.0, h / 2.0)
        shape = rrect(x, y, w, h, r) if r > 0 else polygon([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])
        if fill != "none":
            self.path(shape, fill, opacity)
        if stroke:
            self.path(shape, "none", stroke_opacity, stroke, width)

    def text(self, string, face, size, x, cy, fill=IVORY, align="c", opacity=1.0, tracking=0.0):
        """One line of text, its capital height centred on cy. Returns its width."""
        cmds, width = outline(face, string, size, tracking)
        left = x - width / 2.0 if align == "c" else (x - width if align == "r" else x)
        self.path(apply(move(left, cy + face.cap * size / 2.0), cmds), fill, opacity)
        return width

    def symbol(self, name, cx, cy, size, fill, opacity=1.0):
        self.path(apply(mul(move(cx - size / 2.0, cy - size / 2.0), scale(size / 24.0)), SYMBOLS[name]), fill, opacity)


def width_of(face, string, size, tracking=0.0):
    return outline(face, string, size, tracking)[1]

# ---------------------------------------------------------------- cards and chips

PIP_COLUMNS = {
    2: [(125, 78), (125, 272)], 3: [(125, 78), (125, 175), (125, 272)],
    4: [(88, 78), (162, 78), (88, 272), (162, 272)],
    5: [(88, 78), (162, 78), (88, 272), (162, 272), (125, 175)],
    6: [(88, 78), (162, 78), (88, 175), (162, 175), (88, 272), (162, 272)],
    7: [(88, 78), (162, 78), (88, 175), (162, 175), (88, 272), (162, 272), (125, 126)],
    8: [(88, 78), (162, 78), (88, 175), (162, 175), (88, 272), (162, 272), (125, 126), (125, 224)],
    9: [(88, 78), (162, 78), (88, 143), (162, 143), (88, 207), (162, 207), (88, 272), (162, 272), (125, 175)],
    10: [(88, 78), (162, 78), (88, 143), (162, 143), (88, 207), (162, 207), (88, 272), (162, 272), (125, 110), (125, 240)],
}


def card(c, x, y, s, rank, suit_name):
    """One card, its top left corner at (x, y), scaled by s from the 250x350 master."""
    m = mul(move(x, y), scale(s))
    body = apply(m, rrect(0, 0, 250, 350, 18))
    c.path(apply(move(0, 6 * s + 1), body), "#000000", 0.22)
    c.path(body, FACE, 1.0, EDGE, max(1, 2 * s))
    if rank == "back":
        c.path(apply(m, rrect(12, 12, 226, 326, 10)), "#8C1D2A")
        c.path(apply(m, rrect(24, 24, 202, 302, 6)), "none", 0.8, GOLD, max(1, 3 * s))
        c.path(apply(m, circle(125, 175, 40)), "none", 0.9, GOLD, max(1, 3 * s))
        c.path(apply(m, suit("club", 125, 175, 40)), GOLD, 0.9)
        return
    color = RED if suit_name in ("heart", "diamond") else INK
    index = (SLAB.in_line(rank, 44, 40, 12, 54, -3) if rank == "10" else SLAB.in_line(rank, 50, 40, 12, 54)) + suit(suit_name, 40, 83, 30)
    c.path(apply(m, index) + apply(mul(m, turn(180, 125, 175)), index), color)
    if rank == "A":
        c.path(apply(m, suit(suit_name, 125, 175, 120)), color)
    elif rank in "JQK":
        c.path(apply(m, rrect(80, 44, 90, 262, 8)), "#F6E1DE" if color == RED else "#E7E8EC", 1.0, color, max(1, 2 * s))
        top = 44 + (131 - (80 + 12 + 30)) / 2.0
        art = PLAYFAIR_COURT.in_line(rank, 76, 125, top, 80) + suit(suit_name, 125, top + 80 + 12 + 15, 30)
        c.path(apply(m, art) + apply(mul(m, turn(180, 125, 175)), art), color)
    else:
        pips = []
        for px, py in PIP_COLUMNS[int(rank)]:
            pips += suit(suit_name, px, py, 42, py > 175)
        c.path(apply(m, pips), color)


def fan(c, cx, top, s, cards, dim=False):
    """A hand: each card 80 master units right of the one before, the whole fan centred on cx."""
    step = 80 * s
    width = 250 * s + (len(cards) - 1) * step
    left = cx - width / 2.0
    for i, (rank, suit_name) in enumerate(cards):
        card(c, left + i * step, top, s, rank, suit_name)
    if dim:
        c.path(rrect(left, top, width, 350 * s, 18 * s), "#2A0A10", 0.55)
    return width


def chip(c, cx, cy, r, value, turned=0):
    base, centre = CHIPS[value]
    c.path(circle(cx, cy + r * 0.1, r * 1.05), "#000000", 0.3)
    c.path(circle(cx, cy, r), base)
    stripes = []
    for i in range(6):
        stripes += ring_sector(cx, cy, r, r * 0.76, -90 + 60 * i + turned, 13)
    c.path(stripes, IVORY)
    c.path(circle(cx, cy, r * 0.64), centre)
    c.path(circle(cx, cy, r * 0.66), "none", 1.0, IVORY, max(1, r * 0.04))
    c.text(str(value), SLAB, r * (0.52 if value < 100 else 0.44), cx, cy, IVORY)


def pile(c, cx, cy, r, values=(10, 10)):
    """A small pile for a bet: chips side by side, overlapping."""
    spread = r * 1.15
    left = cx - spread * (len(values) - 1) / 2.0
    for i, value in enumerate(values):
        chip(c, left + i * spread, cy + (2 if i % 2 == 0 else -2), r, value, 20 * i)


def pill(c, cx, cy, label, h=64, size=30, gold=False, dim=False):
    w = max(h * 1.85, width_of(SLAB, label, size) + h * 0.9)
    a = 0.5 if dim else 1.0
    if gold:
        c.box(cx - w / 2.0, cy - h / 2.0, w, h, h / 2.0, "#3D331C", 0.9, GOLD, 3)
    else:
        c.box(cx - w / 2.0, cy - h / 2.0, w, h, h / 2.0, NIGHT, 0.8 * a, IVORY, 2, 0.22 * a)
    c.text(label, SLAB, size, cx, cy, IVORY, opacity=a)
    return w

# ---------------------------------------------------------------- the table screen's fixed parts

def felt(c):
    stops = [(0, FELT[0], 1), (0.3, FELT[1], 1), (0.6, FELT[2], 1), (0.86, FELT[3], 1), (1, FELT[4], 1)]
    c.path(polygon([(0, 0), (W, 0), (W, H), (0, H)]), c.radial(540, 800, 1300, stops))


def top_bar(c, credits):
    c.path([("M", [(90, 123)]), ("L", [(69, 144)]), ("L", [(90, 165)])], "none", 1.0, IVORY, 8)
    c.text("Tables", SLAB, 30, 124, 144, IVORY, "l")
    text_w = width_of(SLAB, credits, 30)
    pill_w = 26 + 36 + 12 + text_w + 26
    left = 916 - pill_w
    c.box(left, 112, pill_w, 64, 32, NIGHT, 0.8, IVORY, 2, 0.22)
    chip(c, left + 26 + 18, 144, 18, 10)
    c.text(credits, SLAB, 30, left + 26 + 36 + 12, 144, IVORY, "l")
    c.box(936, 96, 96, 96, 22, NIGHT, 0.8, GOLD, 2)
    c.symbol("settings", 984, 144, 52, GOLD)


def base(c, dealer, dealer_label, dealer_scale=0.8, credits="480", rules=True):
    """Felt, top bar, the dealer and the printed oval. Returns the oval's top."""
    felt(c)
    top_bar(c, credits)
    c.text("Vegas Strip", PLAYFAIR, 46, 540, 240, GOLD)
    c.text(dealer_label, SLAB, 28, 540, 303, IVORY, tracking=1)
    if dealer:
        fan(c, 540, 338, dealer_scale, dealer)
    oval_top = 338 + 350 * dealer_scale + 18
    oval = apply((480, 0, 0, (1500 - oval_top) / 2.0, 540, (1500 + oval_top) / 2.0), circle(0, 0, 1))
    c.path(oval, "none", 0.45, GOLD, 2)
    if rules:
        c.text("BLACKJACK PAYS 3 TO 2", SLAB, 38, 540, oval_top + 97, GOLD, tracking=1)
        c.text("Dealer must stand on all 17s     Insurance pays 2 to 1", REG, 28, 540, oval_top + 143, IVORY)
        c.text("6 decks · Double after split", REG, 28, 540, oval_top + 187, IVORY)
    c.box(40, 1770, 1000, 150, 0, NIGHT, 0.28)
    c.text("banner ad", REG, 24, 540, 1845, MUTED, opacity=0.6)
    return oval_top


def action(c, cx, cy, d, color, word, word_size, name=None, symbol_size=0, dim=False):
    a = 0.4 if dim else 1.0
    r = d / 2.0
    c.path(circle(cx, cy + d * 0.07 + 8, r), "#000000", 0.25 * a)
    c.path(circle(cx, cy + d * 0.07, r), shade(color, 0.55), a)
    c.path(circle(cx, cy, r), c.linear(0, cy - r, 0, cy + r, [(0, shade(color, 1.2)), (1, shade(color, 0.88))]), a)
    c.path(circle(cx, cy, r - 2), "none", 0.22 * a, "#FFFFFF", 2)
    if name:
        c.symbol(name, cx, cy - d * 0.09, symbol_size, "#FFFFFF", a)
    else:
        c.text("×2", SLAB, d * 0.3, cx, cy - d * 0.08, "#FFFFFF", opacity=a)
    c.text(word, SLAB, word_size, cx, cy + d * 0.23, "#FFFFFF", opacity=a, tracking=1)


def actions(c, double=True, split=False, all_dim=False):
    action(c, 246, 1600, 140, DOUBLE, "DOUBLE", 19, dim=all_dim or not double)
    action(c, 436, 1596, 176, HIT, "HIT", 26, "hit", 72, all_dim)
    action(c, 644, 1596, 176, STAND, "STAND", 26, "stand", 72, all_dim)
    action(c, 834, 1600, 140, SPLIT, "SPLIT", 19, "split", 52, all_dim or not split)


def bet_controls(c, repeat="20"):
    c.box(40, 1522, 622, 156, 78, NIGHT, 0.8, GOLD, 2, 0.5)
    for i, value in enumerate((10, 50, 100, 500)):
        chip(c, 118 + i * 155, 1600, 68, value)
    c.box(686, 1536, 354, 128, 18, GOLD)
    c.text("Repeat bet", SLAB, 30, 863, 1580, NIGHT)
    c.text(repeat, SLAB, 30, 863, 1624, NIGHT)

# ---------------------------------------------------------------- players

def other(c, cx, top, s, hands, active=False, stack=False):
    """Another player's seat: cards and a small total. hands: [(cards, total, bust)].
    A split shows two fans: side by side (a row has the width), or stacked with the second
    one half a card lower (a column has the height). Returns the seat's bottom."""
    card_h = 350 * s
    pill_h, size = (44, 22) if s < 0.4 else (50, 25)
    if len(hands) == 1:
        cards, total, bust = hands[0]
        fan(c, cx, top, s, cards, bust)
        pill(c, cx, top + card_h + 10 + pill_h / 2.0, total, pill_h, size, active, bust)
        return top + card_h + 10 + pill_h
    if stack:
        drop = card_h * 0.5
        for i, (cards, total, bust) in enumerate(hands):
            fan(c, cx - 14 + 28 * i, top + drop * i, s, cards, bust)
        bottom = top + drop + card_h
        label = "   ".join(total for cards, total, bust in hands)
        pill(c, cx, bottom + 10 + pill_h / 2.0, label, pill_h, size, active)
        return bottom + 10 + pill_h
    widths = [250 * s + (len(cards) - 1) * 80 * s for cards, total, bust in hands]
    left = cx - (sum(widths) + 14 * (len(hands) - 1)) / 2.0
    for (cards, total, bust), width in zip(hands, widths):
        fan(c, left + width / 2.0, top, s, cards, bust)
        pill(c, left + width / 2.0, top + card_h + 10 + pill_h / 2.0, total, pill_h, size, active, bust)
        left += width + 14
    return top + card_h + 10 + pill_h


def seat_width(s, hands):
    """The width a seat takes in a row (a split's fans sit side by side there)."""
    return sum(250 * s + (len(cards) - 1) * 80 * s for cards, total, bust in hands) + 14 * (len(hands) - 1)


def row_of_others(c, top, s, seats, gap=30):
    """Layout A: the others in one row. The first to play is on the right, as at a casino."""
    widths = [max(seat_width(s, hands), 110) for hands in seats]
    right = 540 + (sum(widths) + gap * (len(seats) - 1)) / 2.0
    for hands, width in zip(seats, widths):
        other(c, right - width / 2.0, top, s, hands)
        right -= width + gap


def you(c, cx, top, s, cards, total, gold=False, chips_beside=False, pile_r=32):
    """Your hand: cards, total, and the bet under the total (or beside it). Returns the bottom."""
    fan(c, cx, top, s, cards)
    pill_h = 64 if s >= 0.7 else 56
    cy = top + 350 * s + 14 + pill_h / 2.0
    w = pill(c, cx, cy, total, pill_h, 30 if s >= 0.7 else 27, gold)
    if chips_beside:
        pile(c, cx + w / 2.0 + 24 + pile_r * 1.36, cy, pile_r)
        return cy + pill_h / 2.0
    pile(c, cx, cy + pill_h / 2.0 + 18 + pile_r, pile_r)
    return cy + pill_h / 2.0 + 18 + 2 * pile_r

# ---------------------------------------------------------------- the hands used in the mockups

def h(text):
    """'7h 4s 2d' -> [("7", "heart"), ...]; 'back' is a face-down card."""
    names = {"s": "spade", "h": "heart", "d": "diamond", "c": "club"}
    return [("back", "") if t == "back" else (t[:-1].upper(), names[t[-1]]) for t in text.split()]

DEALER = h("6h back")
EIGHTEEN = [(h("10s 8d"), "18", False)]
TWENTY_ONE = [(h("5c 6s kh"), "21", False)]
TWELVE = [(h("9c 3d"), "12", False)]
SOFT = [(h("as 7c"), "18", False)]
SEVENTEEN = [(h("9c 3d 5h"), "17", False)]
FIVE_CARDS = [(h("2c 3d ah 4s 8h"), "18", False)]
SPLIT_EIGHTS = [(h("8s 6h 10d"), "24", True), (h("8c 3d 10s"), "21", False)]
BUST = [(h("10c 6d 9s"), "25", True)]
KING_SEVEN = [(h("kd 7s"), "17", False)]
THIRTEEN = [(h("9d 4c"), "13", False)]

# ---------------------------------------------------------------- layout A: a row above you

def layout_a(key, seats, mine, s_other=0.35, split=False, can_split=False):
    c = Canvas(key)
    oval_top = base(c, DEALER, "DEALER  6", 0.6)
    row_top = oval_top + 204 + 126 + 10
    row_of_others(c, row_top, s_other, seats)
    top = row_top + 350 * 0.35 + 10 + 44 + 27
    if split:
        you(c, 418, top, 0.6, mine[0][0], mine[0][1], True)
        you(c, 662, top, 0.6, mine[1][0], mine[1][1])
    else:
        you(c, 540, top, 0.7, mine[0][0], mine[0][1], chips_beside=True)
    actions(c, split=can_split)
    return c

# ---------------------------------------------------------------- layout B: you in the middle

RIGHT, LEFT = 884, 196  # the centres of the two side columns
B_OTHERS = 0.4  # the side columns have room for slightly bigger cards than layout A's row


def column(c, cx, top, s, seats):
    for hands in seats:
        top = other(c, cx, top, s, hands, stack=True) + 26


def layout_b(key, right, left, mine, split=False, can_split=False):
    c = Canvas(key)
    oval_top = base(c, DEALER, "DEALER  6")
    band = oval_top + 204 + 16
    column(c, RIGHT, band, B_OTHERS, right)
    column(c, LEFT, band, B_OTHERS, left)
    top = band + 116
    if split:
        you(c, 426, top, 0.6, mine[0][0], mine[0][1], True)
        you(c, 654, top, 0.6, mine[1][0], mine[1][1])
    else:
        you(c, 540, top, 0.8, mine[0][0], mine[0][1])
    actions(c, split=can_split)
    return c


def layout_b_two_over():
    """Two others, the round over: where the result message sits, and a bust."""
    c = Canvas("bo")
    oval_top = base(c, h("6h kc 8s"), "DEALER  24 BUST", credits="520")
    band = oval_top + 204 + 16
    side_top = band + 116 + (280 - 350 * 0.45) / 2.0
    other(c, 890, side_top, 0.45, [(h("10d 7c"), "17", False)], stack=True)
    other(c, 190, side_top, 0.45, [(h("5s 5d 4h 9c"), "23", True)], stack=True)
    c.text("You win 20", PLAYFAIR, 56, 540, band + 36, IVORY)
    c.text("Dealer busts", REG, 26, 540, band + 86, GOLD)
    fan(c, 540, band + 116, 0.8, h("10s 9d"))
    pill(c, 540, band + 116 + 280 + 14 + 32, "19")
    bet_controls(c)
    return c

# ---------------------------------------------------------------- layout B's worst cases

SPLIT_NINES = [(h("9s 10h"), "19", False), (h("9d 2c 8s"), "19", False)]
SPLIT_ACES = [(h("ah 9c"), "20", False), (h("as 4d"), "15", False)]
SPLIT_SIXES = [(h("6c 5d 10s"), "21", False), (h("6s 10d 7h"), "23", True)]
FOUR_HANDS = [(h("8s 3h kd"), "21"), (h("8h 10c"), "18"), (h("8d 4s"), "12"), (h("8c"), "8")]
FOUR_DONE = [(h("8s 3h kd"), "21"), (h("8h 10c"), "18"), (h("8d 2s 7c"), "17"), (h("8c ac"), "19")]


def your_grid(c, top, hands, results=None, active=None):
    """Three or four hands of your own in layout B: two rows of two at 0.45 (bigger than
    today's four in a row, which are 0.35). The bet sits beside each total; when the round
    is over the result takes its place, so a row never grows."""
    s = 0.45
    row_h = 350 * s + 10 + 50 + 20
    for i, (cards, total) in enumerate(hands):
        row, col = divmod(i, 2)
        alone = len(hands) - row * 2 == 1
        cx = 540 if alone else (428 if col == 0 else 652)
        y = top + row * row_h
        fan(c, cx, y, s, cards)
        cy = y + 350 * s + 10 + 25
        w = pill(c, cx - 39, cy, total, 50, 25, i == active)
        if results:
            c.text(results[i], SLAB, 22, cx - 39 + w / 2.0 + 14, cy, GOLD, "l")
        else:
            pile(c, cx + 52, cy, 20)
    return top + 2 * row_h - 20


# The others' cards as rank tiles: number and suit only, no pips. A seat is about half as
# tall as with small cards, and the number is larger (34 against 20 on a 100-wide card).
TILE_W, TILE_H, TILE_STEP = 56, 80, 46


def tile(c, x, y, rank, suit_name):
    c.box(x, y + 3, TILE_W, TILE_H, 9, "#000000", 0.22)
    c.box(x, y, TILE_W, TILE_H, 9, FACE, 1.0, EDGE, 1.5)
    color = RED if suit_name in ("heart", "diamond") else INK
    if rank == "10":
        c.text(rank, SLAB, 30, x + TILE_W / 2.0, y + 26, color, tracking=-2)
    else:
        c.text(rank, SLAB, 34, x + TILE_W / 2.0, y + 26, color)
    c.path(suit(suit_name, x + TILE_W / 2.0, y + 58, 25), color)


def tile_row(c, cx, top, cards, dim=False):
    width = TILE_W + (len(cards) - 1) * TILE_STEP
    left = cx - width / 2.0
    for i, (rank, suit_name) in enumerate(cards):
        tile(c, left + i * TILE_STEP, top, rank, suit_name)
    if dim:
        c.box(left, top, width, TILE_H, 9, "#2A0A10", 0.55)


def other_tiles(c, cx, top, hands, active=False):
    """Another player's seat drawn with tiles; a split is a second row. Returns its bottom."""
    for i, (cards, total, bust) in enumerate(hands):
        tile_row(c, cx, top + i * (TILE_H + 8), cards, bust)
    bottom = top + len(hands) * (TILE_H + 8)
    label = "   ".join(total for cards, total, bust in hands)
    pill(c, cx, bottom + 22, label, 44, 22, active, len(hands) == 1 and hands[0][2])
    return bottom + 44


def column_tiles(c, cx, top, seats, playing=None):
    for i, hands in enumerate(seats):
        top = other_tiles(c, cx, top, hands, i == playing) + 44


def empty_seat(c, cx, top):
    """A seat before the deal: two faint outlines where the first tiles will land."""
    left = cx - (TILE_W + TILE_STEP) / 2.0
    for i in range(2):
        c.box(left + i * TILE_STEP, top, TILE_W, TILE_H, 9, "none", 1.0, IVORY, 2, 0.2)


def another_players_turn():
    """Tiles: the second seat on the right is playing, so its total is gold and your buttons wait."""
    c = Canvas("tc")
    oval_top = base(c, DEALER, "DEALER  6")
    band = oval_top + 204 + 16
    column_tiles(c, RIGHT, band, [EIGHTEEN, [(h("5c 6s"), "11", False)]], playing=1)
    column_tiles(c, LEFT, band, [SOFT, TWELVE])
    you(c, 540, band + 116, 0.8, h("7h 4s"), "11")
    actions(c, all_dim=True)
    return c


def betting_with_seats():
    """Tiles: between rounds. The others' seats are faint outlines; the middle is the bet spot."""
    c = Canvas("td")
    oval_top = base(c, [], "DEALER", credits="500")
    band = oval_top + 204 + 16
    for cx in (RIGHT, LEFT):
        empty_seat(c, cx, band)
        empty_seat(c, cx, band + TILE_H + 8 + 44 + 44)
    c.text("Place your bet", PLAYFAIR, 56, 540, band + 36, IVORY)
    spot = band + 116 + 120
    c.path(circle(540, spot, 110), "#000000", 0.12)
    c.path(circle(540, spot, 110), "none", 0.55, GOLD, 3)
    pile(c, 540, spot, 44)
    c.box(540 - 8 - 170, spot + 134, 170, 64, 32, NIGHT, 0.8, IVORY, 2, 0.22)
    c.text("Bet 20", SLAB, 30, 540 - 8 - 85, spot + 166, IVORY)
    c.box(540 + 8, spot + 134, 150, 64, 32, NIGHT, 0.8, GOLD, 2, 0.6)
    c.text("CLEAR", SLAB, 26, 540 + 8 + 75, spot + 166, IVORY, tracking=1)
    c.box(40, 1522, 622, 156, 78, NIGHT, 0.8, GOLD, 2, 0.5)
    for i, value in enumerate((10, 50, 100, 500)):
        chip(c, 118 + i * 155, 1600, 68, value)
    c.box(686, 1536, 354, 128, 18, GOLD)
    c.text("Deal", SLAB, 40, 863, 1600, NIGHT)
    return c


def layout_b_worst(key, right, left, mine, over=None, results=None, active=None, dealer=None, label="DEALER  6", credits="480", tiles=False):
    c = Canvas(key)
    oval_top = base(c, dealer or DEALER, label, credits=credits)
    band = oval_top + 204 + 16
    if tiles:
        column_tiles(c, RIGHT, band, right)
        column_tiles(c, LEFT, band, left)
    else:
        column(c, RIGHT, band, B_OTHERS, right)
        column(c, LEFT, band, B_OTHERS, left)
    if over:
        c.text(over, PLAYFAIR, 56, 540, band + 36, IVORY)
    top = band + 116
    if len(mine) >= 3:
        your_grid(c, top, mine, results, active)
    elif over:
        fan(c, 540, top, 0.8, mine[0][0])
        pill(c, 540, top + 280 + 14 + 32, mine[0][1])
    else:
        you(c, 540, top, 0.8, mine[0][0], mine[0][1])
    if over:
        bet_controls(c)
    else:
        actions(c)
    return c

# ---------------------------------------------------------------- the "Take your seat" dialog

def switch(c, right, cy, on):
    x = right - 104
    if on:
        c.box(x, cy - 28, 104, 56, 28, GOLD)
        c.path(circle(x + 104 - 28, cy, 21), NIGHT)
    else:
        c.box(x, cy - 28, 104, 56, 28, NIGHT, 0.8, IVORY, 2, 0.35)
        c.path(circle(x + 28, cy, 21), IVORY, 0.55)


def credit_option(c, top, amount, button, primary):
    c.box(128, top, 824, 156, 28, NIGHT, 0.4, GOLD if primary else IVORY, 2, 0.6 if primary else 0.2)
    chip(c, 128 + 28 + 42, top + 78, 42, 500 if primary else 10)
    c.text(amount, SLAB, 76, 268, top + 64, GOLD, "l")
    c.text("credits", REG, 26, 270, top + 124, MUTED, "l")
    if primary:
        c.box(952 - 28 - 250, top + 26, 250, 104, 20, GOLD)
        c.text(button, SLAB, 32, 952 - 28 - 125, top + 78, NIGHT)
    else:
        c.box(952 - 28 - 250, top + 26, 250, 104, 20, NIGHT, 0.8, GOLD, 2)
        c.text(button, SLAB, 34, 952 - 28 - 125, top + 78, IVORY)


def dialog(key, on, picked=2):
    c = Canvas(key)
    base(c, [], "DEALER", credits="0")
    c.text("Place your bet", PLAYFAIR, 56, 540, 892, IVORY)
    c.path(polygon([(0, 0), (W, 0), (W, H), (0, H)]), "#000000", 0.62)
    players_h = 300 if on else 128
    height = 96 + (96 + players_h + 44 + 156 + 156 + 34 + 84 + 6 * 18)
    top = (H - height) / 2.0
    c.box(80, top + 12, 920, height, 40, "#000000", 0.3)
    c.box(80, top, 920, height, 40, "#101216", 0.97, GOLD, 2, 0.5)
    y = top + 48
    c.text("Take your seat", PLAYFAIR, 72, 540, y + 48, IVORY)
    y += 96 + 18
    c.box(128, y, 824, players_h, 28, NIGHT, 0.4, GOLD if on else IVORY, 2, 0.6 if on else 0.2)
    c.text("Other players", SLAB, 34, 156, y + 46, IVORY, "l")
    c.text("Sit at a table with others", REG, 24, 156, y + 90, MUTED, "l")
    switch(c, 924, y + 64, on)
    if on:
        c.path(polygon([(156, y + 127), (924, y + 127), (924, y + 129), (156, y + 129)]), IVORY, 0.12)
        c.text("How many", REG, 30, 156, y + 184, IVORY, "l")
        for i in range(4):
            cx = 924 - 36 - (3 - i) * 92
            if i + 1 == picked:
                c.path(circle(cx, y + 184, 36), GOLD)
                c.text(str(i + 1), SLAB, 32, cx, y + 184, NIGHT)
            else:
                c.path(circle(cx, y + 184, 36), NIGHT, 0.8)
                c.path(circle(cx, y + 184, 36), "none", 0.55, GOLD, 2)
                c.text(str(i + 1), SLAB, 32, cx, y + 184, IVORY)
        c.text("Their cards come from the same shoe as yours.", REG, 24, 156, y + 258, MUTED, "l")
    y += players_h + 18
    c.text("Choose your credits", REG, 30, 540, y + 22, MUTED)
    y += 44 + 18
    credit_option(c, y, "300", "Free", False)
    y += 156 + 18
    credit_option(c, y, "5,000", "Watch ad", True)
    y += 156 + 18
    c.text("Credits are free. No real money.", REG, 24, 540, y + 17, MUTED)
    y += 34 + 18
    c.text("Back to tables", SLAB, 32, 540, y + 42, IVORY)
    return c

# ---------------------------------------------------------------- the screens

MINE = [(h("7h 4s 2d"), "13")]
MY_SPLIT = [(h("7h 4s"), "11"), (h("7d"), "7")]

SCREENS = {
    "1_seat_off": lambda: dialog("da", False),
    "2_seat_on": lambda: dialog("db", True),
    "3_a_four": lambda: layout_a("af", [EIGHTEEN, TWENTY_ONE, SEVENTEEN, SOFT], MINE),
    "4_a_hard": lambda: layout_a("ah", [FIVE_CARDS, SPLIT_EIGHTS, BUST, KING_SEVEN], MY_SPLIT, split=True),
    "5_b_two_over": layout_b_two_over,
    "6_b_four": lambda: layout_b("bf", [EIGHTEEN, TWENTY_ONE], [SOFT, TWELVE], MINE),
    "7_b_hard": lambda: layout_b("bh", [FIVE_CARDS, SPLIT_EIGHTS], [KING_SEVEN, THIRTEEN], MY_SPLIT, split=True),
    "8_b_your_four": lambda: layout_b_worst("bw", [EIGHTEEN, TWENTY_ONE], [KING_SEVEN, THIRTEEN], FOUR_HANDS, active=2),
    "9_b_all_split": lambda: layout_b_worst("bx", [SPLIT_EIGHTS, SPLIT_NINES], [SPLIT_SIXES, SPLIT_ACES], [(h("2h 3s ac 4d 5c"), "15")],
                                            over="You lose 20", dealer=h("6h 5c 9s"), label="DEALER  20", credits="460"),
    "10_b_everything": lambda: layout_b_worst("by", [SPLIT_EIGHTS, SPLIT_NINES], [SPLIT_SIXES, SPLIT_ACES], FOUR_DONE,
                                              over="You win 20", results=["Win 20", "Push", "Lose 20", "Win 20"],
                                              dealer=h("6h kc 2d"), label="DEALER  18", credits="500"),
    "11_b_tiles_four": lambda: layout_b_worst("ta", [EIGHTEEN, TWENTY_ONE], [SOFT, TWELVE], MINE, tiles=True),
    "12_b_tiles_everything": lambda: layout_b_worst("tb", [SPLIT_EIGHTS, SPLIT_NINES], [SPLIT_SIXES, SPLIT_ACES], FOUR_DONE,
                                                    over="You win 20", results=["Win 20", "Push", "Lose 20", "Win 20"],
                                                    dealer=h("6h kc 2d"), label="DEALER  18", credits="500", tiles=True),
    "13_b_tiles_their_turn": another_players_turn,
    "14_b_tiles_betting": betting_with_seats,
}

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, make in SCREENS.items():
        if len(sys.argv) > 2 and sys.argv[2] not in name:
            continue
        text = make().svg()
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(text)
        print(name + ".svg", "%d KB" % (len(text) / 1024))
