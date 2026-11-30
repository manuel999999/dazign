"""Draws the app icon samples (page "App Icon (draft)" of black-jack.fig) as SVG.

Usage: python make_icons.py <out_dir>            the six samples
       python make_icons.py <out_dir> --final    the chosen icon (C, the chip), full quality
(needs the fonttools package: pip install fonttools)

The samples are <letter>_512.svg and a shadow-free <letter>_80.svg each; they were imported
into OpenPencil with import_svg. Everything is drawn in a 1024 box, with whole-number
coordinates to keep the samples small.

--final writes icon_1024.svg (square corners: the stores round them), and Android's two
adaptive layers, adaptive_background.svg and adaptive_foreground.svg (the chip alone, inside
the middle of the canvas that every launcher shows), and splash_chip.svg (the chip as large
as the box allows, for the splash screen). Run it as `make_icons.py final --final` (the first
argument is the output folder). tools/make_app_icon.gd in the Godot project turns them into
the PNGs the game uses.

Paths only, on purpose: no <use> (it corrupted the design file once), no <text> (letters are
font outlines, so OpenPencil's font loading can't scramble them), no clipPath (OpenPencil
imports it as a mask it cannot save) and no gradient strokes (they draw black).
"""
import math, os, re, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.basePen import BasePen

FONTS = "/Users/SpaceSheep/Documents/Godot/blackjack/assets/fonts/"
GOLD, IVORY, NIGHT = "#E2B65B", "#F3EBD8", "#0D0F12"
RED, INK, FACE, EDGE = "#C62828", "#1A1A1A", "#FBF8F2", "#D9D2C3"
K = 0.5522847498
CORNER = 230  # the preview's rounded corners, about what iOS cuts

# ---------------------------------------------------------------- geometry

def mul(m, n):
    """Affine m after n: (a, b, c, d, e, f) maps x' = a x + c y + e, y' = b x + d y + f."""
    a, b, c, d, e, f = m; A, B, C, D, E, F = n
    return (a*A + c*B, b*A + d*B, a*C + c*D, b*C + d*D, a*E + c*F + e, b*E + d*F + f)

IDENT = (1, 0, 0, 1, 0, 0)
def move(x, y): return (1, 0, 0, 1, x, y)
def scale(s): return (s, 0, 0, s, 0, 0)
def turn(deg, cx=0, cy=0):
    r = math.radians(deg); co, si = math.cos(r), math.sin(r)
    return mul(move(cx, cy), mul((co, si, -si, co, 0, 0), move(-cx, -cy)))

def apply(m, cmds):
    a, b, c, d, e, f = m
    return [(op, [(a*x + c*y + e, b*x + d*y + f) for x, y in pts]) for op, pts in cmds]

PRECISE = False  # the final icon keeps two decimals and finer arcs

def num(v):
    if PRECISE:
        return ("%.2f" % v).rstrip("0").rstrip(".")
    return "%d" % round(v)

def to_d(cmds):
    out = []
    for op, pts in cmds:
        out.append(op + " ".join("%s %s" % (num(x), num(y)) for x, y in pts))
    return "".join(out)

def rrect(x, y, w, h, r):
    k = r * (1 - K)
    return [("M", [(x + r, y)]), ("L", [(x + w - r, y)]),
            ("C", [(x + w - k, y), (x + w, y + k), (x + w, y + r)]), ("L", [(x + w, y + h - r)]),
            ("C", [(x + w, y + h - k), (x + w - k, y + h), (x + w - r, y + h)]), ("L", [(x + r, y + h)]),
            ("C", [(x + k, y + h), (x, y + h - k), (x, y + h - r)]), ("L", [(x, y + r)]),
            ("C", [(x, y + k), (x + k, y), (x + r, y)]), ("Z", [])]

def circle(cx, cy, r):
    k = r * K
    return [("M", [(cx + r, cy)]),
            ("C", [(cx + r, cy + k), (cx + k, cy + r), (cx, cy + r)]),
            ("C", [(cx - k, cy + r), (cx - r, cy + k), (cx - r, cy)]),
            ("C", [(cx - r, cy - k), (cx - k, cy - r), (cx, cy - r)]),
            ("C", [(cx + k, cy - r), (cx + r, cy - k), (cx + r, cy)]), ("Z", [])]

def polygon(points):
    return [("M", [points[0]])] + [("L", [p]) for p in points[1:]] + [("Z", [])]

def ring_sector(cx, cy, r_out, r_in, mid_deg, half_deg, steps=6):
    steps = 32 if PRECISE else steps
    outer = [(cx + r_out * math.cos(math.radians(mid_deg - half_deg + 2 * half_deg * i / steps)),
              cy + r_out * math.sin(math.radians(mid_deg - half_deg + 2 * half_deg * i / steps))) for i in range(steps + 1)]
    inner = [(cx + r_in * math.cos(math.radians(mid_deg + half_deg - 2 * half_deg * i / steps)),
              cy + r_in * math.sin(math.radians(mid_deg + half_deg - 2 * half_deg * i / steps))) for i in range(steps + 1)]
    return polygon(outer + inner)

def flatten(cmds, steps=8):
    """The first closed outline of a path as a list of points."""
    pts = []; cur = (0, 0)
    for op, p in cmds:
        if op in "ML":
            cur = p[0]; pts.append(cur)
        elif op == "C":
            x0, y0 = cur
            for i in range(1, steps + 1):
                u = i / steps; v = 1 - u
                pts.append((v**3*x0 + 3*v*v*u*p[0][0] + 3*v*u*u*p[1][0] + u**3*p[2][0],
                            v**3*y0 + 3*v*v*u*p[0][1] + 3*v*u*u*p[1][1] + u**3*p[2][1]))
            cur = p[2]
        elif op == "Z":
            break
    return pts

def clip_to(cmds, window):
    """Sutherland-Hodgman: the outline cut to a convex window (both as point lists; window clockwise on screen)."""
    out = flatten(cmds)
    for i in range(len(window)):
        ax, ay = window[i]; bx, by = window[(i + 1) % len(window)]
        inside = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) >= 0
        def cross(p, q):
            d1 = (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
            d2 = (bx - ax) * (q[1] - ay) - (by - ay) * (q[0] - ax)
            t = d1 / (d1 - d2)
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        src, out = out, []
        for j in range(len(src)):
            p, q = src[j - 1], src[j]
            if inside(q):
                if not inside(p): out.append(cross(p, q))
                out.append(q)
            elif inside(p):
                out.append(cross(p, q))
        if not out:
            return []
    return polygon(out)

def parse(d):
    toks = re.findall(r"[MLCZ]|-?\d+(?:\.\d+)?", d)
    cmds, i, op = [], 0, None
    while i < len(toks):
        if toks[i] in "MLCZ":
            op = toks[i]; i += 1
            if op == "Z":
                cmds.append(("Z", [])); continue
        n = 3 if op == "C" else 1
        cmds.append((op, [(float(toks[i + 2*j]), float(toks[i + 2*j + 1])) for j in range(n)]))
        i += 2 * n
    return cmds

# The card design's suit shapes, in a 100x100 box (the same paths as tools/make_suit_shapes.py).
SUITS = {
    "spade": parse("M50 4C62 22 96 38 96 61C96 75 86 83 74 83C64 83 57 78 53 71C54 81 58 89 68 96L32 96C42 89 46 81 47 71C43 78 36 83 26 83C14 83 4 75 4 61C4 38 38 22 50 4Z"),
    "heart": parse("M50 92C22 70 4 52 4 31C4 15 16 5 29 5C39 5 46 11 50 19C54 11 61 5 71 5C84 5 96 15 96 31C96 52 78 70 50 92Z"),
    "diamond": parse("M50 2C60 20 72 36 86 50C72 64 60 80 50 98C40 80 28 64 14 50C28 36 40 20 50 2Z"),
    "club": circle(50, 26, 20) + circle(26, 58, 20) + circle(74, 58, 20) + polygon([(42, 36), (58, 36), (60, 60), (40, 60)])
            + parse("M47 56C47 74 43 87 33 96L67 96C57 87 53 74 53 56Z"),
}

def suit(name, cx, cy, size, upside_down=False):
    m = mul(move(cx, cy), mul(scale(size / 100.0), move(-50, -50)))
    if upside_down:
        m = mul(turn(180, cx, cy), m)
    return apply(m, SUITS[name])

# ---------------------------------------------------------------- text as outlines

class Collect(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs); self.cmds = []
    def _moveTo(self, p): self.cmds.append(("M", [p]))
    def _lineTo(self, p): self.cmds.append(("L", [p]))
    def _curveToOne(self, a, b, c): self.cmds.append(("C", [a, b, c]))
    def _closePath(self): self.cmds.append(("Z", []))
    def _endPath(self): self.cmds.append(("Z", []))

class Face:
    def __init__(self, file, weight):
        self.font = instancer.instantiateVariableFont(TTFont(FONTS + file), {"wght": weight})
        self.glyphs = self.font.getGlyphSet(); self.cmap = self.font.getBestCmap()
        self.em = self.font["head"].unitsPerEm
        self.ascent = self.font["hhea"].ascent / self.em; self.descent = -self.font["hhea"].descent / self.em
        self.cap = self.font["OS/2"].sCapHeight / self.em

    def text(self, string, size, tracking=0.0):
        """Outlines with the baseline's left end at the origin, and the advance width."""
        s = size / self.em; x = 0.0; cmds = []
        for ch in string:
            name = self.cmap[ord(ch)]
            pen = Collect(self.glyphs); self.glyphs[name].draw(pen)
            cmds += apply((s, 0, 0, -s, x, 0), pen.cmds)
            x += self.font["hmtx"][name][0] * s + tracking
        return cmds, x - tracking

    def centred(self, string, size, cx, cy, tracking=0.0):
        """Outlines centred on a point, the capital height centred on cy."""
        cmds, width = self.text(string, size, tracking)
        return apply(move(cx - width / 2.0, cy + self.cap * size / 2.0), cmds)

    def in_line(self, string, size, cx, top, line, tracking=0.0):
        """As CardView._draw_text_centered: centred in a line box that starts at top."""
        cmds, width = self.text(string, size, tracking)
        baseline = top + (line - (self.ascent + self.descent) * size) / 2.0 + self.ascent * size
        return apply(move(cx - width / 2.0, baseline), cmds)

SLAB = Face("roboto_slab.ttf", 800)
PLAYFAIR_COURT = Face("playfair_display.ttf", 800)
PLAYFAIR = Face("playfair_display.ttf", 900)

# ---------------------------------------------------------------- svg

class Icon:
    def __init__(self, key):
        self.key = key; self.defs = []; self.body = []; self.n = 0

    def _id(self):
        self.n += 1; return "%s%d" % (self.key, self.n)

    def radial(self, cx, cy, r, stops):
        gid = self._id()
        self.defs.append('<radialGradient id="%s" gradientUnits="userSpaceOnUse" cx="%d" cy="%d" r="%d">%s</radialGradient>' % (
            gid, cx, cy, r, "".join('<stop offset="%s" stop-color="%s"%s/>' % (o, c, "" if a == 1 else ' stop-opacity="%s"' % a) for o, c, a in stops)))
        return "url(#%s)" % gid

    def linear(self, x1, y1, x2, y2, stops):
        gid = self._id()
        self.defs.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%d" y1="%d" x2="%d" y2="%d">%s</linearGradient>' % (
            gid, x1, y1, x2, y2, "".join('<stop offset="%s" stop-color="%s"/>' % (o, c) for o, c in stops)))
        return "url(#%s)" % gid

    def path(self, cmds, fill="none", opacity=1.0, stroke=None, width=0.0):
        extra = ' stroke="%s" stroke-width="%d" stroke-linejoin="round"' % (stroke, round(width)) if stroke else ""
        alpha = ' opacity="%.2f"' % opacity if opacity < 1.0 else ""
        self.body.append('<path d="%s" fill="%s"%s%s/>' % (to_d(cmds), fill, extra, alpha))

    def felt(self, centre, inner, mid, outer):
        self.path(rrect(0, 0, 1024, 1024, CORNER), self.radial(512, 430, 760, [(0, centre, 1), (0.38, inner, 1), (0.78, mid, 1), (1, outer, 1)]))

    def gold(self, top, bottom):
        return self.linear(0, top, 0, bottom, [(0, "#F6DE9C"), (0.45, GOLD), (1, "#B3842E")])

    def soft_shadow(self, cmds, drop, spread, strength=0.3, layers=3):
        """A blurred shadow faked with a few faint, growing copies (no SVG filters)."""
        if SMALL:
            return
        for i in range(layers):
            t = (i + 1) / layers
            self.path(apply(move(0, drop), cmds), "none", strength / layers * 1.6, "#000000", spread * t * 2)
        self.path(apply(move(0, drop), cmds), "#000000", strength)

    def svg(self, size):
        # No clipPath: OpenPencil imports one as a mask it then cannot save.
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 1024 1024">'
                '<defs>%s</defs>%s</svg>') % (size, size, "".join(self.defs), "".join(self.body))

GREEN = ("#2F9566", "#237850", "#12482F", "#08261A")
REDFELT = ("#BF4250", "#992E3C", "#5C1721", "#300B11")

def card(icon, m, rank, suit_name, s, both_indices=True, cut=False):
    """One card of the game's design; m maps the 250x350 master onto the icon, s is its scale.
    cut: the card runs off the icon, so it and its shadow are trimmed to the icon's shape."""
    color = RED if suit_name in ("heart", "diamond") else INK
    body = apply(m, rrect(0, 0, 250, 350, 18))
    if cut:
        window = flatten(rrect(0, 0, 1024, 1024, CORNER))
        for dx, dy in ((0, 4 * s), (-3 * s, 7 * s), (3 * s, 7 * s), (0, 11 * s)):
            icon.path(clip_to(apply(move(dx, dy), body), window), "#000000", 0.09)
        icon.path(clip_to(body, window), FACE)
    else:
        icon.soft_shadow(body, 10 * s, 9 * s, 0.28)
        icon.path(body, FACE, 1.0, EDGE, 2 * s)
    half = turn(180, 125, 175)
    for flip in (IDENT, half) if both_indices else (IDENT,):
        t = mul(m, flip)
        icon.path(apply(t, SLAB.in_line(rank, 50, 40, 12, 54)), color)
        icon.path(apply(t, suit(suit_name, 40, 12 + 54 + 2 + 15, 30)), color)
    if rank == "A":
        icon.path(apply(m, suit(suit_name, 125, 175, 120)), color)
        return
    icon.path(apply(m, rrect(80, 44, 90, 262, 8)), "#F6E1DE" if color == RED else "#E7E8EC", 1.0, color, 2 * s)
    icon.path(apply(m, polygon([(90, 174.5), (160, 174.5), (160, 175.5), (90, 175.5)])), color, 0.35)
    top = 44 + (131 - (80 + 12 + 30)) / 2.0
    for flip in (IDENT, half):
        t = mul(m, flip)
        icon.path(apply(t, PLAYFAIR_COURT.in_line(rank, 76, 125, top, 80)), color)
        icon.path(apply(t, suit(suit_name, 125, top + 80 + 12 + 15, 30)), color)

def place(cx, cy, s, deg):
    """Master card -> icon: scaled by s, turned by deg, its centre at (cx, cy)."""
    return mul(move(cx, cy), mul(turn(deg), mul(scale(s), move(-125, -175))))

def gold_frame(icon, inset, radius, width, opacity):
    icon.path(rrect(inset, inset, 1024 - 2 * inset, 1024 - 2 * inset, radius), "none", opacity, GOLD, width)

# ---------------------------------------------------------------- the samples

def sample_a():
    """Blackjack hand: Jack and Ace fanned on green felt."""
    icon = Icon("a"); icon.felt(*GREEN)
    card(icon, place(372, 520, 1.9, -12), "J", "heart", 1.9)
    card(icon, place(646, 540, 1.9, 9), "A", "spade", 1.9)
    return icon

def sample_b():
    """Gold spade on night."""
    icon = Icon("b")
    icon.path(rrect(0, 0, 1024, 1024, CORNER), icon.radial(512, 440, 760, [(0, "#2A303A", 1), (0.5, "#15181D", 1), (1, "#08090B", 1)]))
    gold_frame(icon, 58, 176, 7, 0.55)
    shape = suit("spade", 512, 505, 600)
    icon.soft_shadow(shape, 14, 16, 0.35)
    icon.path(shape, icon.gold(230, 800))
    return icon

def chip(icon, cx, cy, r):
    """The night chip with gold trim and a gold 21, and its shadow. Every size follows r."""
    drop = r * 0.091
    icon.path(circle(cx, cy + drop, r * 1.12), icon.radial(cx, cy + drop, r * 1.12, [(0, "#000000", 0.75), (0.8, "#000000", 0.55), (1, "#000000", 0)]))
    icon.path(circle(cx, cy, r), "#1B1D22")
    for i in range(6):
        icon.path(ring_sector(cx, cy, r, r * 0.76, -90 + 60 * i, 13), GOLD)
    icon.path(circle(cx, cy, r * 0.64), "#2B2E36")
    icon.path(circle(cx, cy, r * 0.66), "none", 1.0, GOLD, r * 0.04)
    icon.path(circle(cx, cy, r * 0.992), "none", 0.35, "#000000", r * 0.016)
    icon.path(SLAB.centred("21", r * 0.78, cx, cy, -r * 0.016), icon.gold(cy - r * 0.3, cy + r * 0.32))

def sample_c():
    """A night chip with a gold 21, on red felt."""
    icon = Icon("c"); icon.felt(*REDFELT)
    chip(icon, 512, 512, 372)
    return icon

def final_icon(out):
    """The chosen icon (C) at full quality: the square icon and Android's adaptive layers."""
    global PRECISE, CORNER
    PRECISE, CORNER = True, 0
    whole = sample_c()
    background = Icon("g"); background.felt(*REDFELT)
    # Launchers always show the middle 66 of the layer's 108 units (a circle 626 wide here)
    # and may crop the rest, so the chip stays inside it; only its shadow reaches further.
    foreground = Icon("f"); chip(foreground, 512, 512, 290)
    # The splash screen's logo: the same chip as large as the box allows, with room for its shadow.
    logo = Icon("l"); chip(logo, 512, 490, 430)
    for name, icon in (("icon_1024", whole), ("adaptive_background", background), ("adaptive_foreground", foreground), ("splash_chip", logo)):
        with open(os.path.join(out, name + ".svg"), "w") as f:
            f.write(icon.svg(1024))
        print(name + ".svg", "%d bytes" % len(icon.svg(1024)))

def sample_d():
    """Close-up of the Ace of spades, the card running off the icon."""
    icon = Icon("d"); icon.felt(*GREEN)
    s = 3.25
    m = mul(turn(-7, 512, 512), mul(move(138, 150), scale(s)))
    card(icon, m, "A", "spade", s, False, True)
    return icon

def sample_e():
    """A night spade with a gold rim and a gold 21, on blue felt."""
    icon = Icon("e"); icon.felt("#3A7BC8", "#2A5E9E", "#163863", "#0B1D36")
    shape = suit("spade", 512, 500, 680)
    icon.soft_shadow(shape, 16, 18, 0.35)
    icon.path(shape, icon.linear(0, 180, 0, 830, [(0, "#2B303A"), (1, NIGHT)]), 1.0, GOLD, 12)
    icon.path(SLAB.centred("21", 230, 512, 560, -4), icon.gold(470, 650))
    return icon

def sample_f():
    """A big gold 21 over the four suits, on purple felt."""
    icon = Icon("f"); icon.felt("#8656BD", "#683F97", "#3C225C", "#1F1131")
    gold_frame(icon, 58, 176, 7, 0.5)
    number = PLAYFAIR.centred("21", 600, 512, 440, -10)
    icon.soft_shadow(number, 12, 12, 0.3)
    icon.path(number, icon.gold(230, 660))
    for i, name in enumerate(("spade", "heart", "club", "diamond")):
        icon.path(suit(name, 512 + (i - 1.5) * 128, 800, 84), GOLD)
    return icon

SMALL = False

SAMPLES = {"a": sample_a, "b": sample_b, "c": sample_c, "d": sample_d, "e": sample_e, "f": sample_f}

if __name__ == "__main__":
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    if "--final" in sys.argv:
        final_icon(out); sys.exit()
    for key, make in SAMPLES.items():
        icon = make()
        for size in (512,):
            with open(os.path.join(out, "%s_%d.svg" % (key, size)), "w") as f:
                f.write(icon.svg(size))
        SMALL = True
        small = make(); small.key += "s"
        with open(os.path.join(out, "%s_80.svg" % key), "w") as f:
            f.write(small.svg(80))
        SMALL = False
        print(key, make.__doc__, "%d bytes" % len(icon.svg(512)))
