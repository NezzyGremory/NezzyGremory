"""Builds every animated pixel-art SVG used by the profile README.

Run from the repo root:  python assets/src/build.py   (needs Pillow)

Text is drawn with a 5x7 bitmap font as rectangles, because SVGs shown
through <img> on GitHub cannot load web fonts. The spinning NEZZY title is
rendered here as voxel cubes, frame by frame, into a pixel-art sprite sheet
that the SVG steps through with CSS. Every animation stops for visitors who
ask their system for reduced motion.
"""
import base64
import io
import json
import math
import os
import random
import re
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # assets/
SRC = os.path.join(ROOT, "src")

# Palette: green core, stone neutrals, one yellow accent.
GREEN = "#3c8527"
GREEN_HI = "#6cc349"
GREEN_LO = "#255219"
XP = "#7fd858"
XP_HI = "#b8f28c"
YELLOW = "#f2d94e"
YELLOW_SH = "#3d3610"
WHITE = "#ffffff"
SHADOW = "#3f3f3f"
BLACK = "#000000"
STONE = ["#2b2f29", "#30352d", "#272b25", "#363c32", "#2e332b"]
PANEL = "#c6c6c6"
PANEL_HI = "#ffffff"
PANEL_LO = "#555555"
SLOT = "#2f2f2f"
SLOT_LO = "#161616"
SLOT_HI = "#8b8b8b"
INK = "#2a2a2a"

REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
BOX = "transform-box:fill-box;"

FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["###", ".#.", ".#.", ".#.", ".#.", ".#.", "###"],
    "J": ["..###", "...#.", "...#.", "...#.", "#..#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
    ".": [".", ".", ".", ".", ".", ".", "#"],
    ",": ["..", "..", "..", "..", "..", ".#", "#."],
    "!": ["#", "#", "#", "#", "#", ".", "#"],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    ":": [".", ".", "#", ".", ".", "#", "."],
    "-": ["....", "....", "....", "####", "....", "....", "...."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "'": ["#", "#", ".", ".", ".", ".", "."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "(": ["..#", ".#.", "#..", "#..", "#..", ".#.", "..#"],
    ")": ["#..", ".#.", "..#", "..#", "..#", ".#.", "#.."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    ">": ["#...", ".#..", "..#.", "...#", "..#.", ".#..", "#..."],
    "<": ["...#", "..#.", ".#..", "#...", ".#..", "..#.", "...#"],
    "|": [".", ".", ".", "#", ".", ".", "."],  # drawn as a centred dot separator
}


def text_width(s, scale):
    return sum((len(FONT[c][0]) + 1) * scale for c in s) - scale


def glyph_rects(c, x, y, scale):
    d = []
    for r, row in enumerate(FONT[c]):
        col = 0
        while col < len(row):
            if row[col] == "#":
                start = col
                while col < len(row) and row[col] == "#":
                    col += 1
                d.append(f"M{x + start * scale} {y + r * scale}h{(col - start) * scale}v{scale}h{-(col - start) * scale}z")
            else:
                col += 1
    return "".join(d)


def text_rects(s, x, y, scale):
    d, cx = [], x
    for c in s:
        d.append(glyph_rects(c, cx, y, scale))
        cx += (len(FONT[c][0]) + 1) * scale
    return "".join(d)


def _start(s, x, scale, anchor):
    w = text_width(s, scale)
    return x - w // 2 if anchor == "middle" else x - w if anchor == "end" else x


def text(s, x, y, scale, fill, shadow=None, anchor="start"):
    s = s.upper()
    x = _start(s, x, scale, anchor)
    out = ""
    if shadow:
        out += f'<path fill="{shadow}" d="{text_rects(s, x + scale, y + scale, scale)}"/>'
    return out + f'<path fill="{fill}" d="{text_rects(s, x, y, scale)}"/>'


def chars(s, x, y, scale, fill, shadow=None, anchor="start", cls="", delay=0.0, step=0.1):
    """Text with one group per character, so each letter can animate on its own."""
    s = s.upper()
    cx = _start(s, x, scale, anchor)
    out = ""
    for i, c in enumerate(s):
        if c != " ":
            g = ""
            if shadow:
                g += f'<path fill="{shadow}" d="{glyph_rects(c, cx + scale, y + scale, scale)}"/>'
            g += f'<path fill="{fill}" d="{glyph_rects(c, cx, y, scale)}"/>'
            out += f'<g class="{cls}" style="animation-delay:{delay + i * step:.2f}s">{g}</g>'
        cx += (len(FONT[c][0]) + 1) * scale
    return out


def svg(w, h, body, label, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{escape(label, {chr(34): "&quot;"})}">'
            f'<title>{escape(label)}</title><style>{style}{REDUCED}</style>{body}</svg>')


def stone_pattern(pid, px=8, size=64, seed=1, colors=STONE):
    rnd = random.Random(seed)
    cells = "".join(
        f'<rect x="{x}" y="{y}" width="{px}" height="{px}" fill="{rnd.choice(colors)}"/>'
        for y in range(0, size, px) for x in range(0, size, px))
    return f'<pattern id="{pid}" width="{size}" height="{size}" patternUnits="userSpaceOnUse">{cells}</pattern>'


def grass_edge(y, w, px=6, seed=3):
    """The repeated motif: a strip of grass with a ragged pixel lip whose tufts sway."""
    rnd = random.Random(seed)
    out = f'<rect x="0" y="{y}" width="{w}" height="{px * 2}" fill="{GREEN}"/>'
    out += f'<rect x="0" y="{y}" width="{w}" height="{px}" fill="{GREEN_HI}"/>'
    for x in range(0, w, px):
        r = rnd.random()
        if r < 0.35:
            out += f'<rect x="{x}" y="{y + px * 2}" width="{px}" height="{px}" fill="{GREEN}"/>'
        elif r < 0.5:
            out += f'<rect x="{x}" y="{y + px}" width="{px}" height="{px}" fill="{GREEN_LO}"/>'
        elif r < 0.58:
            out += f'<rect class="tuft" x="{x}" y="{y - px}" width="{px}" height="{px}" fill="{GREEN_HI}" ' \
                   f'style="animation-delay:-{rnd.random() * 2:.2f}s"/>'
    return out


GRASS_CSS = ".tuft{animation:tuft 2s steps(1) infinite}@keyframes tuft{50%{transform:translateX(6px)}}"


def save(name, content):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"wrote {name}  ({len(content) // 1024} KB)")


# ---------------------------------------------------------------- voxel renderer
def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render_spin(word="NEZZY", frames=48, depth=2, gap=2, unit=5):
    """Renders the word as voxel blocks, each letter spinning in turn, into a sprite sheet."""
    vox = []  # (letter, x, y, z)
    centers, cx = [], 0
    for li, c in enumerate(word):
        g = FONT[c]
        w = len(g[0])
        centers.append(cx + w / 2)
        for r, row in enumerate(g):
            for col, ch in enumerate(row):
                if ch == "#":
                    for k in range(depth):
                        vox.append((li, cx + col, 6 - r, k))
        cx += w + gap
    total_w = cx - gap
    occupied = {(x, y, z) for _, x, y, z in vox}
    rnd = random.Random(11)
    front_tint = {(x, y): rnd.choice([GREEN, "#448f2d", "#357823"]) for _, x, y, _ in vox}

    dirs = {(1, 0, 0): "side", (-1, 0, 0): "side", (0, 1, 0): "top", (0, -1, 0): "bottom",
            (0, 0, 1): "back", (0, 0, -1): "front"}

    def quad(x, y, z, n):
        ax = [i for i in range(3) if n[i] != 0][0]
        o = [x, y, z]
        if n[ax] > 0:
            o[ax] += 1
        u, v = [i for i in range(3) if i != ax]
        pts = []
        for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
            p = list(o)
            p[u] += du
            p[v] += dv
            pts.append(p)
        return pts

    faces = []  # (letter, corners, normal, kind, tint)
    for li, x, y, z in vox:
        for n, kind in dirs.items():
            if (x + n[0], y + n[1], z + n[2]) not in occupied:
                tint = front_tint[(x, y)] if kind in ("front", "back") else \
                    {"top": GREEN_HI, "bottom": "#1a3a12", "side": "#2f6b22"}[kind]
                faces.append((li, quad(x, y, z, n), n, kind, tint))

    D, F = 46.0, 46.0 * unit
    light = (-0.45, 0.75, -0.5)
    ln = math.sqrt(sum(c * c for c in light))
    light = tuple(c / ln for c in light)
    pitch = -0.28
    CW, CH = 320, 120
    imgs = []
    for f in range(frames):
        t = f / frames
        sway = 0.30 * math.sin(2 * math.pi * t)
        spins = []
        for li in range(len(word)):
            u = (t - (0.06 + li * 0.11)) / 0.45
            u = min(max(u, 0.0), 1.0)
            spins.append(2 * math.pi * (1 - math.cos(math.pi * u)) / 2)

        def tf(p, li, is_vec=False):
            x, y, z = p
            if not is_vec:
                x -= total_w / 2
                y -= 3.5
                z -= depth / 2
                lx = centers[li] - total_w / 2
            else:
                lx = 0
            a = spins[li]
            x, z = lx + (x - lx) * math.cos(a) + z * math.sin(a), -(x - lx) * math.sin(a) + z * math.cos(a)
            x, z = x * math.cos(sway) + z * math.sin(sway), -x * math.sin(sway) + z * math.cos(sway)
            y, z = y * math.cos(pitch) - z * math.sin(pitch), y * math.sin(pitch) + z * math.cos(pitch)
            return x, y, z

        drawn = []
        for li, pts, n, kind, tint in faces:
            tp = [tf(p, li) for p in pts]
            tn = tf(n, li, is_vec=True)
            c = [sum(p[i] for p in tp) / 4 for i in range(3)]
            if tn[0] * c[0] + tn[1] * c[1] + tn[2] * (c[2] + D) >= 0:
                continue
            lam = max(0.0, sum(tn[i] * light[i] for i in range(3)))
            b = min((0.62, 0.8, 1.0), key=lambda v: abs(v - (0.55 + 0.45 * lam)))
            col = tuple(min(255, int(ch * b)) for ch in hex_rgb(tint))
            scr = [(CW / 2 + p[0] * F / (p[2] + D), CH / 2 - p[1] * F / (p[2] + D)) for p in tp]
            dist = c[0] ** 2 + c[1] ** 2 + (c[2] + D) ** 2
            drawn.append((dist, scr, col))
        im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        for _, scr, col in sorted(drawn, key=lambda d: -d[0]):
            dr.polygon([(round(x), round(y)) for x, y in scr], fill=col + (255,))
        # 1px black outline around the silhouette, the pixel-art way
        a = im.getchannel("A").load()
        px = im.load()
        edge = [(x, y) for y in range(CH) for x in range(CW) if a[x, y] == 0 and any(
            0 <= x + dx < CW and 0 <= y + dy < CH and a[x + dx, y + dy] > 0
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        for x, y in edge:
            px[x, y] = (0, 0, 0, 255)
        imgs.append(im)

    box = None
    for im in imgs:
        b = im.getbbox()
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    imgs = [im.crop(box) for im in imgs]
    fw, fh = imgs[0].size
    sheet = Image.new("RGBA", (fw, fh * frames), (0, 0, 0, 0))
    for i, im in enumerate(imgs):
        sheet.paste(im, (0, i * fh))
    sheet = sheet.quantize(colors=64, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    buf = io.BytesIO()
    sheet.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode(), fw, fh


# ---------------------------------------------------------------- title screen
def title_screen():
    W, H = 1200, 400
    frames, scale, period = 48, 4, 4.8
    data, fw, fh = render_spin(frames=frames)
    dw, dh = fw * scale, fh * scale
    x0, y0 = (W - dw) // 2, 34

    body = f'<defs>{stone_pattern("bg", seed=7)}' \
           f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".55"/>' \
           f'<stop offset=".5" stop-color="#000" stop-opacity=".15"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></linearGradient>' \
           f'<clipPath id="win"><rect x="{x0}" y="{y0}" width="{dw}" height="{dh}"/></clipPath></defs>' \
           f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#fade)"/>'

    # XP orbs drifting up behind everything
    rnd = random.Random(4)
    for i in range(18):
        x = rnd.randrange(16, W - 16, 8)
        s = rnd.choice((8, 8, 12))
        col = rnd.choice((XP, XP, XP_HI, YELLOW))
        dur = rnd.uniform(5, 9)
        body += f'<rect class="orb" x="{x}" y="{H - 10}" width="{s}" height="{s}" fill="{col}" ' \
                f'style="animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s"/>'

    # ground shadow that breathes with the sway
    body += f'<rect class="shade" x="{x0 + 40}" y="{y0 + dh - 6}" width="{dw - 80}" height="12" fill="#000" opacity=".35"/>'
    body += f'<g clip-path="url(#win)"><image class="spin" x="{x0}" y="{y0}" width="{dw}" height="{dh * frames}" ' \
            f'preserveAspectRatio="none" style="image-rendering:crisp-edges;image-rendering:pixelated" ' \
            f'href="data:image/png;base64,{data}"/></g>'

    sx, sy = x0 + dw - 10, y0 + dh - 46
    body += f'<g transform="translate({sx} {sy}) rotate(-14)"><g class="splash">' \
            + text("ALSO MODS GAMES!", 0, 0, 3, YELLOW, YELLOW_SH, "middle") + '</g></g>'

    line1 = "DEVELOPER | RESEARCHER | MODDER"
    body += chars(line1, W // 2, 280, 4, WHITE, SHADOW, "middle", "type", 0.4, 0.045)
    body += chars("AI  |  DATA  |  IOT  |  GAME DEV", W // 2, 322, 3, "#d4d4d4", SHADOW, "middle", "wave", 2.0, 0.08)
    cursor_x = W // 2 + text_width(line1, 4) // 2 + 10
    body += f'<rect class="cursor" x="{cursor_x}" y="280" width="12" height="28" fill="{XP}"/>'
    body += text("NEZZY EDITION", 24, H - 32, 2, "#bdbdbd", SHADOW)
    body += text("GITHUB.COM/NEZZYGREMORY", W - 24, H - 32, 2, "#bdbdbd", SHADOW, "end")

    style = (f".spin{{animation:spin {period}s steps({frames}) infinite}}"
             f"@keyframes spin{{to{{transform:translateY(-{dh * frames}px)}}}}"
             f".shade{{{BOX}transform-origin:center;animation:shade {period / 2}s steps(6) infinite alternate}}"
             "@keyframes shade{to{transform:scaleX(.82)}}"
             f".splash{{{BOX}transform-origin:center;animation:pulse .8s steps(4) infinite}}"
             "@keyframes pulse{50%{transform:scale(1.1)}}"
             ".orb{animation:rise 7s steps(40) infinite}"
             "@keyframes rise{0%{transform:translateY(0);opacity:0}10%{opacity:1}85%{opacity:1}"
             "100%{transform:translateY(-400px);opacity:0}}"
             ".type{animation:type .01s steps(1) backwards}@keyframes type{from{opacity:0}}"
             ".cursor{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
             ".wave{animation:wave 3s steps(1) infinite}"
             "@keyframes wave{0%,30%,100%{transform:translateY(0)}8%,22%{transform:translateY(-3px)}15%{transform:translateY(-6px)}}")
    save("title.svg", svg(W, H, body, "NEZZY: developer, researcher, modder", style))


# ---------------------------------------------------------------- menu buttons
def button(name, label, w=600, accent=False, delay=0.0):
    h, u = 60, 3
    face, hi, lo = (GREEN, GREEN_HI, GREEN_LO) if accent else ("#727272", "#a9a9a9", "#4c4c4c")
    body = f'<defs><clipPath id="face"><rect x="{u}" y="{u}" width="{w - 2 * u}" height="{h - 2 * u}"/></clipPath></defs>' \
           f'<rect width="{w}" height="{h}" fill="{BLACK}"/>' \
           f'<rect x="{u}" y="{u}" width="{w - 2 * u}" height="{h - 2 * u}" fill="{face}"/>' \
           f'<rect x="{u}" y="{u}" width="{w - 2 * u}" height="{u}" fill="{hi}"/>' \
           f'<rect x="{u}" y="{u}" width="{u}" height="{h - 2 * u}" fill="{hi}"/>' \
           f'<rect x="{u}" y="{h - 3 * u}" width="{w - 2 * u}" height="{2 * u}" fill="{lo}"/>' \
           f'<rect x="{w - 2 * u}" y="{u}" width="{u}" height="{h - 2 * u}" fill="{lo}"/>'
    # shine that sweeps across the face now and then
    body += f'<g clip-path="url(#face)"><g class="shine" style="animation-delay:{delay:.2f}s">' \
            f'<rect x="-60" y="0" width="18" height="{h}" fill="#fff" opacity=".22"/>' \
            f'<rect x="-36" y="0" width="6" height="{h}" fill="#fff" opacity=".22"/></g></g>'
    if accent:
        body += f'<rect class="glow" x="0" y="0" width="{w}" height="{h}" fill="none" stroke="{WHITE}" stroke-width="{u * 2}"/>'
        body += f'<g class="nudge">{text(">", 34, (h - 7 * u) // 2 - 1, u, WHITE, "#1e1e1e")}</g>'
        body += f'<g class="nudge r">{text("<", w - 34, (h - 7 * u) // 2 - 1, u, WHITE, "#1e1e1e", "end")}</g>'
    body += text(label, w // 2, (h - 7 * u) // 2 - 1, u, WHITE, "#1e1e1e" if accent else SHADOW, "middle")
    style = (f".shine{{animation:shine 4s steps(28) infinite}}"
             f"@keyframes shine{{0%{{transform:translateX(0)}}45%,100%{{transform:translateX({w + 120}px)}}}}"
             ".nudge{animation:nudge .9s steps(1) infinite}.nudge.r{animation-name:nudgeR}"
             "@keyframes nudge{50%{transform:translateX(6px)}}@keyframes nudgeR{50%{transform:translateX(-6px)}}"
             ".glow{animation:glow 1.8s steps(1) infinite}@keyframes glow{50%{stroke:#b8f28c}}")
    save(f"btn-{name}.svg", svg(w, h, body, label, style))


# ---------------------------------------------------------------- section header
def header(name, label):
    W, H = 1200, 96
    body = f'<defs>{stone_pattern("bg", seed=len(label))}</defs><rect width="{W}" height="{H}" fill="url(#bg)"/>' \
           f'<rect width="{W}" height="{H}" fill="#000" opacity=".35"/>'
    body += chars(label, W // 2, 22, 5, WHITE, SHADOW, "middle", "wave", 0, 0.12)
    body += grass_edge(H - 18, W, seed=len(label) * 7)
    style = (".wave{animation:wave 3s steps(1) infinite}"
             "@keyframes wave{0%,30%,100%{transform:translateY(0)}8%,22%{transform:translateY(-5px)}15%{transform:translateY(-10px)}}"
             + GRASS_CSS)
    save(f"h-{name}.svg", svg(W, H, body, label, style))


# ---------------------------------------------------------------- levels (XP bars)
def levels(rows):
    W = 1200
    top, gap = 40, 76
    H = top + gap * len(rows) + 50
    biggest = max(n for _, n in rows)
    body = f'<rect width="{W}" height="{H}" fill="{BLACK}"/><rect x="4" y="4" width="{W - 8}" height="{H - 8}" fill="#1c201a"/>'
    defs = ""
    bx, bw, bh, seg = 470, 560, 24, 20
    for i, (label, n) in enumerate(rows):
        y = top + i * gap
        fill = round((bw - 6) * n / biggest)
        defs += f'<clipPath id="f{i}"><rect x="{bx + 3}" y="{y + 3}" width="{fill}" height="{bh - 6}"/></clipPath>'
        body += text(label, 40, y + 2, 3, WHITE, SHADOW)
        body += f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" fill="{BLACK}"/>' \
                f'<rect x="{bx + 3}" y="{y + 3}" width="{bw - 6}" height="{bh - 6}" fill="#2c2c2c"/>'
        d = 0.3 + i * 0.18
        body += f'<g class="grow" style="animation-delay:{d:.2f}s">' \
                f'<rect x="{bx + 3}" y="{y + 3}" width="{fill}" height="{bh - 6}" fill="{XP}"/>' \
                f'<rect x="{bx + 3}" y="{y + 3}" width="{fill}" height="3" fill="{XP_HI}"/></g>'
        body += f'<g clip-path="url(#f{i})"><rect class="glint" x="{bx - 20}" y="{y + 3}" width="14" height="{bh - 6}" ' \
                f'fill="#fff" opacity=".45" style="--d:{fill + 30}px;animation-delay:{d + 1.6:.2f}s"/></g>'
        step = (bw - 6) / seg
        for s in range(1, seg):
            body += f'<rect x="{round(bx + 3 + s * step)}" y="{y + 3}" width="3" height="{bh - 6}" fill="{BLACK}" opacity=".55"/>'
        lv = f"LV {n}"
        lx = bx + bw + 26
        g = "".join(text(lv, lx + dx, y + 2 + dy, 3, BLACK) for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)))
        body += f'<g class="pop" style="animation-delay:{d + 1.3:.2f}s">{g}{text(lv, lx, y + 2, 3, XP)}</g>'
    body += text("LV = PUBLIC REPOS I HAVE BUILT IN THAT FIELD", W // 2, H - 34, 2, "#bdbdbd", None, "middle")
    style = (f".grow{{{BOX}transform-origin:0 50%;animation:grow 1.4s steps(20) backwards}}"
             "@keyframes grow{from{transform:scaleX(0)}}"
             ".glint{animation:glint 3.2s steps(24) infinite}"
             "@keyframes glint{0%{transform:translateX(0)}50%,100%{transform:translateX(var(--d))}}"
             f".pop{{{BOX}transform-origin:center;animation:pop .45s steps(5) backwards}}"
             "@keyframes pop{0%{transform:scale(0)}70%{transform:scale(1.35)}100%{transform:scale(1)}}")
    save("levels.svg", svg(W, H, f"<defs>{defs}</defs>" + body,
                           "Fields: " + ", ".join(f"{l} level {n}" for l, n in rows), style))


# ---------------------------------------------------------------- inventory
def lum(hex_):
    def ch(v):
        v = int(v, 16) / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    h = hex_.lstrip("#")
    return 0.2126 * ch(h[0:2]) + 0.7152 * ch(h[2:4]) + 0.0722 * ch(h[4:6])


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def icon_color(hex_):
    c = "#" + hex_
    return c if contrast(c, SLOT) >= 3 else WHITE


def inventory(groups):
    colors = json.load(open(os.path.join(SRC, "icon-colors.json"), encoding="utf-8"))
    cols, cw, ch_, slot, pad = 9, 124, 116, 72, 32
    W = pad * 2 + cols * cw
    y = 70
    body, names, spots = "", [], []
    rnd = random.Random(9)
    for gname, items in groups:
        body += text(gname, pad, y, 2, INK)
        y += 26
        for i, (slug, label) in enumerate(items):
            if i and i % cols == 0:
                y += ch_
            x = pad + (i % cols) * cw + (cw - slot) // 2
            spots.append((x, y))
            body += f'<rect x="{x}" y="{y}" width="{slot}" height="{slot}" fill="{SLOT}"/>' \
                    f'<rect x="{x}" y="{y}" width="{slot}" height="3" fill="{SLOT_LO}"/>' \
                    f'<rect x="{x}" y="{y}" width="3" height="{slot}" fill="{SLOT_LO}"/>' \
                    f'<rect x="{x}" y="{y + slot - 3}" width="{slot}" height="3" fill="{SLOT_HI}"/>' \
                    f'<rect x="{x + slot - 3}" y="{y}" width="3" height="{slot}" fill="{SLOT_HI}"/>'
            raw = open(os.path.join(SRC, "icons", slug + ".svg"), encoding="utf-8").read()
            path = re.search(r'<path d="([^"]+)"', raw).group(1)
            body += f'<g class="bob" style="animation-delay:-{rnd.uniform(0, 1.6):.2f}s">' \
                    f'<path transform="translate({x + 16} {y + 16}) scale({40 / 24:.4f})" fill="{icon_color(colors[slug])}" ' \
                    f'shape-rendering="geometricPrecision" d="{path}"/></g>'
            body += text(label, x + slot // 2, y + slot + 10, 2, INK, None, "middle")
            names.append(label.title())
        y += ch_ + 18
    H = y + 6
    # hotbar-style selector that hops from slot to slot
    x0, y0 = spots[0]
    sel = f'<rect class="sel" x="{x0 - 5}" y="{y0 - 5}" width="{slot + 10}" height="{slot + 10}" fill="none" ' \
          f'stroke="{WHITE}" stroke-width="5"/>'
    n = len(spots)
    frames = "".join(f"{i * 100 / n:.3f}%{{transform:translate({x - x0}px,{yy - y0}px)}}" for i, (x, yy) in enumerate(spots))
    frame = f'<rect width="{W}" height="{H}" fill="{BLACK}"/>' \
            f'<rect x="4" y="4" width="{W - 8}" height="{H - 8}" fill="{PANEL}"/>' \
            f'<rect x="4" y="4" width="{W - 8}" height="6" fill="{PANEL_HI}"/>' \
            f'<rect x="4" y="4" width="6" height="{H - 8}" fill="{PANEL_HI}"/>' \
            f'<rect x="4" y="{H - 10}" width="{W - 8}" height="6" fill="{PANEL_LO}"/>' \
            f'<rect x="{W - 10}" y="4" width="6" height="{H - 8}" fill="{PANEL_LO}"/>'
    frame += text("INVENTORY", pad, 30, 3, INK)
    style = (f".sel{{animation:sel {n * 0.6:.1f}s steps(1) infinite}}@keyframes sel{{{frames}}}"
             ".bob{animation:bob 1.6s steps(2) infinite}@keyframes bob{50%{transform:translateY(-4px)}}")
    save("inventory.svg", svg(W, H, frame + body + sel, "Tech stack: " + ", ".join(names), style))


# ---------------------------------------------------------------- achievement toasts
ICONS = {  # 8x8, g=green G=light green d=dark green y=yellow w=white k=grey .=empty
    "book":   ["dddddd..", "dGGGGwd.", "dGggGwd.", "dGGGGwd.", "dGggGwd.", "dGGGGwd.", "ddddddd.", ".wwwwww."],
    "heart":  ["........", ".yy..yy.", "yyyyyyyy", "yyyyyyyy", ".yyyyyy.", "..yyyy..", "...yy...", "........"],
    "gear":   ["...kk...", ".k.kk.k.", "..kkkk..", "kkk..kkk", "kkk..kkk", "..kkkk..", ".k.kk.k.", "...kk..."],
    "bin":    ["..kkkk..", "kkkkkkkk", ".gGgGgG.", ".gGgGgG.", ".gGgGgG.", ".gGgGgG.", ".gGgGgG.", "..gggg.."],
    "globe":  ["..dddd..", ".dGgGgd.", "dGGggGgd", "dgGGgggd", "dggGGgGd", "dGggGGgd", ".dgGgGd.", "..dddd.."],
    "wave":   ["........", "....y...", "...yy...", "y..y.y..", ".yy..y.y", ".....yy.", "........", "kkkkkkkk"],
    "chest":  ["dddddddd", "dGGGGGGd", "dGGGGGGd", "ddddyddd", "dGGGyGGd", "dGGGGGGd", "dGGGGGGd", "dddddddd"],
    "chart":  ["k.......", "k.....y.", "k.....y.", "k...g.y.", "k...g.y.", "k.G.g.y.", "k.G.g.y.", "kkkkkkkk"],
}
ICON_COL = {"g": GREEN, "G": GREEN_HI, "d": GREEN_LO, "y": YELLOW, "w": WHITE, "k": "#a0a0a0"}
ICON_MOTION = {"gear": "turn", "heart": "beat"}


def toast(name, title, desc, icon, order):
    W, H = 580, 112
    body = f'<rect width="{W}" height="{H}" fill="{BLACK}"/>' \
           f'<rect x="4" y="4" width="{W - 8}" height="{H - 8}" fill="#212121"/>' \
           f'<rect x="4" y="4" width="{W - 8}" height="4" fill="#5a5a5a"/>' \
           f'<rect x="4" y="4" width="4" height="{H - 8}" fill="#5a5a5a"/>'
    body += f'<rect x="20" y="20" width="72" height="72" fill="#161616"/>'
    u = 7
    pix = "".join(f'<rect x="{28 + c * u}" y="{28 + r * u}" width="{u}" height="{u}" fill="{ICON_COL[ch]}"/>'
                  for r, row in enumerate(ICONS[icon]) for c, ch in enumerate(row) if ch != ".")
    body += f'<g class="{ICON_MOTION.get(icon, "bob")}">{pix}</g>'
    body += f'<g class="spark"><rect x="84" y="14" width="4" height="12" fill="{YELLOW}"/>' \
            f'<rect x="80" y="18" width="12" height="4" fill="{YELLOW}"/></g>'
    body += chars(title, 112, 28, 3, YELLOW, YELLOW_SH, "start", "wave", 1.0 + order * 0.15, 0.06)
    body += text(desc, 112, 70, 2, WHITE, SHADOW)
    d = order * 0.15
    style = (f".all{{animation:in .7s steps(10) {d:.2f}s backwards}}@keyframes in{{from{{transform:translateX({W + 20}px)}}}}"
             ".bob{animation:bob 1.4s steps(2) infinite}@keyframes bob{50%{transform:translateY(-4px)}}"
             f".turn{{{BOX}transform-origin:center;animation:turn 2s steps(4) infinite}}@keyframes turn{{to{{transform:rotate(90deg)}}}}"
             f".beat{{{BOX}transform-origin:center;animation:beat 1.1s steps(1) infinite}}"
             "@keyframes beat{0%,40%{transform:scale(1)}15%{transform:scale(1.15)}}"
             ".spark{animation:spark 2.2s steps(1) infinite}@keyframes spark{0%,60%{opacity:0}70%,90%{opacity:1}}"
             ".wave{animation:wave 4s steps(1) infinite}"
             "@keyframes wave{0%,20%,100%{transform:translateY(0)}6%,14%{transform:translateY(-2px)}10%{transform:translateY(-4px)}}")
    save(f"ach-{name}.svg", svg(W, H, f'<g class="all">{body}</g>', f"{title.title()}: {desc.lower()}", style))


# ---------------------------------------------------------------- footer
def footer():
    W, H = 1200, 150
    rnd = random.Random(5)
    body = f'<defs>{stone_pattern("bg", seed=21, colors=["#3a3a3a", "#444444", "#333333", "#4a4a4a"])}</defs>' \
           f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    for _ in range(14):  # green ore clusters that glint
        cx, cy = rnd.randrange(0, W, 8), rnd.randrange(16, H - 24, 8)
        g = "".join(f'<rect x="{cx + rnd.randint(-2, 2) * 8}" y="{cy + rnd.randint(-1, 1) * 8}" width="8" height="8" '
                    f'fill="{rnd.choice([GREEN, GREEN_HI, XP])}"/>' for _ in range(rnd.randint(2, 4)))
        body += f'<g class="ore" style="animation-delay:-{rnd.uniform(0, 3):.2f}s">{g}</g>'
    body += f'<rect y="{H - 24}" width="{W}" height="24" fill="#1a1a1a"/>'
    for x in range(0, W, 8):
        if rnd.random() < 0.4:
            body += f'<rect x="{x}" y="{H - 32}" width="8" height="8" fill="#1a1a1a"/>'
    body += f'<rect x="{W // 2 - 330}" y="38" width="660" height="56" fill="#000" opacity=".6"/>'
    body += chars("THANKS FOR STOPPING BY!", W // 2, 52, 4, WHITE, SHADOW, "middle", "wave", 0, 0.07)
    style = (".ore{animation:ore 3s steps(1) infinite}@keyframes ore{0%,70%{opacity:1}80%{opacity:.35}90%{opacity:1}}"
             ".wave{animation:wave 3.5s steps(1) infinite}"
             "@keyframes wave{0%,30%,100%{transform:translateY(0)}8%,22%{transform:translateY(-3px)}15%{transform:translateY(-6px)}}")
    save("footer.svg", svg(W, H, body, "Thanks for stopping by!", style))


if __name__ == "__main__":
    title_screen()
    for i, (n, l, a) in enumerate((("skills", "SKILLS", False), ("projects", "PROJECTS", False),
                                   ("stats", "STATS", False), ("play", "PLAY CONNECT FOUR", True))):
        button(n, l, accent=a, delay=i * 0.35)
    for i, (n, l) in enumerate((("repos", "ALL REPOS"), ("contact", "CONTACT"), ("discord", "DISCORD"),
                                ("instagram", "INSTAGRAM"), ("tiktok", "TIKTOK"), ("email", "EMAIL"))):
        button(n, l, w=292, delay=1.4 + (i % 4) * 0.35)
    for n, l in (("skills", "SKILLS"), ("projects", "PROJECTS"), ("stats", "STATS"),
                 ("play", "CONNECT FOUR"), ("contact", "CONTACT")):
        header(n, l)
    levels([("AI & COMPUTER VISION", 6), ("GAME DEV & MODDING", 6), ("DATA SCIENCE", 5),
            ("SOFTWARE ENGINEERING", 5), ("WEB & PLATFORMS", 4), ("IOT & EMBEDDED", 3)])
    inventory([
        ("LANGUAGES", [("cplusplus", "C++"), ("csharp", "C#"), ("python", "PYTHON"), ("javascript", "JS"),
                       ("typescript", "TS"), ("lua", "LUA"), ("r", "R"), ("html5", "HTML5"), ("markdown", "MARKDOWN")]),
        ("AI / DATA / BACKEND", [("jupyter", "JUPYTER"), ("fastapi", "FASTAPI"), ("dotnet", ".NET"), ("opengl", "OPENGL"),
                                 ("mysql", "MYSQL"), ("sqlite", "SQLITE"), ("prisma", "PRISMA")]),
        ("IOT / CLOUD / TOOLS", [("espressif", "ESP32"), ("arduino", "ARDUINO"), ("googlecloud", "GCLOUD"),
                                 ("heroku", "HEROKU"), ("datadog", "DATADOG"), ("git", "GIT"), ("github", "GITHUB"),
                                 ("githubactions", "ACTIONS"), ("gitlab", "GITLAB CI")]),
        ("GAME ENGINES & STORES", [("unity", "UNITY"), ("unrealengine", "UNREAL"), ("godotengine", "GODOT"),
                                   ("steam", "STEAM"), ("epicgames", "EPIC"), ("ubisoft", "UBISOFT")]),
        ("DESIGN & 3D", [("blender", "BLENDER"), ("adobephotoshop", "PHOTOSHOP"), ("adobeillustrator", "ILLUSTRATR"),
                         ("adobelightroom", "LIGHTROOM"), ("sketchup", "SKETCHUP"), ("canva", "CANVA")]),
    ])
    for i, args in enumerate((("data-overview", "DATA OVERVIEW", "DATASET & RESEARCH ASSISTANT", "book"),
                              ("kokoro", "KOKORO", "FACE RECOGNITION COMPANION", "heart"),
                              ("nexus", "NEXUS ENGINE", "2D GAME ENGINE IN PYTHON", "gear"),
                              ("trash-bin", "SMART TRASH BIN", "YOLOV8 + ESP32 WASTE SORTER", "bin"),
                              ("terrascope", "TERRASCOPE AI", "GEOSPATIAL PREDICTION", "globe"),
                              ("seismic", "SEISMIC DETECTOR", "PHONE VIBRATION ALERTS", "wave"),
                              ("returnwise", "RETURNWISE", "E-COMMERCE RETURN RISK", "chest"),
                              ("glagora", "GLAGORA", "MONITORING & ANALYTICS", "chart"))):
        toast(*args, order=i)
    footer()
