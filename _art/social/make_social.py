#!/usr/bin/env python3
"""Draws the lab's social media images: banners, sets of three posts, and profile pictures.

    python3 _art/social/make_social.py             draw everything as SVG, into art/
    python3 _art/social/make_social.py --export    also save files ready to upload, into ready/

To see every design on every platform, start the local preview and open /_art/social/.

Drawing needs only Python 3.9 or later. Exporting takes about a minute, and also needs a Mac
with Microsoft Edge, which turns the SVGs into pixels, and sips, which comes with macOS.

There are five designs, each drawn separately for every platform, because each one crops
differently and covers part of the banner with the profile picture:

    x           1500 x 500
    bluesky     1500 x 500    computers trim the top and bottom, so the fans stand higher
    linkedin    1512 x 256
    youtube     2560 x 1440   only televisions show it all; the rest show a strip across the middle
    posts       3240 x 1920   three posts side by side, to pin on Instagram and TikTok;
                              Instagram uses the middle 1440 of the height

For TikTok's profile background, reuse youtube-banner.jpg. The numbered TikTok files are posts.
There are also four profile pictures, which work everywhere.

The fans and their patterns come from _art/make_fans.py, so they match the website.


SIZES, AND HIGH-RESOLUTION SCREENS

The drawings can be saved at any size, but a bigger file only helps where the platform keeps
the extra pixels. In December 2026, that was only LinkedIn:

    linkedin    saved at twice its recommended size. It shows covers up to 1920 wide, but it cut
                a 1512 file down to 1198, which looked soft. Four times looks the same as twice.
    x           shows 1500 x 500 at most
    bluesky     shrinks banners to 2000 wide before uploading them
    youtube     shows 2560 wide at most
    instagram   shrinks posts to 1080 wide
    tiktok      takes photo posts up to 1080 wide


HOW TO CHANGE IT

Change a file's size         Edit its line in UPLOADS, keeping the proportions.
Reshuffle the fans           Change the number in Chooser(...) in header, wall or paper. Peacock
                             and skyline are laid out by hand instead.
Move the lab's name          Edit words(), which places it for each platform.
Add a design                 Write a function like the five below and add it to DESIGNS. Then add its
                             name to explore.js, and its two buttons to index.html.
"""
import math
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
ART, READY = os.path.join(HERE, "art"), os.path.join(HERE, "ready")
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, "_art"))
import make_fans as fans  # noqa: E402
from make_fans import BLUE, BRASS, BRIGHT, FAINT, INK, MUTED, NAVY, NIGHT, PAPER, SKY, n  # noqa: E402
from make_fans import arches, arcs, bands, caret, cubes, diamonds, eye, petals, rays, scales, steps, stripes  # noqa: E402

WHITE = "#ffffff"
EVERYTHING = fans.EVERYTHING


# ---------- Lettering, as outlines ----------

class Font:
    """Reads letter shapes from a TrueType file, so that the images don't depend on installed fonts."""

    def __init__(self, name):
        with open(os.path.join(ROOT, "logo", "fonts", name), "rb") as f:
            self.data = f.read()
        count = self.u16(4)
        table = {self.data[12 + i * 16:16 + i * 16].decode(): self.u32(20 + i * 16) for i in range(count)}
        self.glyf, self.hmtx, self.metrics = table["glyf"], table["hmtx"], self.u16(table["hhea"] + 34)
        glyphs, loca = self.u16(table["maxp"] + 4), table["loca"]
        long = self.u16(table["head"] + 50)
        self.loca = [self.u32(loca + i * 4) if long else self.u16(loca + i * 2) * 2 for i in range(glyphs + 1)]
        cmap = table["cmap"]
        self.cmap = next(cmap + self.u32(cmap + 8 + i * 8) for i in range(self.u16(cmap + 2)) if self.u16(cmap + self.u32(cmap + 8 + i * 8)) == 4)

    def u16(self, at): return struct.unpack_from(">H", self.data, at)[0]
    def s16(self, at): return struct.unpack_from(">h", self.data, at)[0]
    def u32(self, at): return struct.unpack_from(">I", self.data, at)[0]

    def index(self, char):
        code, t = ord(char), self.cmap
        size = self.u16(t + 6)
        for i in range(0, size, 2):
            if self.u16(t + 14 + i) >= code:
                start, delta, at = self.u16(t + 16 + size + i), self.u16(t + 16 + 2 * size + i), t + 16 + 3 * size + i
                if start > code:
                    return 0
                offset = self.u16(at)
                return (code + delta) % 65536 if not offset else (self.u16(at + offset + 2 * (code - start)) + delta) % 65536
        return 0

    def contours(self, glyph):
        at = self.glyf + self.loca[glyph]
        if self.loca[glyph] == self.loca[glyph + 1]:
            return []
        parts = self.s16(at)
        at += 10
        if parts < 0:  # made of other glyphs
            out = []
            while True:
                flags, other = self.u16(at), self.u16(at + 2)
                dx, dy = (self.s16(at + 4), self.s16(at + 6)) if flags & 1 else struct.unpack_from(">bb", self.data, at + 4)
                at += 8 if flags & 1 else 6
                a, b, c, d = 1, 0, 0, 1
                if flags & 8:
                    a = d = self.s16(at) / 16384
                    at += 2
                elif flags & 64:
                    a, d = self.s16(at) / 16384, self.s16(at + 2) / 16384
                    at += 4
                elif flags & 128:
                    a, b, c, d = (self.s16(at + 2 * i) / 16384 for i in range(4))
                    at += 8
                out += [[(a * x + c * y + dx, b * x + d * y + dy, on) for x, y, on in line] for line in self.contours(other)]
                if not flags & 32:
                    return out
        ends = [self.u16(at + 2 * i) for i in range(parts)]
        at += 2 * parts
        at += 2 + self.u16(at)
        flags = []
        while len(flags) <= ends[-1]:
            flags.append(self.data[at])
            at += 1
            if flags[-1] & 8:
                flags += [flags[-1]] * self.data[at]
                at += 1
        axes = []
        for short, same in ((2, 16), (4, 32)):
            value, axis = 0, []
            for flag in flags:
                if flag & short:
                    value += self.data[at] if flag & same else -self.data[at]
                    at += 1
                elif not flag & same:
                    value += self.s16(at)
                    at += 2
                axis.append(value)
            axes.append(axis)
        points = [(x, y, flag & 1) for x, y, flag in zip(*axes, flags)]
        return [points[start:end + 1] for start, end in zip([0] + [e + 1 for e in ends], ends)]

    def write(self, text, x, y, size, fill, spacing=-0.05):
        """`text` as one shape, starting at x with its baseline at y. `spacing` is in ems."""
        d, k = "", size / 1000
        for char in text:
            glyph = self.index(char)
            for line in self.contours(glyph):
                first = next(i for i, p in enumerate(line) if p[2])
                line = line[first:] + line[:first]
                at = lambda p: f"{n(x + p[0] * k)} {n(y - p[1] * k)}"
                d += "M" + at(line[0])
                bend = None
                for p in line[1:] + line[:1]:
                    if p[2]:
                        d += f"Q{at(bend)} {at(p)}" if bend else "L" + at(p)
                        bend = None
                    else:
                        if bend:
                            d += f"Q{at(bend)} {at(((bend[0] + p[0]) / 2, (bend[1] + p[1]) / 2))}"
                        bend = p
                d += "Z"
            x += self.u16(self.hmtx + 4 * min(glyph, self.metrics - 1)) * k + spacing * size
        return f'<path d="{d}" fill="{fill}"/>'


TYPED, SUGGESTED = Font("SourceCodePro-Semibold.ttf"), Font("SourceCodePro-LightIt.ttf")
STEP = 0.55  # how far each letter moves along, in ems: the font is monospaced


def suggestion(typed, rest, x, y, size, dark):
    """A line in the style of the wordmark: typed text, the cursor, then the suggestion."""
    bar = x + (len(typed) * STEP + 0.04) * size
    return (TYPED.write(typed, x, y, size, "#f7f9fa" if dark else INK)
            + f'<rect x="{n(bar)}" y="{n(y - 0.8 * size)}" width="{n(0.085 * size)}" height="{n(0.98 * size)}" fill="{"#5a92ff" if dark else BLUE}"/>'
            + SUGGESTED.write(rest, bar + 0.17 * size, y, size, "#a3b0bb" if dark else "#5b6670"))


def name(x, y, size, dark):
    """The lab's full name on two lines. y is the first baseline."""
    return (TYPED.write("Work, Intelligence,", x, y, size, "#f7f9fa" if dark else INK)
            + suggestion("and ", "Thought Science", x, y + 1.08 * size, size, dark))


# ---------- Fans ----------

class Picture:
    """An SVG in progress. Each combination of pattern and colours is drawn once and reused."""

    def __init__(self, width, height, base=None):
        self.width, self.height, self.base = width, height, base or height
        self.body, self.drawings = "", {}

    def add(self, *shapes):
        self.body += "".join(shapes)

    def fan(self, pattern, colours, x, y, r, turn=0.0, rim=INK, shade="s"):
        drawing = self.drawings.setdefault((pattern, colours), f"p{len(self.drawings)}")
        self.add(f'<g transform="translate({n(x)} {n(y)}){f" rotate({turn:.2f})" if turn else ""} scale({r / 100:.4g})">',
                 f'<circle r="112" fill="url(#{shade})"/>' if shade else "",
                 f'<use href="#{drawing}"/><circle r="100" fill="none" stroke="{rim}" stroke-width="1.6"/></g>')

    def plain(self, x, y, r):
        """One of the faint fans that stand behind the patterned ones."""
        self.add(f'<use href="#plain" transform="translate({n(x)} {n(y)}) scale({r / 100:.4g})"/>')

    def blank(self, x, y, r):
        """A fan cut from white paper."""
        self.add(f'<use href="#blank" transform="translate({n(x)} {n(y)}) scale({r / 100:.4g})"/>')

    def svg(self, view=None, size=None):
        x, y, w, h = view or (0, 0, self.width, self.height)
        width, height = size or (w, h)
        lines = "".join(f'<circle r="{r}" stroke="{c}"/>' for r, c in ((83, "#3c5474"), (66, "#354b68"), (49, "#2f425c"), (32, "#2a3b52")))
        cuts = "".join(f'<circle r="{r}"/>' for r in (80, 60, 40, 20))
        defs = (fans.night(100)
                + '<radialGradient id="s" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="112"><stop offset=".893" stop-color="#0b1115" stop-opacity=".55"/><stop offset="1" stop-color="#0b1115" stop-opacity="0"/></radialGradient>'
                + '<radialGradient id="soft" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="112"><stop offset=".893" stop-color="#192228" stop-opacity=".3"/><stop offset="1" stop-color="#192228" stop-opacity="0"/></radialGradient>'
                + '<clipPath id="d"><circle r="100"/></clipPath>'
                + f'<g id="plain"><circle r="112" fill="url(#s)"/><circle r="100" fill="{NIGHT}" stroke="#5b7fb4" stroke-width="1.6"/><g fill="none" stroke-width="1.6">{lines}</g></g>'
                + f'<g id="blank"><circle r="112" fill="url(#soft)"/><circle r="100" fill="#fff"/><g fill="none" stroke="#dde3e8" stroke-width="2.4">{cuts}</g></g>')
        for (pattern, colours), drawing in self.drawings.items():
            defs += f'<g id="{drawing}"><g clip-path="url(#d)">{pattern(*colours)}</g></g>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(width)}" height="{n(height)}" viewBox="{n(x)} {n(y)} {n(w)} {n(h)}">'
                f'<defs>{defs}</defs>{self.body}</svg>\n')


def standing(width, base, r, top=0):
    """Where every fan in a wall stands, from the back row to the front: (row, column, x, y)."""
    for row in range(math.ceil((base - top + r) / (r / 2)), -1, -1):
        for col in range(-1, math.ceil(width / (2 * r)) + 2):
            yield row, col, col * 2 * r + (r if row % 2 else 0), base - row * r / 2


class Chooser:
    """Picks patterns and colours for a wall, so that neighbours differ."""

    def __init__(self, seed):
        self.shuffle, self.placed = random.Random(seed), {}

    def pick(self, row, col, patterns, colours):
        side = 1 if row % 2 else -1
        near = [self.placed.get(spot) for spot in (
            (row + 1, col), (row + 1, col + side), (row + 2, col), (row, col - 1),
            (row - 1, col), (row - 1, col + side), (row - 2, col), (row, col + 1))]
        fewest = None
        for _ in range(60):
            choice = (self.shuffle.choice(patterns), self.shuffle.choice(colours))
            clashes = sum((other[0] is choice[0]) + 2 * (other[1][0] == choice[1][0]) for other in near if other)
            if fewest is None or clashes < fewest:
                fewest, self.placed[row, col] = clashes, choice
            if not clashes:
                break
        return self.placed[row, col]


# ---------- Backgrounds and surfaces ----------

def fill(p, colour):
    return f'<rect width="{p.width}" height="{p.height}" fill="{colour}"/>'


def gradient(p, key, stops, kind="linear", **where):
    at = " ".join(f'{k}="{v}"' for k, v in where.items())
    inner = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<defs><{kind}Gradient id="{key}" {at}>{inner}</{kind}Gradient></defs>' + fill(p, f"url(#{key})")


def grain(p, light):
    """The site's paper grain, a little coarser and softer so that it survives the platforms' compression."""
    tint, strength = ("0.78  0 0 0 0 0.86  0 0 0 0 1", "0.3 0 0 0 -0.125") if light else ("0.23  0 0 0 0 0.19  0 0 0 0 0.15", "0.42 0 0 0 -0.168")
    return (f'<filter id="grain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency="0.5" numOctaves="3" seed="7"/>'
            f'<feColorMatrix values="0 0 0 0 {tint}  {strength}"/></filter><rect width="{p.width}" height="{p.height}" filter="url(#grain)"/>')


def waterline(p, art, water=INK):
    """On YouTube, televisions show the whole image but everything else only a strip across the middle.
    The fans stand on the bottom edge of that strip, and are reflected below it."""
    return (f'<defs><clipPath id="above"><rect width="{p.width}" height="{p.base}"/></clipPath>'
            f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".42"/><stop offset=".75" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="sink"><rect y="{p.base}" width="{p.width}" height="{p.height - p.base}" fill="url(#fade)"/></mask>'
            f'<g id="art" clip-path="url(#above)">{art}</g></defs>'
            f'<rect width="{p.width}" height="{p.height}" fill="{water}"/><use href="#art"/>'
            f'<g mask="url(#sink)"><use href="#art" transform="translate(0 {2 * p.base}) scale(1 -1)"/></g>')


def finish(p, words="", light=True):
    if p.base < p.height:
        p.body = waterline(p, p.body, INK if light else "#e6ebf1")
    p.add(grain(p, light), words)
    return p


# (width, height, the line the fans stand on)
SHAPES = {"x": (1500, 500, 500), "bluesky": (1500, 500, 438), "linkedin": (1512, 256, 256), "youtube": (2560, 1440, 932), "posts": (3240, 1920, 1680)}
POST, SPARE = 1080, 240  # width of one post, and the height at top and bottom that only TikTok shows


def words(shape, dark):
    """The name, clear of the profile picture and of whatever each platform crops."""
    if shape != "posts":
        return name(*{
            "x": (230, 184, 62) if dark else (422, 170, 62),
            "bluesky": (230, 184, 62) if dark else (422, 156, 62),
            "linkedin": (400, 112, 44) if dark else (510, 104, 46),
            "youtube": (570, 690, 88) if dark else (852, 612, 80),
        }[shape], dark)
    y, typed, rest = SPARE + 330, "#f7f9fa" if dark else INK, "#a3b0bb" if dark else "#5b6670"
    return (TYPED.write("Work,", 90, y, 128, typed) + TYPED.write("Intelligence,", POST + 90, y, 128, typed)
            + suggestion("and ", "Thought", 2 * POST + 90, y, 128, dark) + SUGGESTED.write("Science", 2 * POST + 90, y + 138, 128, rest))


def fields(y):
    """The name in three text fields, like the typing demo on the home page. For posts that are covered in fans."""
    out = '<filter id="lift" x="-10%" y="-20%" width="120%" height="150%"><feGaussianBlur stdDeviation="18"/></filter>'
    for x in (90, POST + 90, 2 * POST + 90):
        out += f'<rect x="{x}" y="{y + 16}" width="900" height="330" rx="14" fill="#0b1115" fill-opacity=".7" filter="url(#lift)"/><rect x="{x}" y="{y}" width="900" height="330" rx="14" fill="#fff"/>'
    line, left, size = y + 136, 146, 108
    return (out + TYPED.write("Work,", left, line, size, INK) + TYPED.write("Intelligence,", POST + left, line, size, INK)
            + suggestion("and ", "Thought", 2 * POST + left, line, size, False) + SUGGESTED.write("Science", 2 * POST + left, line + 1.08 * size, size, "#5b6670"))


# ---------- The five designs ----------

def header(shape):
    """The website's header: suggestions on the left, full colour on the right, and the name."""
    w, h, base = SHAPES[shape]
    p = Picture(w, h, base)
    r, start, spread, cursor = {"x": (80, 930, 430, (2, 7)), "bluesky": (80, 930, 430, (2, 7)), "linkedin": (52, 925, 440, (2, 10)), "youtube": (100, 1530, 760, (1, 8)), "posts": (150, 200, 2700, (3, 4))}[shape]
    p.add(fill(p, INK))
    for _, _, x, y in standing(w, base, r):
        p.plain(x, y, r)
    p.add(gradient(p, "glow", [(0, BLUE, 0.42), (1, BLUE, 0)], "radial", cx=0.88, cy=0.42 if shape == "youtube" else 0.3, r=0.62),
          gradient(p, "dusk", [(0.12, INK, 0.97), (0.5, INK, 0.62), (0.88, INK, 0)] if shape != "posts" else [(0, INK, 0.97), (0.5, INK, 0.3)], x1=0, x2=0 if shape == "posts" else 1, y1=0, y2=1 if shape == "posts" else 0))
    choose = Chooser(4)
    choose.placed[cursor] = (caret, (PAPER, BLUE, INK))
    for row, col, x, y in standing(w, base, r):
        if (row, col) == cursor:
            p.fan(*choose.placed[cursor], x, y, r)
            continue
        lift = row * r * (2.6 if shape == "posts" else 0.25)
        t = (x - start - lift) / spread + choose.shuffle.uniform(-0.12, 0.12)
        if t > 0 and -r < x < w + r and (shape != "posts" or row < 8):
            p.fan(*choose.pick(row, col, EVERYTHING, FAINT if t < 0.22 else MUTED if t < 0.55 else BRIGHT), x, y, r)
    return finish(p, words(shape, True))


def wall(shape):
    """Fans from edge to edge in full colour, with light moving through them in waves."""
    w, h, _ = SHAPES[shape]
    p = Picture(w, h)
    r, cursor = {"x": (100, (3, 4)), "bluesky": (100, (3, 4)), "linkedin": (64, (2, 7)), "youtube": (120, (9, 5)), "posts": (180, (3, 4))}[shape]
    deep = [(INK, SKY, PAPER), (NAVY, SKY, BRASS), (INK, BLUE, SKY), (NAVY, PAPER, SKY), (INK, PAPER, BLUE)]
    middle = [(BLUE, PAPER, SKY), (BLUE, SKY, PAPER), (BRASS, INK, PAPER), (NAVY, SKY, PAPER)]
    pale = [(PAPER, INK, BLUE), (SKY, INK, PAPER), (PAPER, BLUE, INK), (SKY, BLUE, PAPER)]
    choose = Chooser(11)
    choose.placed[cursor] = (caret, (PAPER, BLUE, INK))
    for row, col, x, y in standing(w, h, r):
        if (row, col) != cursor:
            wave = 0.5 + 0.5 * math.sin(2 * math.pi * (x / (13 * r) + row * 0.085)) + choose.shuffle.uniform(-0.22, 0.22)
            choose.pick(row, col, EVERYTHING, deep if wave < 0.42 else middle if wave < 0.72 else pale)
        p.fan(*choose.placed[row, col], x, y, r)
    p.add(grain(p, True), fields(SPARE + 555) if shape == "posts" else "")
    return p


def peacock(shape):
    """One great fan made of fans, spreading out from the cursor."""
    w, h, base = SHAPES[shape]
    p = Picture(w, h, base)
    cx, first, count = {"x": (880, 74, 10), "bluesky": (880, 74, 10), "linkedin": (860, 52, 10), "youtube": (1280, 118, 11), "posts": (1620, 190, 11)}[shape]
    half = math.pi / count / 2
    growth = 1 + 0.56 * math.sin(half)
    reach = math.hypot(max(cx, w - cx), base) + 60
    rings = math.ceil(math.log(reach / first) / math.log(growth))
    order = [stripes, rays, eye, scales, petals, bands, cubes, arches, arcs, diamonds, steps]
    glow = [((PAPER, INK, BLUE), (PAPER, BLUE, INK)), ((SKY, INK, PAPER), (PAPER, INK, BLUE)), ((BLUE, PAPER, SKY), (SKY, INK, PAPER)), ((BRASS, INK, PAPER), (BRASS, INK, PAPER)),
            ((BLUE, SKY, PAPER), (BLUE, PAPER, SKY)), ((NAVY, SKY, BRASS), (BLUE, PAPER, SKY)), ((INK, SKY, PAPER), (NAVY, PAPER, SKY)), ((NAVY, SKY, BRASS), (NAVY, SKY, BRASS)),
            ((INK, BLUE, SKY), (INK, SKY, PAPER)), ((NAVY, PAPER, SKY), (INK, BLUE, SKY)), (FAINT[1], (INK, BLUE, SKY)), (FAINT[0], FAINT[1])]
    p.add(fill(p, INK))
    for k in range(rings, 0, -1):
        rho = first * growth ** k
        r = rho * math.sin(half) * 1.01
        t = math.log(rho / first) / math.log(reach / first)
        tier = glow[min(int(t * (len(glow) + 0.4)), len(glow) - 1)]
        for i in range(-1, count + 2):
            angle = math.pi + (2 * i + (1 if k % 2 else 0)) * half
            x, y = cx + rho * math.cos(angle), base + rho * math.sin(angle)
            if -1.2 * r < x < w + 1.2 * r and -1.2 * r < y:
                p.fan(order[k % len(order)], tier[i % 2], x, y, r, math.degrees(angle) + 90)
    p.fan(caret, (PAPER, BLUE, INK), cx, base, first * 1.22)
    return finish(p, fields(SPARE + 260) if shape == "posts" else "")


def paper(shape):
    """Daylight: the name in ink on paper, with fans in colour along the bottom and white ones behind."""
    w, h, base = SHAPES[shape]
    p = Picture(w, h, base)
    r, rows, cursor = {"x": (78, 3, (1, 7)), "bluesky": (78, 3, (1, 7)), "linkedin": (46, 2, (1, 13)), "youtube": (84, 3, (1, 10)), "posts": (180, 4, (1, 4))}[shape]
    p.add(fill(p, PAPER))
    top = base - r * (rows / 2 + 2.3)
    for row, _, x, y in standing(w, base, r):
        if row < rows + 5:
            p.blank(x, y, r)
    p.add(gradient(p, "mist", [(0, PAPER, 1), (max(0, top / h), PAPER, 1), (max(0, (base - r * (rows / 2 + 0.6)) / h), PAPER, 0)], x1=0, x2=0, y1=0, y2=1))
    choose = Chooser(6)
    choose.placed[cursor] = (caret, (BLUE, PAPER, SKY))
    for row, col, x, y in standing(w, base, r):
        if row >= rows or not -r <= x <= w + r:
            continue
        if (row, col) != cursor:
            if row == rows - 1 and choose.shuffle.random() < 0.55:
                p.blank(x, y, r)
                continue
            choose.pick(row, col, EVERYTHING, BRIGHT + MUTED[:2])
        p.fan(*choose.placed[row, col], x, y, r, shade="soft")
    return finish(p, words(shape, False), light=False)


def skyline(shape):
    """A few enormous fans, standing on the line like a skyline at night."""
    w, h, base = SHAPES[shape]
    p = Picture(w, h, base)
    unit = {"x": 1, "bluesky": 0.82, "linkedin": 0.54, "youtube": 0.92, "posts": 2.1}[shape]
    middle = {"x": 930, "bluesky": 930, "linkedin": 900, "youtube": 1330, "posts": 1620}[shape]
    p.add(fill(p, INK))
    for _, _, x, y in standing(w, base, 80 * unit):
        p.plain(x, y, 80 * unit)
    p.add(gradient(p, "glow", [(0, BLUE, 0.5), (1, BLUE, 0)], "radial", cx=0.6, cy=0.6 if shape == "youtube" else 0.9, r=0.6), fill(p, "rgba(25,34,40,.35)"))
    # (x from the middle, radius, pattern, colours), from the back to the front
    crowd = [
        (-830, 250, arcs, (NAVY, "#4a6da3", SKY)), (900, 300, arcs, (NAVY, "#4a6da3", SKY)), (60, 420, rays, (NAVY, BLUE, SKY)), (-440, 290, bands, (INK, BLUE, SKY)), (560, 330, stripes, (INK, SKY, BRASS)),
        (-690, 170, scales, (INK, "#4a6da3", SKY)), (-230, 230, arches, (BLUE, PAPER, SKY)), (330, 250, petals, (SKY, INK, PAPER)), (770, 200, cubes, (BLUE, PAPER, SKY)),
        (-470, 150, eye, (PAPER, INK, BLUE)), (90, 190, steps, (BRASS, INK, PAPER)), (560, 150, eye, (PAPER, BLUE, INK)),
        (-90, 120, caret, (PAPER, BLUE, INK)), (-330, 100, rays, (BRASS, INK, PAPER)), (280, 110, scales, (INK, SKY, PAPER)), (690, 90, bands, (NAVY, SKY, BRASS)), (-600, 84, diamonds, (SKY, INK, PAPER)), (430, 70, stripes, (BLUE, PAPER, SKY)),
    ]
    for x, r, pattern, colours in crowd:
        p.fan(pattern, colours, middle + x * unit, base, r * unit)
    return finish(p, words(shape, True) if shape == "posts" else "")


DESIGNS = {"header": header, "wall": wall, "peacock": peacock, "paper": paper, "skyline": skyline}


# ---------- Profile pictures ----------
# Most platforms crop these to a circle, so the corners are only seen on LinkedIn.

def artwork(name):
    """The designer's artwork, untouched, without its outer <svg>."""
    with open(os.path.join(ROOT, "logo", "svg", "positive", name + ".svg"), encoding="utf-8") as f:
        return re.search(r"</title>(.*)</svg>", f.read(), re.S)[1]


def picture_logo():
    """The logo in its ring: the designer's own version for social media."""
    p = Picture(800, 800)
    p.add(fill(p, WHITE), f'<g transform="scale(6.25)">{artwork("avatar")}</g>')
    return p


def picture_fans():
    """The logo standing over a bank of fans."""
    p = Picture(800, 800)
    p.add(fill(p, WHITE))
    choose = Chooser(8)
    for row, col, x, y in standing(800, 830, 100):
        if row < 5:
            p.fan(*choose.pick(row, col, [arches, rays, eye, petals, bands, cubes, steps, stripes], BRIGHT + MUTED[:2]), x, y, 100, shade="soft")
    mark = re.search(r"<g .*</g>", artwork("icon"), re.S)[0]
    p.add(f'<g transform="translate(400 312) scale(22) translate(-16 -16)">{mark}</g>')
    return p


def picture_closeup():
    """The fans seen from close up, with the cursor in the middle."""
    p = Picture(800, 800)
    r, middle = 290, 560
    around = {
        (4, 0): (stripes, (NAVY, SKY, BRASS)), (4, -1): (scales, (INK, SKY, PAPER)), (4, 1): (scales, (INK, SKY, PAPER)),
        (3, -1): (arcs, (BLUE, SKY, PAPER)), (3, 0): (cubes, (SKY, INK, PAPER)),
        (2, 0): (petals, (NAVY, SKY, BRASS)), (2, -1): (rays, (INK, SKY, PAPER)), (2, 1): (rays, (INK, SKY, PAPER)),
        (1, -1): (rays, (BLUE, SKY, PAPER)), (1, 0): (arches, (BRASS, INK, PAPER)),
        (0, 0): (caret, (PAPER, BLUE, INK)), (0, -1): (bands, (INK, BLUE, SKY)), (0, 1): (bands, (INK, BLUE, SKY)),
        (-1, -1): (scales, (NAVY, SKY, PAPER)), (-1, 0): (eye, (SKY, INK, PAPER)),
        (-2, 0): (diamonds, (BLUE, PAPER, INK)), (-2, -1): (stripes, (INK, SKY, BRASS)), (-2, 1): (stripes, (INK, SKY, BRASS)),
        (-3, -1): (steps, (INK, SKY, PAPER)), (-3, 0): (steps, (INK, SKY, PAPER)),
    }
    p.add(fill(p, INK))
    for (row, col), (pattern, colours) in around.items():
        p.fan(pattern, colours, 400 + (2 * col + row % 2) * r, middle - row * r / 2, r)
    return p


def picture_medallion():
    """A full circle of fans around the cursor."""
    p = Picture(800, 800)
    p.add(fill(p, INK))
    count, first = 9, 150
    half = math.pi / count
    rings = [(petals, (BLUE, PAPER, SKY), (SKY, INK, PAPER)), (arches, (PAPER, INK, BLUE), (BRASS, INK, PAPER)), (rays, (NAVY, SKY, BRASS), (BLUE, PAPER, SKY)), (scales, (INK, SKY, PAPER), (INK, SKY, PAPER)), (arcs, (NAVY, "#4a6da3", SKY), (NAVY, "#4a6da3", SKY))]
    for k in range(len(rings) - 1, -1, -1):
        rho = first * 1.36 ** k
        pattern, one, two = rings[k]
        for i in range(count):
            angle = -math.pi / 2 + (2 * i + k % 2) * half
            p.fan(pattern, one if i % 3 else two, 400 + rho * math.cos(angle), 400 + rho * math.sin(angle), rho * math.sin(half) * 1.03, math.degrees(angle) + 90)
    p.add(f'<g transform="translate(400 400)"><circle r="168" fill="url(#s)"/><circle r="150" fill="{PAPER}" stroke="{INK}" stroke-width="3"/><rect x="-11" y="-88" width="22" height="176" fill="{BLUE}"/></g>')
    return p


PICTURES = {"logo": picture_logo, "fans": picture_fans, "closeup": picture_closeup, "medallion": picture_medallion}


# ---------- Files to upload ----------

# name: (drawing, the part of it to use, width, height, largest file allowed)
UPLOADS = {
    "x-banner": ("x", None, 1500, 500, 2_000_000),
    "bluesky-banner": ("bluesky", None, 1998, 666, 1_000_000),
    "linkedin-cover": ("linkedin", None, 3024, 512, 3_000_000),
    "youtube-banner": ("youtube", None, 2560, 1440, 6_000_000),
    **{f"instagram-{i + 1}": ("posts", (i * POST, SPARE, POST, 1440), POST, 1440, 8_000_000) for i in range(3)},
    **{f"tiktok-{i + 1}": ("posts", (i * POST, 0, POST, 1920), POST, 1920, 8_000_000) for i in range(3)},
}
EDGE = "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"


def pixels(svg, width, height, png, scratch):
    page = os.path.join(scratch, "page.svg")
    with open(page, "w", encoding="utf-8") as f:
        f.write(svg)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", f"--user-data-dir={scratch}/profile", "--force-device-scale-factor=1",
                    f"--window-size={width},{height}", f"--screenshot={png}", "file://" + page], check=True, capture_output=True)
    with open(png, "rb") as f:
        size = struct.unpack(">II", f.read(24)[16:])
    if size != (width, height):
        raise SystemExit(f"{os.path.basename(png)} came out at {size}, not {(width, height)}")


def export():
    with tempfile.TemporaryDirectory() as scratch:
        os.makedirs(os.path.join(READY, "pictures"), exist_ok=True)
        for option, draw in PICTURES.items():
            pixels(draw().svg(), 800, 800, os.path.join(READY, "pictures", option + ".png"), scratch)
        for design, draw in DESIGNS.items():
            os.makedirs(os.path.join(READY, design), exist_ok=True)
            for upload, (shape, view, width, height, limit) in UPLOADS.items():
                png, jpg = os.path.join(scratch, "page.png"), os.path.join(READY, design, upload + ".jpg")
                pixels(draw(shape).svg(view, (width, height)), width, height, png, scratch)
                for quality in range(95, 60, -5):  # the best quality that the platform's limit allows
                    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", str(quality), png, "--out", jpg], check=True, capture_output=True)
                    if os.path.getsize(jpg) < limit * 0.95:
                        break
                print(f"{design}/{upload}.jpg  {width} x {height}  {os.path.getsize(jpg) / 1000:.0f} KB  quality {quality}")


if __name__ == "__main__":
    shutil.rmtree(ART, ignore_errors=True)
    os.makedirs(ART)
    drawings = {f"{design}-{shape}": draw(shape) for design, draw in DESIGNS.items() for shape in SHAPES}
    drawings.update({f"picture-{option}": draw() for option, draw in PICTURES.items()})
    for file, drawing in drawings.items():
        with open(os.path.join(ART, file + ".svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(drawing.svg())
    print(f"Drew {len(drawings)} pictures in {os.path.relpath(ART)}")
    if "--export" in sys.argv:
        export()
