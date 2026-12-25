"""Generates the SVG art for the look-and-feel explorations. Run: python3 gen_art.py"""
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "art") + "/"

# Identity colours, plus the designer's "reverse" set for dark backgrounds.
INK, FIELD, BLUE, PAPER, WHITE = "#192228", "#b7c1c7", "#2867e1", "#fbfaf7", "#ffffff"
SKY, MIST = "#a6c8ff", "#dfe6ea"
BRASS = "#d3a24c"  # not in the identity; Mosaic only


def write(name, w, h, body):
    with open(OUT + name, "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>\n')


# ---------- Fans ----------

def fans(name, r, cols, h, arcs, inner, outer, rim, width=1.0):
    """Overlapping fans, same construction as the live site's, with a soft gradient
    in each one. `arcs` is a list of (radius, colour). Tiles horizontally."""
    w = cols * 2 * r
    fan = f'<path d="M{-r} 0A{r} {r} 0 0 1 {r} 0Z" fill="url(#g)" stroke="{rim}"/>'
    fan += "".join(f'<path d="M{-a} 0A{a} {a} 0 0 1 {a} 0" stroke="{c}"/>' for a, c in arcs)
    body = (f'<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="{r}">'
            f'<stop offset=".25" stop-color="{inner}"/><stop offset="1" stop-color="{outer}"/></radialGradient>'
            f'<g id="f" fill="none" stroke-width="{width}">{fan}</g></defs>')
    row, y = 0, 0
    while y - r < h:
        x = 0 if row % 2 == 0 else r
        while x <= w:
            body += f'<use href="#f" x="{x}" y="{y}"/>'
            x += 2 * r
        y += r / 2
        row += 1
    write(name, w, h, body)


fans("fans-night.svg", 40, 6, 480,
     [(33, "#3c5474"), (26, "#354b68"), (19, "#2f425c"), (12, "#2a3b52")],
     INK, "#22364f", "#5b7fb4", 1.1)
fans("fans-sky.svg", 24, 10, 480, [(17, "#b3c8ef"), (10, "#b3c8ef"), (4, "#b3c8ef")], "#dfe8f8", "#d3dff5", "#a4bdea", 1)
fans("fans-ink.svg", 24, 10, 60, [(17, INK), (10, INK), (4, BLUE)], PAPER, PAPER, INK, 1.3)

# Light grain for dark surfaces: the live grain, recoloured.
write("grain-light.svg", 600, 600,
      '<filter id="g" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">'
      '<feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="3" seed="7" stitchTiles="stitch"/>'
      '<feColorMatrix values="0 0 0 0 0.78  0 0 0 0 0.86  0 0 0 0 1  0.5 0 0 0 -0.21"/></filter>'
      '<rect width="100%" height="100%" filter="url(#g)"/>')

# Soft shadow cast by a row of scallops (radius 24). Tiles horizontally.
write("scallop-shadow.svg", 48, 40,
      '<filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>'
      f'<g filter="url(#b)" fill="{INK}" fill-opacity=".34">'
      + "".join(f'<circle cx="{x}" cy="36" r="24"/>' for x in (-24, 24, 72)) + '</g>')


# ---------- Mosaic ----------

T = 64


def rect(c, x=0, y=0, w=T, h=T):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'


def quarter(r, c):
    return f'<path d="M0 {T}V{T - r}A{r} {r} 0 0 1 {r} {T}Z" fill="{c}"/>'


def fan(bg, a, b):
    return rect(bg) + quarter(64, a) + quarter(48, bg) + quarter(32, b) + quarter(16, bg)


def arcs(bg, a, b):
    return rect(bg) + "".join(
        f'<path d="M0 {T - r}A{r} {r} 0 0 1 {r} {T}" fill="none" stroke="{a}" stroke-width="2.5"/>' for r in range(12, 64, 10)
    )


def rays(bg, a, b):
    out = rect(bg)
    for i in range(0, 9, 2):
        p, q = math.radians(i * 10), math.radians(i * 10 + 10)
        out += (f'<path d="M0 {T}L{96 * math.cos(p):.2f} {T - 96 * math.sin(p):.2f}'
                f'L{96 * math.cos(q):.2f} {T - 96 * math.sin(q):.2f}Z" fill="{a}"/>')
    return out + quarter(18, b)


def arch(bg, a, b):
    def one(r, c):
        return f'<path d="M{32 - r} {T}V32A{r} {r} 0 0 1 {32 + r} 32V{T}Z" fill="{c}"/>'
    return rect(bg) + one(32, a) + one(23, bg) + one(14, b) + one(5, bg)


def steps(bg, a, b):
    return rect(bg) + rect(a, 0, 48, 64, 16) + rect(b, 8, 32, 48, 16) + rect(a, 16, 16, 32, 16) + rect(b, 24, 0, 16, 16)


def cube(bg, a, b):
    return (rect(bg) + f'<path d="M32 4L56.25 18L32 32L7.75 18Z" fill="{b}"/>'
            f'<path d="M7.75 18L32 32V60L7.75 46Z" fill="{a}"/>'
            f'<path d="M56.25 18L32 32V60L56.25 46Z" fill="{a}" fill-opacity=".55"/>')


def petal(bg, a, b):
    return rect(bg) + f'<path d="M0 {T}A64 64 0 0 1 64 0A64 64 0 0 1 0 {T}Z" fill="{a}"/><path d="M0 {T}L64 0" stroke="{b}" stroke-width="2.5"/>'


def scales(bg, a, b):
    def half(x, y, c1, c2):
        return "".join(f'<path d="M{x - r} {y}A{r} {r} 0 0 1 {x + r} {y}Z" fill="{c}"/>' for r, c in ((32, c1), (22, c2), (12, c1)))
    return rect(bg) + half(0, 32, a, bg) + half(64, 32, a, bg) + half(32, 64, b, bg)


def target(bg, a, b):
    return rect(bg) + "".join(f'<circle cx="32" cy="32" r="{r}" fill="{c}"/>' for r, c in ((32, a), (23, bg), (14, b), (5, bg)))


def diamond(bg, a, b):
    return rect(bg) + "".join(f'<path d="M32 {32 - r}L{32 + r} 32L32 {32 + r}L{32 - r} 32Z" fill="{c}"/>' for r, c in ((32, a), (22, bg), (12, b)))


def stripes(bg, a, b):
    return rect(bg) + "".join(rect(a, x, 0, 4, T) for x in range(2, 64, 10))


def caret(bg, a, b):
    return rect(PAPER) + rect(BLUE, 30, 9, 4, 46)


SCHEMES = [
    (PAPER, INK, BLUE), (BLUE, PAPER, SKY), (INK, SKY, PAPER), (SKY, INK, PAPER),
    (MIST, BLUE, INK), (PAPER, BLUE, INK), (INK, PAPER, BLUE), (MIST, INK, WHITE),
]
WARM = [(BRASS, INK, PAPER), (PAPER, BRASS, INK), (INK, BRASS, PAPER)]
SPINS = {fan, arcs, rays, petal}  # tiles that look good at any quarter turn


def tile(kind, scheme, x, y, turn):
    return (f'<svg x="{x}" y="{y}" width="{T}" height="{T}" viewBox="0 0 {T} {T}">'
            f'<g transform="rotate({turn} 32 32)">{kind(*scheme)}</g></svg>')


def mosaic(name, kinds, cols, rows, seed):
    rnd = random.Random(seed)
    grid, body = {}, ""
    # One caret per wall, kept away from the edges, where it might be cropped.
    caret_at = (rnd.randrange(2, 7), rnd.randrange(3))
    for y in range(rows):
        for x in range(cols):
            near = [grid.get((x - 1, y)), grid.get((x, y - 1))]
            for _ in range(60):
                kind = caret if (x, y) == caret_at else rnd.choice(kinds)
                scheme = rnd.choice(WARM if rnd.random() < 0.13 else SCHEMES)
                if all(n is None or (n[1][0] != scheme[0] and (n[0] != kind or len(kinds) < 4)) for n in near):
                    break
            grid[(x, y)] = (kind, scheme)
            body += tile(kind, scheme, x * T, y * T, rnd.choice((0, 90, 180, 270)) if kind in SPINS else 0)
    write(name, cols * T, rows * T, body)


# Each page leans on a different figure.
WALLS = {
    "home": ([fan, fan, scales, rays, arcs, petal], 3),
    "research": ([cube, cube, diamond, rays, fan, stripes], 11),
    "people": ([arch, arch, arch, target, scales, petal], 5),
    "experiments": ([target, diamond, petal, arcs, fan, cube], 8),
    "partners": ([petal, petal, target, arcs, scales], 21),
    "press": ([rays, rays, arcs, stripes, fan], 2),
    "blog": ([stripes, scales, fan, steps, arcs], 14),
    "careers": ([steps, steps, arch, rays, fan], 6),
}
for page, (kinds, seed) in WALLS.items():
    mosaic(f"wall-{page}.svg", kinds, 16, 8 if page == "home" else 4, seed)

# Emblems: one per paper or post, used in order.
EMBLEMS = [
    (fan, 0, 0), (cube, 3, 0), (rays, 1, 90), (arch, 2, 0), (scales, 4, 0), (petal, 5, 0), (target, 6, 0), (steps, 0, 0),
    (diamond, 1, 0), (arcs, 2, 180), (fan, 3, 270), (cube, 6, 0), (rays, 0, 180), (arch, 5, 0), (target, 3, 0), (petal, 2, 90),
]
write("emblems.svg", T * len(EMBLEMS), T, "".join(tile(k, SCHEMES[s], i * T, 0, turn) for i, (k, s, turn) in enumerate(EMBLEMS)))
print("ok")
