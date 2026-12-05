"""Render entry.png: a one-page front page of the world's news of Friday 4 December 2026.

Run locally (needs Pillow and the system fonts listed in FONTS):  python3 render.py
The submitted program (main.py) only copies the resulting entry.png, so the grader needs nothing but the stdlib.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
SS = 3  # supersampling factor: draw at 3x, downscale for clean anti-aliased edges

FONTS = {
    "serif_b": "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf",
    "serif": "/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf",
    "sans": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
    "sans_m": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
    "sans_sb": "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
    "sans_b": "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "sans_xb": "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
    "disp_b": "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf",
}
_font_cache = {}


def F(name, size):
    key = (name, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(FONTS[name], int(round(size * SS)))
    return _font_cache[key]


# palette
PAPER = (247, 243, 234)
INK = (24, 26, 32)
INK2 = (70, 74, 84)
MUTED = (118, 120, 128)
NAVY = (17, 29, 54)
NAVY2 = (30, 46, 82)
RED = (196, 30, 42)
GOLD = (232, 176, 48)
RULE = (208, 200, 186)
CARD = (255, 255, 255)

REGION = {
    "EUROPE": (37, 99, 175),
    "MIDDLE EAST": (180, 83, 9),
    "ASIA": (190, 24, 93),
    "AMERICAS": (21, 128, 61),
    "AFRICA": (161, 98, 7),
    "OCEANIA": (8, 145, 178),
    "MARKETS": (91, 33, 182),
}

img = Image.new("RGB", (W * SS, H * SS), PAPER)
d = ImageDraw.Draw(img)


def s(v):
    return int(round(v * SS))


def rect(x0, y0, x1, y1, fill=None, outline=None, width=1, r=0):
    if r:
        d.rounded_rectangle([s(x0), s(y0), s(x1), s(y1)], radius=s(r), fill=fill, outline=outline,
                            width=s(width) if outline else 0)
    else:
        d.rectangle([s(x0), s(y0), s(x1), s(y1)], fill=fill, outline=outline, width=s(width) if outline else 0)


def poly(pts, fill=None, outline=None, width=1):
    d.polygon([(s(x), s(y)) for x, y in pts], fill=fill, outline=outline, width=s(width) if outline else 0)


def line(pts, fill, width=1):
    d.line([(s(x), s(y)) for x, y in pts], fill=fill, width=max(1, s(width)), joint="curve")


def ellipse(x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.ellipse([s(x0), s(y0), s(x1), s(y1)], fill=fill, outline=outline, width=s(width) if outline else 0)


def circle(cx, cy, r, fill=None, outline=None, width=1):
    ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)


def tw(txt, font):
    return d.textlength(txt, font=font) / SS


def text(x, y, txt, font, fill=INK, anchor="la"):
    d.text((s(x), s(y)), txt, font=font, fill=fill, anchor=anchor)


def wrap(txt, font, width):
    words, lines, cur = txt.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(t, font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def para(x, y, txt, font, width, lh, fill=INK, max_lines=9):
    lines = wrap(txt, font, width)
    if len(lines) > max_lines:
        print(f"warning: cut to {max_lines} lines: {txt!r}")
    lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        text(x, y + i * lh, ln, font, fill)
    return y + len(lines) * lh


def clip_box(x0, y0, x1, y1):
    """Return a sub-canvas context: draw into a temp image, paste back (keeps art inside its panel)."""
    return (s(x0), s(y0), s(x1), s(y1))


# ------------------------------------------------------------------ illustrations
# Each takes the panel rectangle (x, y, w, h) in 1024-space and draws inside it.

def sky(x, y, w, h, top, bottom):
    n = 24
    for i in range(n):
        t = i / (n - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        rect(x, y + h * i / n, x + w, y + h * (i + 1) / n + 0.5, fill=c)


def art_kyiv(x, y, w, h):
    sky(x, y, w, h, (20, 30, 58), (64, 76, 110))
    # city skyline
    import random
    rnd = random.Random(4)
    bx = x
    while bx < x + w:
        bw = rnd.uniform(14, 30)
        bh = rnd.uniform(h * 0.25, h * 0.55)
        rect(bx, y + h - bh, min(bx + bw, x + w), y + h, fill=(34, 42, 66))
        for wy in range(int(y + h - bh + 6), int(y + h - 8), 9):
            for wx in range(int(bx + 4), int(min(bx + bw, x + w) - 4), 7):
                if rnd.random() < 0.18:
                    rect(wx, wy, wx + 3, wy + 4, fill=(250, 214, 120))
        bx += bw + 2
    # a golden dome
    cx = x + w * 0.78
    rect(cx - 10, y + h * 0.45, cx + 10, y + h, fill=(40, 48, 74))
    ellipse(cx - 11, y + h * 0.35, cx + 11, y + h * 0.52, fill=(214, 170, 60))
    line([(cx, y + h * 0.28), (cx, y + h * 0.36)], (214, 170, 60), 2)
    # flag pole with flag at half-mast
    px = x + w * 0.08
    line([(px, y + 10), (px, y + h)], (200, 200, 205), 2.2)
    fy = y + h * 0.38
    rect(px + 1, fy, px + 40, fy + 13, fill=(0, 87, 183))
    rect(px + 1, fy + 13, px + 40, fy + 26, fill=(255, 215, 0))
    text(px - 4, fy - 14, "HALF-MAST", F("sans_b", 9), (225, 228, 238))
    # 13 candles in a row
    n = 13
    left, right = x + w * 0.30, x + w * 0.97
    step = (right - left) / n
    base = y + h - 6
    for i in range(n):
        cx = left + step * (i + 0.5)
        ch = 22 + (i % 3) * 4
        rect(cx - 3.2, base - ch, cx + 3.2, base, fill=(250, 246, 232))
        ellipse(cx - 6, base - ch - 15, cx + 6, base - ch + 2, fill=(255, 196, 80))
        ellipse(cx - 2.6, base - ch - 10, cx + 2.6, base - ch - 1, fill=(255, 245, 200))
    text(x + w - 8, y + 26, "13 candles · 13 lives", F("sans_sb", 10), (255, 236, 190), anchor="ra")


def art_hormuz(x, y, w, h):
    sky(x, y, w, h * 0.62, (250, 196, 120), (244, 140, 92))
    rect(x, y + h * 0.62, x + w, y + h, fill=(38, 92, 140))
    for i in range(6):
        yy = y + h * 0.68 + i * 7
        line([(x + 10 + i * 20, yy), (x + 40 + i * 20, yy)], (90, 140, 186), 1)
    # coastlines
    poly([(x, y + h * 0.62), (x + w * 0.30, y + h * 0.62), (x + w * 0.22, y + h * 0.52), (x, y + h * 0.48)],
         fill=(196, 150, 100))
    poly([(x + w, y + h * 0.62), (x + w * 0.70, y + h * 0.62), (x + w * 0.80, y + h * 0.55), (x + w, y + h * 0.50)],
         fill=(176, 134, 92))
    text(x + 8, y + h * 0.53, "IRAN", F("sans_b", 10), (90, 60, 30))
    text(x + w - 8, y + h * 0.545, "OMAN", F("sans_b", 10), (90, 60, 30), anchor="ra")
    circle(x + w * 0.83, y + h * 0.26, 16, fill=(255, 236, 170))
    # smoke trail + falling jet
    for i in range(26):
        t_ = i / 25
        px = x + w * 0.66 - 30 - (1 - t_) * w * 0.55
        py = y + h * 0.30 - 12 - (1 - t_) ** 1.6 * h * 0.22
        c = int(150 + 70 * (1 - t_))
        circle(px, py, 2 + 3.5 * t_, fill=(c, c - 6, c - 10))
    jx, jy = x + w * 0.66, y + h * 0.30
    a = math.radians(24)

    def rot(px, py):
        return (jx + px * math.cos(a) - py * math.sin(a), jy + px * math.sin(a) + py * math.cos(a))
    body = [(-28, -2), (24, -3), (32, 0), (24, 3), (-28, 3)]
    wing = [(-6, 0), (8, 0), (-12, 18), (-18, 18)]
    wing2 = [(-6, 0), (8, 0), (-12, -16), (-18, -16)]
    tail = [(-28, 0), (-20, 0), (-30, -10), (-34, -10)]
    for shape in (wing, wing2, tail, body):
        poly([rot(*p) for p in shape], fill=(60, 66, 80))
    text(jx - 6, jy - 30, "F-16", F("sans_b", 11), (40, 30, 30))
    # parachute
    px, py = x + w * 0.36, y + h * 0.18
    d.pieslice([s(px - 16), s(py - 13), s(px + 16), s(py + 13)], 180, 360, fill=(250, 250, 250))
    for dx in (-15, -5, 5, 15):
        line([(px + dx, py), (px, py + 22)], (230, 230, 230), 1)
    circle(px, py + 24, 3, fill=(40, 40, 50))
    # uncrewed rescue boat
    bx, by = x + w * 0.40, y + h * 0.80
    poly([(bx - 22, by), (bx + 24, by), (bx + 18, by + 8), (bx - 18, by + 8)], fill=(235, 238, 240))
    rect(bx - 6, by - 7, bx + 8, by, fill=(220, 224, 228))
    text(bx + 30, by - 2, "drone boat picks up pilot", F("sans_sb", 9.5), (235, 242, 250))


def art_papua(x, y, w, h):
    sky(x, y, w, h, (176, 198, 206), (222, 222, 208))
    poly([(x, y + h * 0.55), (x + w * 0.2, y + h * 0.25), (x + w * 0.38, y + h * 0.5), (x + w * 0.55, y + h * 0.2),
          (x + w * 0.78, y + h * 0.48), (x + w, y + h * 0.3), (x + w, y + h), (x, y + h)], fill=(62, 112, 74))
    poly([(x, y + h * 0.72), (x + w * 0.4, y + h * 0.6), (x + w, y + h * 0.7), (x + w, y + h), (x, y + h)],
         fill=(88, 140, 86))
    # houses, two burning
    for i, hx in enumerate([0.18, 0.34, 0.52, 0.70, 0.86]):
        cx = x + w * hx
        by = y + h * 0.86
        rect(cx - 13, by - 14, cx + 13, by, fill=(170, 120, 80))
        poly([(cx - 17, by - 14), (cx, by - 28), (cx + 17, by - 14)], fill=(120, 60, 40))
        if i in (1, 3):
            for k in range(7):
                circle(cx + math.sin(k) * 6 + k * 3, by - 34 - k * 9, 6 + k * 1.4, fill=(96, 92, 92))
            poly([(cx - 8, by - 26), (cx, by - 42), (cx + 8, by - 26)], fill=(240, 120, 40))
    text(x + 8, y + h - 16, "Jayapura · Paniai", F("sans_sb", 9.5), (245, 245, 240))


def art_bars(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(236, 242, 250))
    vals = [64, 88, 120, 144, -6]
    labels = ["Jul", "Aug", "Sep", "Oct", "Nov"]
    zero = y + h * 0.72
    bw = w / (len(vals) * 1.6)
    for i, v in enumerate(vals):
        bx = x + 12 + i * bw * 1.5
        top = zero - v * 0.26
        col = (37, 99, 175) if v > 0 else RED
        rect(bx, min(top, zero), bx + bw, max(top, zero) + (3 if v < 0 else 0), fill=col)
        text(bx + bw / 2, zero + 6, labels[i], F("sans_m", 8), INK2, anchor="ma")
    line([(x + 6, zero), (x + w - 6, zero)], INK2, 1)


def art_kospi(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(24, 22, 44))
    for i in range(4):
        line([(x, y + 10 + i * (h - 14) / 3), (x + w, y + 10 + i * (h - 14) / 3)], (50, 48, 78), 1)
    pts = []
    for i in range(30):
        t = i / 29
        v = 0.25 + 0.06 * math.sin(i * 1.7) + (0 if t < 0.45 else (t - 0.45) * 1.15)
        pts.append((x + 6 + t * (w - 12), y + 8 + v * (h - 18)))
    line(pts, (255, 90, 90), 2.2)
    text(x + 8, y + h - 16, "KOSPI −5.0%  ·  Nasdaq −2.4%", F("sans_b", 8.5), (255, 150, 150))


def art_rbi(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(252, 238, 218))
    cx = x + w * 0.38
    poly([(cx - 46, y + 22), (cx, y + 8), (cx + 46, y + 22)], fill=(150, 110, 70))
    rect(cx - 46, y + 22, cx + 46, y + 27, fill=(150, 110, 70))
    for i in range(6):
        px = cx - 40 + i * 16
        rect(px, y + 29, px + 6, y + h - 12, fill=(196, 160, 118))
    rect(cx - 50, y + h - 12, cx + 50, y + h - 6, fill=(150, 110, 70))
    ax = x + w * 0.78
    line([(ax - 22, y + h - 14), (ax - 6, y + h * 0.5), (ax + 4, y + h * 0.6), (ax + 18, y + 16)], RED, 2.6)
    poly([(ax + 22, y + 8), (ax + 10, y + 16), (ax + 22, y + 22)], fill=RED)


def art_gaza(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(232, 228, 220))
    rect(x + 12, y + 12, x + w * 0.62, y + h - 6, fill=(250, 250, 248), outline=(170, 170, 170), width=1)
    cx, cy = x + w * 0.37, y + 30
    rect(cx - 3, cy - 10, cx + 3, cy + 10, fill=RED)
    rect(cx - 10, cy - 3, cx + 10, cy + 3, fill=RED)
    for i in range(3):
        for j in range(2):
            rect(x + 22 + i * 26, y + 46 + j * 12, x + 34 + i * 26, y + 53 + j * 12, fill=(120, 140, 160))
    # oxygen gauge reading low
    gx, gy, r = x + w * 0.82, y + h * 0.62, 22
    d.pieslice([s(gx - r), s(gy - r), s(gx + r), s(gy + r)], 180, 360, fill=(255, 255, 255), outline=INK2,
               width=s(1.2))
    d.pieslice([s(gx - r), s(gy - r), s(gx + r), s(gy + r)], 180, 215, fill=(240, 120, 120))
    ang = math.radians(200)
    line([(gx, gy), (gx + r * 0.9 * math.cos(ang), gy + r * 0.9 * math.sin(ang))], INK, 2)
    text(gx, gy + 4, "O₂ · FUEL", F("sans_b", 7.5), INK2, anchor="ma")


def art_boat(x, y, w, h):
    sky(x, y, w, h * 0.45, (150, 170, 190), (190, 204, 214))
    rect(x, y + h * 0.45, x + w, y + h, fill=(40, 78, 120))
    for i in range(5):
        yy = y + h * 0.55 + i * 8
        line([(x + 8 + i * 13, yy), (x + 30 + i * 13, yy)], (80, 118, 160), 1)
    cx, cy = x + w * 0.45, y + h * 0.56
    poly([(cx - 30, cy - 4), (cx + 26, cy - 12), (cx + 30, cy - 2), (cx - 26, cy + 8)], fill=(120, 80, 50))
    circle(x + w * 0.80, y + h * 0.72, 9, fill=(250, 120, 60))
    circle(x + w * 0.80, y + h * 0.72, 4, fill=(40, 78, 120))


def art_gavel(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(236, 230, 222))
    cx, cy = x + w * 0.32, y + h * 0.46
    a = math.radians(-30)

    def rot(px, py):
        return (cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a))
    poly([rot(-18, -9), rot(18, -9), rot(18, 9), rot(-18, 9)], fill=(120, 72, 40))
    poly([rot(-3, 9), rot(3, 9), rot(3, 44), rot(-3, 44)], fill=(150, 96, 56))
    rect(x + 14, y + h - 14, x + w * 0.55, y + h - 8, fill=(120, 72, 40))
    text(x + w * 0.62, y + h * 0.18, "30", F("serif_b", 18), MUTED)
    line([(x + w * 0.60, y + h * 0.34), (x + w * 0.76, y + h * 0.22)], RED, 2)
    text(x + w * 0.66, y + h * 0.44, "→ 23", F("serif_b", 22), RED)


def art_classified(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(232, 232, 236))
    rect(x + 22, y + 12, x + w - 40, y + h - 8, fill=(214, 184, 124))
    rect(x + 30, y + 20, x + w - 48, y + 46, fill=(255, 255, 255))
    text((x + 30 + x + w - 48) / 2, y + 27, "CLASSIFIED", F("sans_xb", 10), RED, anchor="ma")
    for i in range(6):
        bx = x + w - 34 + i * 5
        line([(bx, y + 6), (bx, y + h - 4)], (90, 94, 104), 1.6)


def art_strike(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(234, 240, 246))
    rect(x, y + h - 14, x + w, y + h - 11, fill=(120, 120, 128))
    rect(x + 8, y + h * 0.40, x + w * 0.70, y + h - 16, fill=(196, 30, 42), r=6)
    rect(x + 8, y + h * 0.40, x + w * 0.70, y + h * 0.40 + 8, fill=(230, 230, 230))
    for i in range(5):
        rect(x + 16 + i * 18, y + h * 0.40 + 12, x + 28 + i * 18, y + h * 0.40 + 22, fill=(200, 220, 240))
    # stop sign
    cx, cy = x + w * 0.85, y + h * 0.40
    pts = [(cx + 16 * math.cos(math.radians(22.5 + 45 * k)), cy + 16 * math.sin(math.radians(22.5 + 45 * k)))
           for k in range(8)]
    poly(pts, fill=RED)
    text(cx, cy - 5, "24h", F("sans_xb", 9), (255, 255, 255), anchor="ma")
    line([(cx, cy + 16), (cx, y + h - 14)], INK2, 2)


def art_heat(x, y, w, h):
    sky(x, y, w, h, (255, 180, 90), (255, 226, 160))
    circle(x + w * 0.30, y + h * 0.50, 22, fill=(255, 245, 190))
    for k in range(12):
        a = math.radians(k * 30)
        line([(x + w * 0.30 + 28 * math.cos(a), y + h * 0.5 + 28 * math.sin(a)),
              (x + w * 0.30 + 36 * math.cos(a), y + h * 0.5 + 36 * math.sin(a))], (255, 245, 190), 2)
    tx = x + w * 0.78
    rect(tx - 5, y + 10, tx + 5, y + h - 20, fill=(255, 255, 255), r=5)
    rect(tx - 2.5, y + 18, tx + 2.5, y + h - 20, fill=RED)
    circle(tx, y + h - 16, 9, fill=RED)


def art_volcano(x, y, w, h):
    sky(x, y, w, h, (150, 170, 196), (206, 214, 222))
    for k in range(10):
        circle(x + w * 0.5 + math.sin(k * 1.3) * 10 + k * 3, y + h * 0.42 - k * 6, 10 + k * 2.2, fill=(110, 108, 112))
    poly([(x + w * 0.12, y + h), (x + w * 0.44, y + h * 0.42), (x + w * 0.56, y + h * 0.42), (x + w * 0.9, y + h)],
         fill=(78, 70, 70))
    poly([(x + w * 0.44, y + h * 0.42), (x + w * 0.56, y + h * 0.42), (x + w * 0.52, y + h * 0.56),
          (x + w * 0.47, y + h * 0.52)], fill=(240, 110, 40))
    line([(x + w * 0.86, y + 8), (x + w * 0.86, y + h * 0.42)], INK, 1)
    text(x + w * 0.88, y + 10, "10", F("sans_b", 9), INK)
    text(x + w * 0.88, y + 20, "km", F("sans_m", 8), INK)


def art_leaflets(x, y, w, h):
    sky(x, y, w, h, (140, 190, 230), (200, 228, 244))
    import random
    rnd = random.Random(12)
    for i in range(18):
        lx, ly = x + rnd.uniform(10, w - 10), y + rnd.uniform(30, h - 26)
        a = rnd.uniform(0, math.pi)
        pts = [(lx + 5 * math.cos(a + k * math.pi / 2) - 3 * math.sin(a + k * math.pi / 2),
                ly + 5 * math.sin(a + k * math.pi / 2) + 3 * math.cos(a + k * math.pi / 2)) for k in range(4)]
        poly(pts, fill=(255, 255, 255))
    px, py = x + w * 0.30, y + 18
    rect(px - 18, py - 3, px + 18, py + 3, fill=(230, 80, 60), r=3)
    rect(px - 4, py - 12, px + 2, py + 12, fill=(230, 80, 60))
    rect(px + 14, py - 8, px + 18, py, fill=(230, 80, 60))
    # skyline of Havana with Capitolio dome
    for i, (bw, bh) in enumerate([(18, 16), (22, 22), (16, 12), (26, 18), (18, 24), (22, 14)]):
        bx = x + 4 + sum(v[0] + 3 for v in [(18, 16), (22, 22), (16, 12), (26, 18), (18, 24), (22, 14)][:i])
        rect(bx, y + h - bh, bx + bw, y + h, fill=(236, 214, 170))
    cx = x + w * 0.80
    rect(cx - 18, y + h - 16, cx + 18, y + h, fill=(240, 236, 226))
    ellipse(cx - 9, y + h - 32, cx + 9, y + h - 12, fill=(240, 236, 226))
    line([(cx, y + h - 40), (cx, y + h - 30)], (240, 236, 226), 2)


def art_sarov(x, y, w, h):
    sky(x, y, w, h, (60, 62, 80), (110, 100, 104))
    rect(x + 10, y + h * 0.48, x + w * 0.72, y + h, fill=(150, 150, 156))
    for i in range(5):
        rect(x + 18 + i * 20, y + h * 0.58, x + 28 + i * 20, y + h * 0.70, fill=(90, 96, 110))
    rect(x + w * 0.58, y + h * 0.22, x + w * 0.64, y + h * 0.5, fill=(130, 130, 136))
    for k in range(6):
        circle(x + w * 0.42 + k * 4, y + h * 0.42 - k * 6, 6 + k, fill=(90, 86, 88))
    poly([(x + w * 0.32, y + h * 0.50), (x + w * 0.40, y + h * 0.30), (x + w * 0.46, y + h * 0.42),
          (x + w * 0.50, y + h * 0.28), (x + w * 0.56, y + h * 0.50)], fill=(244, 120, 40))
    text(x + w - 8, y + h - 16, "no radiation leak", F("sans_sb", 8.5), (255, 255, 255), anchor="ra")


# ------------------------------------------------------------------ the page
def draw_art(fn, x, y, w, h):
    """Draw an illustration, then keep only the pixels inside its panel so nothing spills onto text."""
    before = img.copy()
    fn(x, y, w, h)
    box = (s(x), s(y), s(x + w), s(y + h))
    panel = img.crop(box)
    img.paste(before)
    img.paste(panel, box[:2])


def num_badge(cx, cy, n, r=10.5, fill=RED):
    circle(cx, cy, r, fill=fill, outline=(255, 255, 255), width=1.6)
    text(cx, cy + 0.5, str(n), F("sans_xb", r * 1.15), (255, 255, 255), anchor="mm")


def corner_tag(x1, y, label, fill=INK):
    f = F("sans_xb", 10)
    w_ = tw(label, f) + 12
    rect(x1 - w_, y, x1, y + 17, fill=fill)
    text(x1 - w_ / 2, y + 8.7, label, f, (255, 255, 255), anchor="mm")


def status_pill(x1, y, label):
    colors = {"OFFICIAL": NAVY2, "CONFIRMED": (21, 112, 61), "REPORTED": (180, 120, 10), "CLAIM": RED}
    f = F("sans_b", 7.5)
    w_ = tw(label, f) + 9
    rect(x1 - w_, y, x1, y + 12, fill=colors[label], r=2)
    text(x1 - w_ / 2, y + 6.3, label, f, (255, 255, 255), anchor="mm")


M = 12  # outer margin

# ---- masthead
rect(0, 0, W, 124, fill=NAVY)
text(M + 2, 11, "WORLD NEWS IN ONE PICTURE  ·  THE DAY'S BIGGEST STORIES", F("sans_b", 11), GOLD)
text(M, 24, "Friday 4 December 2026", F("serif_b", 64), (255, 255, 255))
text(W - M, 14, "38 stories", F("serif_b", 34), (255, 255, 255), anchor="ra")
text(W - M, 56, "ALL DATED FRI 4 DEC 2026", F("sans_b", 10), GOLD, anchor="ra")
text(W - M, 70, "6 CONTINENTS · 15 ILLUSTRATED", F("sans_b", 10), GOLD, anchor="ra")
heads = ["Kyiv mourns 13", "US F-16 down near Hormuz", "Papua toll 62", "US jobs −6,000",
         "KOSPI −5%", "India hikes rates", "Yoon's term cut"]
hx = M + 2
f_h = F("sans_sb", 13)
for i, hd in enumerate(heads):
    col = (255, 120, 120) if i == 0 else (232, 236, 246)
    text(hx, 99, hd, f_h, col)
    hx += tw(hd, f_h)
    if i < len(heads) - 1:
        text(hx + 5, 99, "·", f_h, GOLD)
        hx += 14
rect(0, 124, W, 128, fill=RED)

# ---- the day in numbers
NY0, NY1 = 136, 186
rect(M, NY0, W - M, NY1, fill=CARD, outline=RULE, width=1)
rect(M, NY0, M + 84, NY1, fill=RED)
text(M + 42, NY0 + 15, "FRIDAY'S", F("sans_xb", 10), (255, 255, 255), anchor="ma")
text(M + 42, NY0 + 28, "NUMBERS", F("sans_xb", 10), (255, 255, 255), anchor="ma")
nums = [("13", "mourned in Kyiv"), ("62", "dead in Papua unrest"), ("−5.0%", "KOSPI in a day"),
        ("−6,000", "US jobs in November"), ("6.00%", "India repo rate, +0.5"), ("23", "migrants drown, Tunisia"),
        ("41.7°C", "heat in Sydney")]
cw = (W - 2 * M - 84) / len(nums)
for i, (big, small) in enumerate(nums):
    cx = M + 84 + i * cw
    if i:
        line([(cx, NY0 + 7), (cx, NY1 - 7)], RULE, 1)
    text(cx + 9, NY0 + 5, big, F("serif_b", 25), RED if big.startswith("−") else INK)
    text(cx + 9, NY0 + 33, small, F("sans_m", 9.5), INK2)

# ---- lead stories
LEADS = [
    dict(n=1, region="EUROPE", kicker="UKRAINE · WAR", tag="DAY OF MOURNING", art=art_kyiv,
         head="Kyiv mourns 13 killed by Russian strikes",
         body="Flags at half-mast and public events cancelled for the civilians killed in the 2–3 December attacks.",
         src="Fri 4 Dec · Kyiv city administration · AP", status="OFFICIAL"),
    dict(n=2, region="MIDDLE EAST", kicker="IRAN · STRAIT OF HORMUZ", tag="PILOT RESCUED", art=art_hormuz,
         head="US F-16 goes down near the Strait of Hormuz",
         body="An uncrewed boat reached the pilot first. CENTCOM is investigating the cause; Iran claims friendly fire.",
         src="Fri 4 Dec · CENTCOM · CBS · Reuters", status="CONFIRMED"),
    dict(n=3, region="ASIA", kicker="INDONESIA · PAPUA", tag="62 DEAD", art=art_papua,
         head="Papua unrest toll climbs to 62 dead",
         body="Police raise the count from riots in Jayapura and Paniai; 69 hurt and more than 11,000 people "
              "have fled their homes.",
         src="Fri 4 Dec · Indonesian police · Al Jazeera", status="OFFICIAL"),
]
LY0, LY1 = 196, 452
lw = (W - 2 * M - 2 * 10) / 3
for i, st in enumerate(LEADS):
    x0 = M + i * (lw + 10)
    x1 = x0 + lw
    rect(x0, LY0, x1, LY1, fill=CARD, outline=RULE, width=1)
    draw_art(st["art"], x0 + 1, LY0 + 1, lw - 2, 128)
    num_badge(x0 + 17, LY0 + 17, st["n"], r=12)
    corner_tag(x1 - 1, LY0 + 1, st["tag"], fill=(20, 20, 26))
    rect(x0, LY0 + 129, x1, LY0 + 132, fill=REGION[st["region"]])
    text(x0 + 10, LY0 + 139, st["kicker"], F("sans_xb", 9.5), REGION[st["region"]])
    yy = para(x0 + 10, LY0 + 152, st["head"], F("serif_b", 21), lw - 20, 21.5, INK, 2)
    para(x0 + 10, yy + 3, st["body"], F("sans", 11), lw - 20, 13.6, INK2, int((LY1 - 18 - yy - 3) // 13.6))
    text(x0 + 10, LY1 - 15, st["src"], F("sans_m", 8.6), MUTED)
    status_pill(x1 - 8, LY1 - 17, st["status"])

# ---- story grid
GRID = [
    dict(n=4, region="AMERICAS", kicker="USA · JOBS", tag="−6,000", art=art_bars,
         head="US payrolls shrink in November",
         body="Economists expected about +86,000; jobless rate 4.0%.", src="BLS · CNBC", status="OFFICIAL"),
    dict(n=5, region="MARKETS", kicker="MARKETS · AI", tag="KOSPI −5%", art=art_kospi,
         head="AI-stock sell-off, Seoul to New York",
         body="WSJ report on OpenAI sales hits chip stocks.", src="KRX · WSJ", status="CONFIRMED"),
    dict(n=6, region="ASIA", kicker="INDIA · ECONOMY", tag="6.00%", art=art_rbi,
         head="Reserve Bank of India lifts rates",
         body="Half-point hike from 5.50% as inflation tops its 6% ceiling.", src="RBI · Reuters", status="OFFICIAL"),
    dict(n=7, region="MIDDLE EAST", kicker="GAZA · HEALTH", tag="FUEL CRISIS", art=art_gaza,
         head="Gaza hospitals running out of oxygen",
         body="Fuel shortage halves oxygen output, doctors say.", src="Gaza health ministry",
         status="REPORTED"),
    dict(n=8, region="AFRICA", kicker="TUNISIA · MIGRATION", tag="23 DEAD", art=art_boat,
         head="Migrant boat sinks off Tunisia",
         body="Four children among the dead off Mahdia; 15 people rescued.", src="Coast guard · AFP",
         status="CONFIRMED"),
    dict(n=9, region="ASIA", kicker="S. KOREA · COURTS", tag="23 YEARS", art=art_gavel,
         head="Appeals court cuts Yoon's sentence",
         body="Ex-president's 30-year term for the drone case reduced to 23.", src="Seoul High Court · Yonhap",
         status="OFFICIAL"),
    dict(n=10, region="AMERICAS", kicker="USA · JUSTICE", tag="6 MONTHS", art=art_classified,
         head="Bolton sentenced to six months",
         body="Ex-adviser kept classified notes; fined $2m+.", src="US court · AP",
         status="CONFIRMED"),
    dict(n=11, region="EUROPE", kicker="ITALY · LABOUR", tag="24-HOUR STRIKE", art=art_strike,
         head="General strike halts Italy's trains",
         body="Flights cancelled and rail lines disrupted across the country.", src="Unions · ANSA", status="CONFIRMED"),
    dict(n=12, region="OCEANIA", kicker="AUSTRALIA · WEATHER", tag="41.7°C", art=art_heat,
         head="Sydney bakes in first big heatwave",
         body="Total fire bans across Greater Sydney and Blue Mountains.", src="BoM · ABC", status="OFFICIAL"),
    dict(n=13, region="ASIA", kicker="RUSSIA · KAMCHATKA", tag="10 KM ASH", art=art_volcano,
         head="Shiveluch volcano blasts ash 10 km up",
         body="Plume drifts 120 km east after months of unrest.", src="KVERT", status="OFFICIAL"),
    dict(n=14, region="AMERICAS", kicker="CUBA · AIRSPACE", tag="LEAFLETS", art=art_leaflets,
         head="Plane showers Havana with leaflets",
         body="Calls for free elections; Havana scrambles a fighter jet.", src="AP · Cuban gov't", status="CONFIRMED"),
    dict(n=15, region="EUROPE", kicker="RUSSIA · NUCLEAR", tag="5 DEAD", art=art_sarov,
         head="Five die in accident at Sarov nuclear site",
         body="Fire during planned work; no radiation leak.", src="Rosatom · Reuters", status="OFFICIAL"),
]
GY0 = 460
gh = 148
gw = (W - 2 * M - 5 * 8) / 6
for k, st in enumerate(GRID):
    row, col = divmod(k, 6)
    x0 = M + col * (gw + 8)
    y0 = GY0 + row * (gh + 8)
    x1, y1 = x0 + gw, y0 + gh
    rect(x0, y0, x1, y1, fill=CARD, outline=RULE, width=1)
    draw_art(st["art"], x0 + 1, y0 + 1, gw - 2, 56)
    num_badge(x0 + 12, y0 + 12, st["n"], r=9)
    corner_tag(x1 - 1, y0 + 1, st["tag"], fill=(20, 20, 26))
    rect(x0, y0 + 57, x1, y0 + 59, fill=REGION[st["region"]])
    text(x0 + 7, y0 + 64, st["kicker"], F("sans_xb", 7.8), REGION[st["region"]])
    yy = para(x0 + 7, y0 + 75, st["head"], F("serif_b", 14.2), gw - 13, 14.6, INK, 2)
    para(x0 + 7, yy + 2, st["body"], F("sans", 9.6), gw - 13, 11.4, INK2, int((y1 - 15 - yy - 2) // 11.4))
    text(x0 + 7, y1 - 12, st["src"], F("sans_m", 7.4), MUTED)
    status_pill(x1 - 5, y1 - 14, st["status"])

# ---- map
MY0 = GY0 + 2 * (gh + 8) + 2  # 774
MY1 = 978
MX0, MX1 = M, 352
rect(MX0, MY0, MX1, MY1, fill=CARD, outline=RULE, width=1)
text(MX0 + 9, MY0 + 7, "WHERE IT HAPPENED", F("sans_xb", 10), INK)
text(MX0 + 128, MY0 + 7, "· PINS = STORIES 1–15", F("sans_b", 10), RED)
mx0, my0, mx1, my1 = MX0 + 6, MY0 + 24, MX1 - 6, MY1 - 20
def proj(lon, lat):
    # equirectangular, longitudes -168..190, latitudes 76..-50, gently stretched to fill the panel
    return (mx0 + (lon + 168) / 358 * (mx1 - mx0), my0 + (76 - lat) / 126 * (my1 - my0))


LAND = (228, 220, 198)
COAST = (176, 166, 140)
EURASIA = [
    (-9, 37), (-9, 43), (-1.5, 43.5), (-4.5, 48.5), (-1, 49.5), (2, 51), (4.5, 52.5), (8, 53.5), (8.5, 57),
    (10.5, 57.7), (10.5, 55), (12.5, 54.5), (14, 54), (19, 54.5), (21, 55), (21.5, 57.5), (24, 59.5), (29, 60),
    (23, 60.3), (21.5, 61), (21.5, 63.5), (25, 65), (22, 65.8), (17.5, 62.5), (18.5, 60), (16.5, 57), (14, 55.5),
    (12.5, 56), (11, 58.5), (8, 58), (5, 59), (5, 62), (10, 64), (14, 67.5), (19, 70), (25, 71), (31, 70),
    (40, 67), (44, 68), (54, 69), (60, 69), (68, 72), (73, 72), (80, 73), (87, 75), (100, 76), (113, 74),
    (125, 73), (140, 72), (150, 71), (160, 70), (170, 70), (180, 68.5), (188, 66), (178, 64.5), (170, 60),
    (163, 59.5), (162, 56), (156.5, 51), (156, 57), (160, 61), (155, 59), (142, 59), (137, 54), (141, 52.5),
    (140, 48), (135, 43), (130, 42.5), (129.5, 35.5), (126.5, 34.5), (126, 37.5), (124.5, 39.8), (121, 40.8),
    (122, 39), (119, 37.2), (122.5, 37), (120, 35.5), (121.8, 31.5), (122, 29), (119.5, 25.5), (116, 22.8),
    (111, 21.5), (108.5, 21.5), (106, 18.5), (109, 12.5), (105, 8.8), (102, 12.8), (100.5, 13.5), (100, 9),
    (103.5, 1.3), (101, 3), (98.3, 8), (98.5, 13.5), (97.5, 16.5), (94.5, 16), (94, 19), (92, 21.5), (89, 21.8),
    (86.5, 20), (80.2, 15.5), (80, 10), (77.5, 8), (76, 10), (73.5, 16), (72.8, 21), (70, 21), (68, 23.5),
    (66.5, 25.3), (61, 25.2), (57.3, 25.8), (56.4, 27), (52, 27.8), (50, 30), (48, 29.8), (48.5, 28),
    (50.8, 24.7), (51.6, 25.9), (52, 24), (56, 24.5), (56.4, 26.3), (57.8, 23.5), (59.8, 22.5), (57.8, 19),
    (55, 17), (52, 15.5), (45, 12.8), (43.3, 12.6), (42.5, 16), (39, 21.5), (35, 28), (34.6, 29.5), (32.5, 30),
    (34, 31.2), (35.5, 33.8), (36, 36.5), (32, 36.2), (30, 36.2), (27, 37.5), (26.3, 40), (29, 41), (28, 41.5),
    (26, 40.8), (23, 40.4), (24, 38), (22.5, 36.5), (21, 38.5), (19.4, 40.4), (19.5, 42), (16, 43.5), (13.7, 45.5),
    (12.3, 45.3), (12.5, 44), (16, 41.4), (18.5, 40.2), (16, 38), (15.7, 40), (12.2, 41.8), (10.5, 43),
    (9, 44.4), (7.5, 43.8), (3.2, 43.3), (3, 42), (0.8, 41), (-0.3, 39.4), (0, 38.7), (-2, 36.7), (-5.5, 36)]
AFRICA = [
    (-17, 21), (-17, 14.7), (-15, 11), (-13, 8), (-8, 4.5), (-2, 5), (2, 6.2), (8.5, 4.5), (9.6, 3), (9.5, -1),
    (12, -5), (13.5, -11), (11.8, -17), (14.5, -23), (17, -29), (18.5, -34), (20, -34.8), (25.5, -34),
    (28, -32.5), (32.5, -28.5), (32.8, -25.8), (35.5, -24), (35, -20), (40, -16), (40.5, -11), (39.5, -6),
    (41, -1.8), (43.5, 1), (48, 5), (51, 10.4), (51.3, 11.8), (44, 10.5), (43.3, 11.8), (42.5, 13), (39, 16),
    (37.5, 18), (36.8, 22), (35, 24), (33.5, 27.3), (32.5, 29.8), (32.3, 31.2), (29, 30.9), (25, 31.7),
    (20, 30.9), (19, 30.3), (15.5, 31.5), (11.5, 33), (10.2, 34.2), (11, 37), (9.5, 37.3), (3, 36.8),
    (-1, 35.2), (-5.9, 35.8), (-9.3, 32.5), (-9.8, 29.6), (-13, 27.6), (-14.5, 26), (-16, 23.8)]
N_AMERICA = [
    (-168, 65.6), (-162, 66.5), (-163, 70), (-156.5, 71.3), (-140, 69.6), (-129, 70), (-115, 68.8), (-105, 68),
    (-95, 71.8), (-90, 69), (-82, 67), (-86, 63), (-94, 59), (-92.5, 57), (-85, 55.2), (-82, 52.5), (-79, 54.5),
    (-77, 60), (-78, 62.3), (-72, 61.8), (-69, 58.8), (-64.5, 60.3), (-61.5, 56), (-56, 52), (-59, 47.8),
    (-64.5, 48.5), (-66, 45), (-70, 43.8), (-70, 41.6), (-74, 40.6), (-76, 38), (-75.7, 35.2), (-78, 33.8),
    (-81.2, 31.5), (-80.1, 26.7), (-80.8, 25.2), (-82.7, 28), (-84, 30), (-89, 30.2), (-90, 29), (-94, 29.6),
    (-97.2, 27.6), (-97.7, 21.8), (-95, 18.6), (-91, 18.5), (-90.4, 21), (-87, 21.5), (-88, 16), (-83.3, 15.1),
    (-83.6, 11), (-81.5, 8.7), (-79.5, 9.6), (-77.3, 8.4), (-78.4, 7.4), (-80.5, 7.3), (-83, 8.3), (-85.7, 10.2),
    (-87.5, 13.1), (-91.5, 14), (-94.5, 16.1), (-96.5, 15.7), (-101.5, 17.6), (-105.5, 20.5), (-105.3, 23),
    (-110, 26.8), (-112.5, 29.5), (-114.7, 31.6), (-112.2, 28.8), (-110, 24), (-112, 24.7), (-114.5, 27.8),
    (-117.1, 32.5), (-120.6, 34.5), (-122.5, 37.5), (-124.3, 40.3), (-124, 46), (-124.7, 48.4), (-127.7, 50.5),
    (-131, 54.3), (-136, 58.2), (-140, 59.7), (-145, 60.3), (-151, 59.2), (-154, 57), (-158.5, 56), (-164, 54.5),
    (-158, 58.5), (-162, 60), (-165, 62.5), (-161, 64.3), (-166, 64.6)]
S_AMERICA = [
    (-77.3, 8.4), (-75.5, 10.5), (-72, 12), (-67, 10.6), (-62, 10.6), (-60, 8.5), (-57, 6), (-52, 4.9), (-50, 1.8),
    (-49.5, -0.5), (-44.5, -2.5), (-39.5, -3), (-35, -5.4), (-35, -9), (-37.5, -12.5), (-39, -17.5),
    (-40.5, -21.5), (-43, -23), (-48, -25.6), (-48.7, -28.5), (-53, -33.6), (-55, -34.8), (-58.3, -34.5),
    (-57, -36.5), (-58, -38.6), (-62, -39), (-62.3, -41), (-65, -41), (-64.5, -42.8), (-67.5, -46), (-66, -47.6),
    (-69, -51), (-68.3, -52.4), (-70, -53), (-74.5, -52.5), (-75.5, -47), (-73.5, -41.5), (-73.5, -37),
    (-71.4, -32.5), (-71.5, -28), (-70.1, -18.3), (-75, -15.4), (-78.5, -8.4), (-81.2, -5.5), (-80, -2.5),
    (-80.3, 0.8), (-78.8, 1.8), (-77.3, 3.8), (-77.5, 6.6)]
AUSTRALIA = [
    (114, -22), (114.2, -26.3), (115, -30), (115, -34), (117.9, -35.1), (123.5, -33.9), (126, -32.3),
    (131.1, -31.5), (134.2, -32.6), (137.8, -35.6), (138.5, -34.5), (139.6, -37.4), (143.5, -38.8), (146.3, -39),
    (150, -37.5), (150.9, -34.5), (153.6, -28.5), (153, -25.3), (149.6, -22.4), (146.3, -19), (145.3, -15),
    (142.5, -10.7), (141.6, -12.9), (141.5, -17), (140, -17.7), (136.9, -15.9), (135.6, -14.8), (136.8, -12.2),
    (132.6, -11.5), (130.1, -12.9), (129.4, -14.9), (126.1, -14.1), (122.3, -17.2), (121, -19.5), (117, -20.6)]
ISLANDS = [
    [(-45, 60), (-38, 65.5), (-22, 70.5), (-18, 76), (-35, 83), (-60, 82), (-73, 78), (-58, 75), (-53, 69)],  # Greenland
    [(-24, 65.5), (-14, 66), (-14, 64.5), (-22, 63.5)],  # Iceland
    [(-5.7, 50), (1.4, 51.2), (0, 53.5), (-2, 55.8), (-5, 58.6), (-6.2, 56.5), (-3, 54.5), (-4.6, 52.8)],  # GB
    [(-10, 51.6), (-6, 52.2), (-6, 55.2), (-10, 54.2)],  # Ireland
    [(130.2, 31.2), (132, 33.8), (135, 33.6), (139.8, 35), (141, 38.2), (141.8, 41.4), (140, 40.5),
     (139.2, 38), (136.5, 36.8), (133, 35.4), (130.8, 34)],  # Honshu/Kyushu
    [(140.2, 41.5), (145.5, 43.3), (144, 44.2), (141.5, 45.5)],  # Hokkaido
    [(95.2, 5.6), (98.5, 3.5), (104.5, -2.5), (106, -5.8), (101.5, -3.5), (97, 1.5)],  # Sumatra
    [(105.5, -6.8), (114.5, -7.7), (114.4, -8.8), (108, -7.8)],  # Java
    [(109, 1.8), (113.5, 4.5), (116.8, 7), (119, 5), (117.5, 0.8), (116, -3.8), (110.5, -3), (109.5, -0.5)],  # Borneo
    [(119.5, 1), (121, 1.3), (125, 1.5), (121.5, -1), (123, -5.3), (120.5, -5.5), (119, -3)],  # Sulawesi
    [(131, -1.2), (135, -3.3), (138, -1.6), (141, -2.6), (145.5, -4.5), (147.8, -6.5), (150.5, -10.6),
     (146, -8.6), (143, -9.2), (141, -9.1), (138, -8.3), (137.5, -5), (133, -4)],  # New Guinea
    [(120.5, 18.5), (122.3, 18.4), (124, 12.5), (126.5, 7.2), (125.5, 6), (122, 7), (121, 13.8), (120, 16)],  # Philippines
    [(120.2, 23), (121.9, 25.2), (121, 22)],  # Taiwan
    [(79.8, 9.8), (81.9, 7.4), (80.6, 6)],  # Sri Lanka
    [(44, -25), (47.2, -24.8), (50.5, -15.5), (49.3, -12), (44.3, -16.2)],  # Madagascar
    [(-85, 21.9), (-82, 23.2), (-77, 21.6), (-74.2, 20.2), (-77.5, 19.9), (-80.6, 21.8)],  # Cuba
    [(172.6, -34.4), (178.5, -37.7), (175, -41.5), (166.5, -46.2), (168.3, -46.6), (174.3, -41.8),
     (174.6, -38.5)],  # New Zealand
    [(140, 46.5), (143.5, 53.5), (142.5, 54.3), (142, 51.8)],  # Sakhalin
]
LAKES = [
    [(28, 41.2), (28, 43.5), (30, 45.5), (33, 46), (36, 45.3), (39, 47), (38, 44.6), (41.5, 41.5), (36, 41.7),
     (31, 41.1)],  # Black Sea
    [(47, 45), (49.5, 46.5), (53, 47), (54, 44.5), (51, 42.5), (52.8, 41.8), (54, 37.5), (50, 37), (49, 38.5),
     (49.5, 40.5), (47.5, 42.5)],  # Caspian
]
SEA = (206, 224, 236)
_before_map = img.copy()
rect(mx0, my0, mx1, my1, fill=SEA)
for lon in range(-150, 181, 30):
    x_, _ = proj(lon, 0)
    line([(x_, my0), (x_, my1)], (196, 214, 228), 0.6)
for lat in (60, 30, 0, -30):
    _, y_ = proj(0, lat)
    line([(mx0, y_), (mx1, y_)], (196, 214, 228), 0.6)
for c in [EURASIA, AFRICA, N_AMERICA, S_AMERICA, AUSTRALIA] + ISLANDS:
    poly([proj(lo, la) for lo, la in c], fill=LAND, outline=COAST, width=0.5)
for c in LAKES:
    poly([proj(lo, la) for lo, la in c], fill=SEA, outline=COAST, width=0.5)
_box = (s(mx0), s(my0), s(mx1), s(my1))
_panel = img.crop(_box)
img.paste(_before_map)
img.paste(_panel, _box[:2])
del _before_map, _panel

PINS = [(1, 30.5, 50.4), (2, 56.3, 26.6), (3, 140.7, -2.5), (4, -77.0, 38.9), (5, 127.0, 37.5), (6, 72.9, 19.0),
        (7, 34.4, 31.4), (8, 11.0, 35.5), (9, 126.9, 37.6), (10, -76.8, 39.0), (11, 12.5, 41.9), (12, 151.2, -33.9),
        (13, 161.4, 56.6), (14, -82.4, 23.1), (15, 43.3, 54.9)]
# nudge overlapping pins so every number reads
NUDGE = {4: (-6, -8), 10: (6, 4), 5: (-7, 2), 9: (7, -6), 1: (-2, -4), 15: (4, 2), 11: (-4, 3), 8: (2, 6),
         7: (3, 2), 2: (2, 2)}
for n, lon, lat in PINS:
    px, py = proj(lon, lat)
    dx, dy = NUDGE.get(n, (0, 0))
    num_badge(px + dx, py + dy, n, r=6.6, fill=RED if n <= 3 else NAVY2)
legend_x = MX0 + 9
for name in ["EUROPE", "MIDDLE EAST", "ASIA", "AMERICAS", "AFRICA", "OCEANIA", "MARKETS"]:
    rect(legend_x, MY1 - 13, legend_x + 7, MY1 - 6, fill=REGION[name])
    lbl = name.title().replace("East", "East")
    text(legend_x + 10, MY1 - 15, lbl, F("sans_m", 8), INK2)
    legend_x += tw(lbl, F("sans_m", 8)) + 15

# ---- also on Friday
AX0, AX1 = 362, W - M
rect(AX0, MY0, AX1, MY1, fill=NAVY)
text(AX0 + 10, MY0 + 8, "ALSO ON FRIDAY 4 DECEMBER", F("sans_xb", 11), GOLD)
text(AX1 - 10, MY0 + 9, "stories 16–38", F("sans_m", 9.5), (180, 190, 214), anchor="ra")
ALSO = [
    ("Lebanon", "Hezbollah backers block Beirut roads"),
    ("Senegal", "100+ missing after pirogue capsizes"),
    ("Paris", "Europe to step up shadow-fleet checks"),
    ("Austria", "Conscription rises from 6 to 9 months"),
    ("Uzbekistan", "President's daughter leads ruling party"),
    ("Philippines", "VP Sara Duterte testifies at trial"),
    ("Myanmar", "Monks march against ICJ genocide ruling"),
    ("Japan", "Kobe court backs a same-sex marriage"),
    ("Okinawa", "US forces set curfew after killing case"),
    ("Hong Kong", "Life terms over Abby Choi's murder"),
    ("Ukraine", "Kyiv says it hit Russian explosives plant"),
    ("Madagascar", "Arrest order for ex-leader Rajoelina"),
    ("DR Congo", "Fighting goes on a year after peace deal"),
    ("Uruguay", "Mercosur leaders meet in Montevideo"),
    ("France", "Police detain Swedish writer Andreas Malm"),
    ("Spain", "Capsized tanker towed in to drain fuel"),
    ("USA", "Report: China-linked hackers used AI"),
    ("USA", "Supreme Court rejects vaccine appeal"),
    ("Texas", "Gunman wounds 4 deputies; child dies"),
    ("Syria", "Israel says it killed 6 gunmen in Daraa"),
    ("Chess", "Game 9 drawn; Sindarov leads 5½–3½"),
    ("Cricket", "Pretorius, 20, has 100s in all formats"),
    ("Faith", "Hanukkah begins at sundown"),
]
colw = (AX1 - AX0 - 20) / 2
f_place = F("sans_b", 9.6)
f_item = F("sans", 9.6)
for i, (place, item) in enumerate(ALSO):
    c, r_ = divmod(i, 12)
    xx = AX0 + 10 + c * colw
    yy = MY0 + 28 + r_ * 14.6
    text(xx, yy, str(16 + i), F("sans_xb", 9.6), GOLD)
    text(xx + 17, yy, place, f_place, (255, 255, 255))
    ix = xx + 17 + tw(place, f_place) + 5
    room = colw - (ix - xx) - 8
    it = item
    if tw(it, f_item) > room:
        print("warning: also-item truncated:", item)
    while tw(it, f_item) > room and len(it) > 4:
        it = it[:-2].rstrip() + "…"
        it = it.replace("……", "…")
    text(ix, yy, it, f_item, (214, 222, 238))

# ---- footer: date check and legend
FY = MY1 + 6
rect(M, FY, W - M, FY + 19, fill=(253, 236, 236), outline=(232, 180, 180), width=1)
text(M + 7, FY + 4.5, "DATE CHECK", F("sans_xb", 8.8), RED)
text(M + 72, FY + 4.5,
     "Every story above happened or was first reported on Friday 4 Dec 2026. Left out as earlier news: the 2–3 Dec "
     "Kyiv strikes themselves, Jensen Huang's Senate hearing (3 Dec).",
     F("sans_m", 8.6), INK2)
ly = FY + 23
lx = M
for lab, expl in [("OFFICIAL", "authority's own figures"), ("CONFIRMED", "two or more outlets"),
                  ("REPORTED", "one source's account")]:
    status_pill(lx + tw(lab, F("sans_b", 7.5)) + 9, ly, lab)
    text(lx + tw(lab, F("sans_b", 7.5)) + 14, ly + 1, expl, F("sans", 8.4), INK2)
    lx += tw(lab, F("sans_b", 7.5)) + 24 + tw(expl, F("sans", 8.4))
text(W - M, ly + 1, "Drawn illustrations, not photos  ·  times are local", F("sans", 8.4), MUTED, anchor="ra")

out = img.resize((W, H), Image.LANCZOS)
out.save("entry.png", optimize=True)
print("wrote entry.png")
