#!/usr/bin/env python3
"""Draws the patterned fans in the site's headers and on its cards.

    python3 _art/make_fans.py

Needs Python 3.9 or later and nothing else. It writes SVG files to assets/img/fans/.
Don't edit those by hand: change this file and run it again.

    home.svg, research.svg, ...   the patterned fans in each section's header
    profile.svg                   the same, for people's own pages
    base.svg                      the faint plain fans behind them, and in the footer
    cards.svg                     every pattern in every colouring, for the corners of cards

It also writes _art/patterns.svg, a labelled chart of the patterns and colourings to
choose from.


HOW THE PICTURE WORKS

Every pattern lives inside a fan, and every fan stands on a straight line. That rule is
what lets mosaic tiles and Art Deco fans share one picture.

From left to right, a header reads like the WITS wordmark: a suggestion being accepted.
Plain fans come first (base.svg), then faint patterns, then muted colours, then full
colour. One fan in each header holds the cursor.

The arrangement is shuffled, but from a fixed seed, so the same settings always give
exactly the same files. Neighbouring fans avoid sharing a background colour or, where
there is a choice, a pattern.


HOW TO CHANGE IT

Change a section's pattern   Edit its line in HEADERS, near the end of this file.
Reshuffle a header           Change its seed to any other number.
Add a section                Add a line to HEADERS and run this. In assets/css/site.css, copy
                             one of the [data-section] lines. Then put the same data-section
                             on the <body> of that section's pages.
Add a pattern                Write a function like the ones below and add it to the END of
                             PATTERNS, because the style sheet counts columns in cards.svg.
                             To use it on cards, also add a .fan-... class in site.css.
                             The home page mixes every pattern, so its header changes too.
Change the colours           Edit FAINT, MUTED and BRIGHT for headers, or CARDS for cards.
"""
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
FANS = os.path.join(HERE, "..", "assets", "img", "fans")

# From the visual identity (logo/IDENTITY-HANDOFF.md). SKY is its cursor colour on dark.
INK, BLUE, PAPER, SKY = "#192228", "#2867e1", "#fbfaf7", "#a6c8ff"
# Added for the fans.
NAVY, BRASS = "#1f3a63", "#d3a24c"


# ---------- Small helpers ----------

def n(value):
    """A number with at most one decimal place, to keep the files small."""
    return f"{value:.1f}".removesuffix(".0")


def disc(r, fill, x=0, y=0):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}"/>'


def ring(r, stroke, width):
    return f'<circle r="{n(r)}" fill="none" stroke="{stroke}" stroke-width="{n(width)}"/>'


def save(folder, name, width, height, body):
    with open(os.path.join(folder, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>\n')


# ---------- The patterns ----------
#
# Each one fills a circle of radius 100 centred on (0, 0). Only the top half shows, as a
# fan that opens upwards from (0, 0), so y runs from -100 at the top to 0 at the base.
# Whatever spills outside the circle is trimmed off later.
#
# bg is the background, main the main colour and accent the highlight.

def bands(bg, main, accent):
    return disc(100, bg) + disc(86, main) + disc(70, bg) + disc(54, accent) + disc(38, bg) + disc(22, main)


def arcs(bg, main, accent):
    return disc(100, bg) + "".join(ring(r, main, 4.5) for r in (87, 73, 59, 45, 31)) + disc(17, accent)


def rays(bg, main, accent):
    out, step = disc(100, bg), math.pi / 13
    for i in range(0, 13, 2):
        p, q = math.pi + i * step, math.pi + (i + 1) * step
        out += (f'<path d="M0 0L{n(89 * math.cos(p))} {n(89 * math.sin(p))}'
                f'A89 89 0 0 1 {n(89 * math.cos(q))} {n(89 * math.sin(q))}Z" fill="{main}"/>')
    return out + disc(24, bg) + disc(17, accent)


def eye(bg, main, accent):
    """A peacock feather."""
    out = disc(100, bg)
    for i in range(1, 12):
        t = math.pi + i * math.pi / 12
        out += f'<path d="M0 0L{n(90 * math.cos(t))} {n(90 * math.sin(t))}" stroke="{main}" stroke-width="3.5"/>'
    return out + disc(41, bg, 0, -50) + disc(36, main, 0, -50) + disc(26, bg, 0, -50) + disc(16, accent, 0, -50)


def petals(bg, main, accent):
    out = disc(100, bg)
    for i, turn in enumerate((-69, -46, -23, 0, 23, 46, 69)):
        out += (f'<path d="M0 -10C17 -34 17 -62 0 -91C-17 -62 -17 -34 0 -10Z" '
                f'fill="{accent if i % 2 else main}" transform="rotate({turn})"/>')
    return out


def steps(bg, main, accent):
    """Stepped pyramids, one inside the other."""
    def pyramid(size, fill):
        d = f"M0 {n(-92 * size)}"
        for w, y in ((13, -92), (29, -77), (45, -62), (61, -47), (77, -32)):
            d += f"V{n(y * size)}H{n(w * size)}"
        d += "V0H" + n(-77 * size)
        for w, y in ((77, -32), (61, -47), (45, -62), (29, -77), (13, -92)):
            d += f"H{n(-w * size)}V{n(y * size)}"
        return f'<path d="{d}Z" fill="{fill}"/>'
    return disc(100, bg) + pyramid(1, main) + pyramid(0.76, bg) + pyramid(0.53, accent) + pyramid(0.29, bg)


def cubes(bg, main, accent):
    """Stacked cubes: tops in the accent, left faces in the main colour, right faces left as background."""
    side, tops, lefts = 25, "", ""
    w = side * math.sqrt(3) / 2
    for j in range(-4, 2):
        for i in range(-3, 4):
            x, y = i * 2 * w + (w if j % 2 else 0), j * 1.5 * side + 8
            if math.hypot(x, y) < 122 and y < 45:
                tops += f"M{n(x)} {n(y - side)}l{n(w)} {n(side / 2)}l{n(-w)} {n(side / 2)}l{n(-w)} {n(-side / 2)}z"
                lefts += f"M{n(x - w)} {n(y - side / 2)}l{n(w)} {n(side / 2)}v{n(side)}l{n(-w)} {n(-side / 2)}z"
    return disc(100, bg) + f'<path d="{tops}" fill="{accent}"/><path d="{lefts}" fill="{main}"/>' + ring(97, bg, 6)


def diamonds(bg, main, accent):
    rows = ["", ""]
    for j in range(-5, 2):
        for i in range(-4, 5):
            x, y = i * 32 + (16 if j % 2 else 0), j * 23 + 2
            if math.hypot(x, y) < 112 and y < 45:
                rows[j % 2] += f"M{x} {y - 19}l12 19l-12 19l-12 -19z"
    return disc(100, bg) + f'<path d="{rows[0]}" fill="{main}"/><path d="{rows[1]}" fill="{accent}"/>' + ring(97, bg, 6)


def stripes(bg, main, accent):
    out = disc(100, bg)
    for i in range(-5, 6):
        x = i * 16
        top = math.sqrt(max(0, 89 ** 2 - (abs(x) + 4) ** 2))
        out += f'<path d="M{x - 4} 20V{n(-top)}H{x + 4}V20Z" fill="{accent if i % 5 == 0 else main}"/>'
    return out


def scales(bg, main, accent):
    """Rows of small overlapping fans."""
    def row(points, r, fill):
        return f'<path d="{"".join(f"M{n(x - r)} {n(y)}a{r} {r} 0 0 1 {2 * r} 0z" for x, y in points)}" fill="{fill}"/>'
    out, r = disc(100, bg), 25
    for j in range(8):
        y = -88 + j * r / 2
        points = [(i * 2 * r + (r if j % 2 else 0), y) for i in range(-3, 4)]
        points = [(x, y) for x, y in points if math.hypot(x, y) < 120]
        out += row(points, 25, bg) + row(points, 22, accent if j % 4 in (0, 1) else main) + row(points, 15, bg) + row(points, 9, main)
    return out + ring(97, bg, 6)


def arches(bg, main, accent):
    """Arches one inside the other, with two columns on either side."""
    def arch(w, fill):
        return f'<path d="M{-w} 30V-45A{w} {w} 0 0 1 {w} -45V30Z" fill="{fill}"/>'

    def column(x, top):
        return f"M{x - 5} 30V{top}A5 5 0 0 1 {x + 5} {top}V30Z"
    sides = "".join(f'<path d="{column(s * 58, -66)} {column(s * 74, -46)}" fill="{accent}"/>' for s in (-1, 1))
    return disc(100, bg) + sides + arch(46, main) + arch(35, bg) + arch(24, accent) + arch(13, bg)


def caret(bg, main, accent):
    """The WITS cursor."""
    return disc(100, bg) + f'<rect x="-5.5" y="-84" width="11" height="66" fill="{main}"/>'


# The order is also the order of the columns in cards.svg, which site.css relies on.
PATTERNS = [bands, arcs, rays, eye, petals, steps, cubes, diamonds, stripes, scales, arches, caret]


# ---------- Colourings: (bg, main, accent) ----------

NIGHT = "url(#n)"  # the soft gradient of the plain fans; defined below
FAINT = [(NIGHT, "#34507a", "#4a6da3"), (NIGHT, "#3b5b8a", "#34507a")]
MUTED = [(INK, SKY, PAPER), (NAVY, SKY, BRASS), (INK, BLUE, SKY), (NAVY, PAPER, SKY)]
BRIGHT = [(BLUE, PAPER, SKY), (PAPER, INK, BLUE), (SKY, INK, PAPER), (BLUE, SKY, PAPER), (PAPER, BLUE, INK), (BRASS, INK, PAPER)]

# The order is also the order of the rows in cards.svg.
CARDS = {
    "blue": (BLUE, PAPER, SKY),
    "ink": (INK, SKY, PAPER),
    "sky": (SKY, INK, PAPER),
    "navy": (NAVY, SKY, BRASS),
    "brass": (BRASS, INK, PAPER),
}


# ---------- Rows of fans ----------

R = 56               # radius of a fan in the headers
WIDTH = 15 * 2 * R   # of a header picture; enough for a screen 3400px wide


def standing(width, height):
    """Where every fan stands, from the back row to the front: (row, column, x, y).

    Row 0 is the front one, on the bottom edge. Each row behind it stands half a fan
    higher and is shifted sideways by half a fan."""
    for row in range(math.ceil((height + R) / (R / 2)), -1, -1):
        for col in range(-1, math.ceil(width / (2 * R)) + 2):
            yield row, col, col * 2 * R + (R if row % 2 else 0), height - row * R / 2


def night(r):
    return (f'<radialGradient id="n" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{r}"><stop offset=".3" stop-color="{INK}"/>'
            '<stop offset="1" stop-color="#22364f"/></radialGradient>')


# A soft shadow just outside a fan's edge, so that each one looks like a piece of paper
# lying on the ones behind it.
SHADOW = (f'<radialGradient id="s" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{R + 9}"><stop offset="{R / (R + 9):.3f}" stop-color="#0b1115" stop-opacity=".55"/>'
          '<stop offset="1" stop-color="#0b1115" stop-opacity="0"/></radialGradient>')


def plain_fans(name, height=616):
    """The faint fans behind everything. Two fans wide, and tiles sideways."""
    rim = f'<circle r="{R}" fill="{NIGHT}" stroke="#5b7fb4" stroke-width="1.1" vector-effect="non-scaling-stroke"/>'
    lines = "".join(f'<circle r="{n(R * size)}" stroke="{colour}"/>'
                    for size, colour in ((0.83, "#3c5474"), (0.66, "#354b68"), (0.49, "#2f425c"), (0.32, "#2a3b52")))
    defs = night(R) + SHADOW + f'<g id="f"><circle r="{R + 9}" fill="url(#s)"/>{rim}<g fill="none" stroke-width="1.1">{lines}</g></g>'
    fans = "".join(f'<use href="#f" x="{x}" y="{n(y)}"/>' for _, _, x, y in standing(4 * R, height))
    save(FANS, name, 4 * R, height, f"<defs>{defs}</defs>{fans}")


def crossing(x, y, r):
    """Where the edge of a fan at (0, 0) crosses the edge of a circle of radius r at (x, y): the upper point."""
    d = math.hypot(x, y)
    along = (R * R - r * r + d * d) / (2 * d)
    across = math.sqrt(R * R - along * along)
    px, py = along * x / d, along * y / d
    return min((px + across * y / d, py - across * x / d), (px - across * y / d, py + across * x / d), key=lambda p: p[1])


def uncovered(front_two_rows):
    """Outline of the part of a fan that the fans in front leave showing.

    Fans are cut to this shape because a bright one hidden behind a dark one would
    otherwise leave a thin bright line around its edge."""
    q = R + 0.55  # leave room for the outlines of the fans in front
    x, y = crossing(R, R / 2, q)
    top = f"M{n(-x)} {n(y)}A{R} {R} 0 0 1 {n(x)} {n(y)}"
    if front_two_rows:  # row 1: nothing stands in front of its base
        return f"{top}A{q} {q} 0 0 0 0 {R / 2}A{q} {q} 0 0 0 {n(-x)} {n(y)}Z"
    base = R - math.sqrt(q * q - R * R / 4)
    return f"{top}A{q} {q} 0 0 0 {n(base)} -.5H{n(-base)}A{q} {q} 0 0 0 {n(-x)} {n(y)}Z"


def colourings(progress):
    """The colours to choose from, from the suggestion end (0) to the finished end (1)."""
    return FAINT if progress < 0.22 else MUTED if progress < 0.55 else BRIGHT


def header(name, patterns, seed, height=336, cursor=(3, 1)):
    """The patterned fans in a header. `cursor` is the (row, column) of the fan that holds the cursor."""
    shuffle = random.Random(seed)
    placed = {cursor: (caret, (PAPER, BLUE, INK))}
    drawings, fans = {}, ""

    for row, col, x, y in standing(WIDTH, height):
        if y < R or not -R < x < WIDTH + R:
            continue  # whole fans only, so that a header taller than the picture still ends in a tidy row

        if (row, col) not in placed:
            progress = (x - 60 - 14 * row) / 620 + shuffle.uniform(-0.12, 0.12)
            if progress < 0:
                continue
            side = 1 if row % 2 else -1
            near = [placed.get(spot) for spot in (
                (row + 1, col), (row + 1, col + side), (row + 2, col), (row, col - 1),
                (row - 1, col), (row - 1, col + side), (row - 2, col), (row, col + 1))]
            fewest = None
            for _ in range(60):
                pick = (shuffle.choice(patterns), shuffle.choice(colourings(progress)))
                clashes = sum((other[0] is pick[0] and len(patterns) > 2) + 2 * (other[1][0] == pick[1][0]) for other in near if other)
                if fewest is None or clashes < fewest:
                    fewest, placed[row, col] = clashes, pick
                if not clashes:
                    break

        drawing = drawings.setdefault(placed[row, col], f"p{len(drawings)}")
        shape = "abc"[min(row, 2)]
        shadows = ""  # cast by the fans in front
        if row > 0:
            shadows += f'<use href="#s1" x="{R}" y="{n(R / 2)}"/><use href="#s1" x="{-R}" y="{n(R / 2)}"/>'
        if row > 1:
            shadows += f'<use href="#s1" y="{R}"/>'
        fans += (f'<g transform="translate({x} {n(y)})"><g clip-path="url(#{shape})"><use href="#{drawing}"/>{shadows}</g>'
                 f'<use href="#r"/></g>')

    x, y = crossing(R, R / 2, R)
    defs = (night(100) + SHADOW + f'<circle id="s1" r="{R + 9}" fill="url(#s)"/>'
            f'<clipPath id="a"><circle r="{R}"/></clipPath><clipPath id="b"><path d="{uncovered(True)}"/></clipPath>'
            f'<clipPath id="c"><path d="{uncovered(False)}"/></clipPath><clipPath id="d"><circle r="100"/></clipPath>'
            f'<path id="r" d="M{n(-x)} {n(y)}A{R} {R} 0 0 1 {n(x)} {n(y)}" fill="none" stroke="{INK}" stroke-width="1.2"/>')
    for (pattern, colours), drawing in drawings.items():
        defs += f'<g id="{drawing}" transform="scale({R / 100})"><g clip-path="url(#d)">{pattern(*colours)}</g></g>'
    save(FANS, name, WIDTH, height, f"<defs>{defs}</defs>{fans}")


# ---------- Single fans ----------

TRIM = '<defs><clipPath id="d"><circle r="100"/></clipPath></defs>'


def single(pattern, colours, x, y, r):
    return (f'<svg x="{x}" y="{y}" width="{2 * r}" height="{r}" viewBox="-100 -100 200 100">'
            f'<g clip-path="url(#d)">{pattern(*colours)}</g></svg>')


def card_fans(name, r=42, gap=8):
    """A column per pattern and a row per colouring. If you change these sizes, change
    the ones for .work::after in site.css too. The gaps keep neighbours out of sight
    when a fan grows."""
    w, h = 2 * r + gap, r + gap
    body = "".join(single(pattern, colours, col * w, row * h, r)
                   for row, colours in enumerate(CARDS.values()) for col, pattern in enumerate(PATTERNS))
    save(FANS, name, w * len(PATTERNS), h * len(CARDS), TRIM + body)


def chart(name):
    """Every pattern and colouring, labelled, for choosing from."""
    left, top, w, h, r = 90, 40, 108, 62, 46
    width, height = left + w * len(PATTERNS), top + h * len(CARDS) + 6
    body = f'<rect width="{width}" height="{height}" fill="#fff"/><g font-family="Menlo, Consolas, monospace" font-size="13" fill="{INK}">'
    body += "".join(f'<text x="{left + col * w + r}" y="26" text-anchor="middle">{pattern.__name__}</text>' for col, pattern in enumerate(PATTERNS))
    body += "".join(f'<text x="14" y="{top + row * h + r - 4}">{row} {colouring}</text>' for row, colouring in enumerate(CARDS))
    body += "</g>" + "".join(single(pattern, colours, left + col * w, top + row * h, r)
                             for row, colours in enumerate(CARDS.values()) for col, pattern in enumerate(PATTERNS))
    save(HERE, name, width, height, TRIM + body)


# ---------- What goes where ----------

EVERYTHING = [pattern for pattern in PATTERNS if pattern is not caret]

# One line per section: the patterns its fans are made from, and a seed for the shuffle.
HEADERS = {
    "home": dict(patterns=EVERYTHING, seed=4, height=504),
    "research": dict(patterns=[eye, scales, cubes, arcs], seed=3),  # one for each theme on the page
    "people": dict(patterns=[arches], seed=5),
    "profile": dict(patterns=[arches], seed=5, cursor=(0, 1)),      # lower, clear of the cursor after the name
    "experiments": dict(patterns=[diamonds], seed=2),
    "partners": dict(patterns=[petals], seed=2),
    "press": dict(patterns=[rays], seed=2),
    "blog": dict(patterns=[stripes], seed=2),
    "careers": dict(patterns=[steps], seed=2),
}

if __name__ == "__main__":
    os.makedirs(FANS, exist_ok=True)
    plain_fans("base.svg")
    for section, settings in HEADERS.items():
        header(section + ".svg", **settings)
    card_fans("cards.svg")
    chart("patterns.svg")
    print(f"Drew {len(HEADERS) + 2} files in {os.path.relpath(FANS)} and a chart of the patterns in {os.path.relpath(HERE)}/patterns.svg")
