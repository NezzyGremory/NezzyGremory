"""Builds every pixel-art SVG used by the profile README.

Run from the repo root:  python assets/src/build.py
Text is drawn with a 5x7 bitmap font as rectangles, because SVGs shown
through <img> on GitHub cannot load web fonts.
"""
import json
import os
import random
import re
from xml.sax.saxutils import escape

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
    ">": ["#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."],
    "|": [".", ".", ".", "#", ".", ".", "."],  # drawn as a centred dot separator
}


def text_width(s, scale):
    return sum((len(FONT[c][0]) + 1) * scale for c in s) - scale


def text_rects(s, x, y, scale):
    """Path data for text, merging horizontal runs of pixels."""
    d = []
    cx = x
    for c in s:
        g = FONT[c]
        for r, row in enumerate(g):
            col = 0
            while col < len(row):
                if row[col] == "#":
                    start = col
                    while col < len(row) and row[col] == "#":
                        col += 1
                    d.append(f"M{cx + start * scale} {y + r * scale}h{(col - start) * scale}v{scale}h{-(col - start) * scale}z")
                else:
                    col += 1
        cx += (len(g[0]) + 1) * scale
    return "".join(d)


def text(s, x, y, scale, fill, shadow=None, anchor="start"):
    s = s.upper()
    w = text_width(s, scale)
    if anchor == "middle":
        x -= w // 2
    elif anchor == "end":
        x -= w
    out = ""
    if shadow:
        out += f'<path fill="{shadow}" d="{text_rects(s, x + scale, y + scale, scale)}"/>'
    out += f'<path fill="{fill}" d="{text_rects(s, x, y, scale)}"/>'
    return out


def svg(w, h, body, label, extra_style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{escape(label, {'"': '&quot;'})}"><title>{escape(label)}</title>'
            f'{"<style>" + extra_style + "</style>" if extra_style else ""}{body}</svg>')


def stone_pattern(pid, px=8, size=64, seed=1, colors=STONE):
    rnd = random.Random(seed)
    cells = "".join(
        f'<rect x="{x}" y="{y}" width="{px}" height="{px}" fill="{rnd.choice(colors)}"/>'
        for y in range(0, size, px) for x in range(0, size, px))
    return f'<pattern id="{pid}" width="{size}" height="{size}" patternUnits="userSpaceOnUse">{cells}</pattern>'


def grass_edge(y, w, px=6, seed=3):
    """The repeated motif: a strip of grass with a ragged pixel lip."""
    rnd = random.Random(seed)
    out = f'<rect x="0" y="{y}" width="{w}" height="{px * 2}" fill="{GREEN}"/>'
    out += f'<rect x="0" y="{y}" width="{w}" height="{px}" fill="{GREEN_HI}"/>'
    for x in range(0, w, px):
        r = rnd.random()
        if r < 0.35:
            out += f'<rect x="{x}" y="{y + px * 2}" width="{px}" height="{px}" fill="{GREEN}"/>'
        elif r < 0.5:
            out += f'<rect x="{x}" y="{y + px}" width="{px}" height="{px}" fill="{GREEN_LO}"/>'
    return out


def save(name, content):
    with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print("wrote", name)


# ---------------------------------------------------------------- title screen
def title_screen():
    W, H = 1200, 400
    body = f'<defs>{stone_pattern("bg", seed=7)}' \
           f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".55"/>' \
           f'<stop offset=".5" stop-color="#000" stop-opacity=".15"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></linearGradient></defs>' \
           f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#fade)"/>'

    # NEZZY as blocks with depth
    word, u, depth = "NEZZY", 18, 6
    w = text_width(word, u)
    x0, y0 = (W - w) // 2, 56
    px = set()
    cx = x0
    for c in word:
        g = FONT[c]
        for r, row in enumerate(g):
            for col, ch in enumerate(row):
                if ch == "#":
                    px.add((cx + col * u, y0 + r * u))
        cx += (len(g[0]) + 1) * u
    rnd = random.Random(11)
    for k in range(depth, 0, -1):
        shade = "#1a3a12" if k > 2 else "#22491a"
        body += f'<path fill="{shade}" d="' + "".join(f"M{x} {y + k * 3}h{u}v{u}h-{u}z" for x, y in px) + '"/>'
    faces = {GREEN: [], "#448f2d": [], "#357823": []}
    for x, y in sorted(px):
        faces[rnd.choice(list(faces))].append(f"M{x} {y}h{u}v{u}h-{u}z")
    for col, ds in faces.items():
        body += f'<path fill="{col}" d="{"".join(ds)}"/>'
    lips = "".join(f"M{x} {y}h{u}v4h-{u}z" for x, y in px if (x, y - u) not in px)
    body += f'<path fill="{GREEN_HI}" d="{lips}"/>'

    # splash text, pulses for ~5 s then rests
    sx, sy = x0 + w - 10, y0 + 7 * u + 10
    body += f'<g transform="translate({sx} {sy}) rotate(-14)"><g class="splash">' \
            + text("ALSO MODS GAMES!", 0, 0, 3, YELLOW, YELLOW_SH, "middle") + '</g></g>'

    body += text("DEVELOPER | RESEARCHER | MODDER", W // 2, 262, 4, WHITE, SHADOW, "middle")
    body += text("AI  |  DATA  |  IOT  |  GAME DEV", W // 2, 306, 3, "#d4d4d4", SHADOW, "middle")
    body += text("NEZZY EDITION", 24, H - 32, 2, "#bdbdbd", SHADOW)
    body += text("GITHUB.COM/NEZZYGREMORY", W - 24, H - 32, 2, "#bdbdbd", SHADOW, "end")
    style = (".splash{transform-box:fill-box;transform-origin:center;animation:p .8s ease-in-out 6}"
             "@keyframes p{50%{transform:scale(1.08)}}"
             "@media (prefers-reduced-motion:reduce){.splash{animation:none}}")
    save("title.svg", svg(W, H, body, "NEZZY: developer, researcher, modder", style))


# ---------------------------------------------------------------- menu buttons
def button(name, label, w=600, accent=False):
    h, u = 60, 3
    face, hi, lo = (GREEN, GREEN_HI, GREEN_LO) if accent else ("#727272", "#a9a9a9", "#4c4c4c")
    body = f'<rect width="{w}" height="{h}" fill="{BLACK}"/>' \
           f'<rect x="{u}" y="{u}" width="{w - 2 * u}" height="{h - 2 * u}" fill="{face}"/>' \
           f'<rect x="{u}" y="{u}" width="{w - 2 * u}" height="{u}" fill="{hi}"/>' \
           f'<rect x="{u}" y="{u}" width="{u}" height="{h - 2 * u}" fill="{hi}"/>' \
           f'<rect x="{u}" y="{h - 3 * u}" width="{w - 2 * u}" height="{2 * u}" fill="{lo}"/>' \
           f'<rect x="{w - 2 * u}" y="{u}" width="{u}" height="{h - 2 * u}" fill="{lo}"/>'
    if accent:
        body += f'<rect x="0" y="0" width="{w}" height="{h}" fill="none" stroke="{WHITE}" stroke-width="{u * 2}"/>'
    body += text(label, w // 2, (h - 7 * u) // 2 - 1, u, WHITE if not accent else WHITE, "#1e1e1e" if accent else SHADOW, "middle")
    save(f"btn-{name}.svg", svg(w, h, body, label))


# ---------------------------------------------------------------- section header
def header(name, label):
    W, H = 1200, 96
    body = f'<defs>{stone_pattern("bg", seed=len(label))}</defs><rect width="{W}" height="{H}" fill="url(#bg)"/>' \
           f'<rect width="{W}" height="{H}" fill="#000" opacity=".35"/>'
    body += text(label, W // 2, 22, 5, WHITE, SHADOW, "middle")
    body += grass_edge(H - 18, W, seed=len(label) * 7)
    save(f"h-{name}.svg", svg(W, H, body, label))


# ---------------------------------------------------------------- levels (XP bars)
def levels(rows):
    W = 1200
    top, gap = 40, 76
    H = top + gap * len(rows) + 50
    biggest = max(n for _, n in rows)
    body = f'<rect width="{W}" height="{H}" fill="{BLACK}"/><rect x="4" y="4" width="{W - 8}" height="{H - 8}" fill="#1c201a"/>'
    bx, bw, bh, seg = 470, 560, 24, 20
    for i, (label, n) in enumerate(rows):
        y = top + i * gap
        body += text(label, 40, y + 2, 3, WHITE, SHADOW)
        body += f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" fill="{BLACK}"/>' \
                f'<rect x="{bx + 3}" y="{y + 3}" width="{bw - 6}" height="{bh - 6}" fill="#2c2c2c"/>'
        fill = round((bw - 6) * n / biggest)
        body += f'<rect x="{bx + 3}" y="{y + 3}" width="{fill}" height="{bh - 6}" fill="{XP}"/>' \
                f'<rect x="{bx + 3}" y="{y + 3}" width="{fill}" height="3" fill="{XP_HI}"/>'
        step = (bw - 6) / seg
        for s in range(1, seg):
            body += f'<rect x="{round(bx + 3 + s * step)}" y="{y + 3}" width="3" height="{bh - 6}" fill="{BLACK}" opacity=".55"/>'
        lv = f"LV {n}"
        lx = bx + bw + 26
        for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
            body += text(lv, lx + dx, y + 2 + dy, 3, BLACK)
        body += text(lv, lx, y + 2, 3, XP)
    body += text("LV = PUBLIC REPOS I HAVE BUILT IN THAT FIELD", W // 2, H - 34, 2, "#bdbdbd", None, "middle")
    save("levels.svg", svg(W, H, body, "Fields: " + ", ".join(f"{l} level {n}" for l, n in rows)))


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
    if contrast(c, SLOT) >= 3:
        return c
    return WHITE


def inventory(groups):
    colors = json.load(open(os.path.join(SRC, "icon-colors.json"), encoding="utf-8"))
    cols, cw, ch_, slot, pad = 9, 124, 116, 72, 32
    W = pad * 2 + cols * cw
    y = 70
    body = ""
    names = []
    for gname, items in groups:
        body += text(gname, pad, y, 2, INK)
        y += 26
        for i, (slug, label) in enumerate(items):
            if i and i % cols == 0:
                y += ch_
            x = pad + (i % cols) * cw + (cw - slot) // 2
            body += f'<rect x="{x}" y="{y}" width="{slot}" height="{slot}" fill="{SLOT}"/>' \
                    f'<rect x="{x}" y="{y}" width="{slot}" height="3" fill="{SLOT_LO}"/>' \
                    f'<rect x="{x}" y="{y}" width="3" height="{slot}" fill="{SLOT_LO}"/>' \
                    f'<rect x="{x}" y="{y + slot - 3}" width="{slot}" height="3" fill="{SLOT_HI}"/>' \
                    f'<rect x="{x + slot - 3}" y="{y}" width="3" height="{slot}" fill="{SLOT_HI}"/>'
            raw = open(os.path.join(SRC, "icons", slug + ".svg"), encoding="utf-8").read()
            path = re.search(r'<path d="([^"]+)"', raw).group(1)
            s = 40 / 24
            body += f'<path transform="translate({x + 16} {y + 16}) scale({s:.4f})" fill="{icon_color(colors[slug])}" ' \
                    f'shape-rendering="geometricPrecision" d="{path}"/>'
            body += text(label, x + slot // 2, y + slot + 10, 2, INK, None, "middle")
            names.append(label.title())
        y += ch_ + 18
    H = y + 6
    frame = f'<rect width="{W}" height="{H}" fill="{BLACK}"/>' \
            f'<rect x="4" y="4" width="{W - 8}" height="{H - 8}" fill="{PANEL}"/>' \
            f'<rect x="4" y="4" width="{W - 8}" height="6" fill="{PANEL_HI}"/>' \
            f'<rect x="4" y="4" width="6" height="{H - 8}" fill="{PANEL_HI}"/>' \
            f'<rect x="4" y="{H - 10}" width="{W - 8}" height="6" fill="{PANEL_LO}"/>' \
            f'<rect x="{W - 10}" y="4" width="6" height="{H - 8}" fill="{PANEL_LO}"/>'
    frame += text("INVENTORY", pad, 30, 3, INK)
    save("inventory.svg", svg(W, H, frame + body, "Tech stack: " + ", ".join(names)))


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


def toast(name, title, desc, icon):
    W, H = 580, 112
    body = f'<rect width="{W}" height="{H}" fill="{BLACK}"/>' \
           f'<rect x="4" y="4" width="{W - 8}" height="{H - 8}" fill="#212121"/>' \
           f'<rect x="4" y="4" width="{W - 8}" height="4" fill="#5a5a5a"/>' \
           f'<rect x="4" y="4" width="4" height="{H - 8}" fill="#5a5a5a"/>'
    body += f'<rect x="20" y="20" width="72" height="72" fill="#161616"/>'
    u = 7
    for r, row in enumerate(ICONS[icon]):
        for c, ch in enumerate(row):
            if ch != ".":
                body += f'<rect x="{28 + c * u}" y="{28 + r * u}" width="{u}" height="{u}" fill="{ICON_COL[ch]}"/>'
    body += text(title, 112, 28, 3, YELLOW, YELLOW_SH)
    body += text(desc, 112, 70, 2, WHITE, SHADOW)
    save(f"ach-{name}.svg", svg(W, H, body, f"{title.title()}: {desc.lower()}"))


# ---------------------------------------------------------------- footer
def footer():
    W, H = 1200, 150
    rnd = random.Random(5)
    body = f'<defs>{stone_pattern("bg", seed=21, colors=["#3a3a3a", "#444444", "#333333", "#4a4a4a"])}</defs>' \
           f'<rect width="{W}" height="{H}" fill="url(#bg)"/>'
    for _ in range(14):  # green ore clusters
        cx, cy = rnd.randrange(0, W, 8), rnd.randrange(16, H - 24, 8)
        for _ in range(rnd.randint(2, 4)):
            body += f'<rect x="{cx + rnd.randint(-2, 2) * 8}" y="{cy + rnd.randint(-1, 1) * 8}" width="8" height="8" fill="{rnd.choice([GREEN, GREEN_HI, XP])}"/>'
    body += f'<rect y="{H - 24}" width="{W}" height="24" fill="#1a1a1a"/>'
    for x in range(0, W, 8):
        if rnd.random() < 0.4:
            body += f'<rect x="{x}" y="{H - 32}" width="8" height="8" fill="#1a1a1a"/>'
    body += f'<rect x="{W // 2 - 330}" y="38" width="660" height="56" fill="#000" opacity=".6"/>'
    body += text("THANKS FOR STOPPING BY!", W // 2, 52, 4, WHITE, SHADOW, "middle")
    save("footer.svg", svg(W, H, body, "Thanks for stopping by!"))


if __name__ == "__main__":
    title_screen()
    for n, l, a in (("skills", "SKILLS", False), ("projects", "PROJECTS", False), ("stats", "STATS", False),
                    ("play", "PLAY CONNECT FOUR", True)):
        button(n, l, accent=a)
    for n, l in (("repos", "ALL REPOS"), ("contact", "CONTACT"), ("discord", "DISCORD"),
                 ("instagram", "INSTAGRAM"), ("tiktok", "TIKTOK"), ("email", "EMAIL")):
        button(n, l, w=292)
    for n, l in (("skills", "SKILLS"), ("projects", "PROJECTS"),
                 ("stats", "STATS"), ("play", "CONNECT FOUR"), ("contact", "CONTACT")):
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
    for args in (("data-overview", "DATA OVERVIEW", "DATASET & RESEARCH ASSISTANT", "book"),
                 ("kokoro", "KOKORO", "FACE RECOGNITION COMPANION", "heart"),
                 ("nexus", "NEXUS ENGINE", "2D GAME ENGINE IN PYTHON", "gear"),
                 ("trash-bin", "SMART TRASH BIN", "YOLOV8 + ESP32 WASTE SORTER", "bin"),
                 ("terrascope", "TERRASCOPE AI", "GEOSPATIAL PREDICTION", "globe"),
                 ("seismic", "SEISMIC DETECTOR", "PHONE VIBRATION ALERTS", "wave"),
                 ("returnwise", "RETURNWISE", "E-COMMERCE RETURN RISK", "chest"),
                 ("glagora", "GLAGORA", "MONITORING & ANALYTICS", "chart")):
        toast(*args)
    footer()
