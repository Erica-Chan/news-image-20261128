#!/usr/bin/env python3
"""Render the 28 November 2026 world-news broadsheet: 40 stories, 10 regions.

Draws every scene procedurally with PIL from the story data beside it and
writes entry.png (1024x1024). Scenes work in their own local coordinates:
each receives a fresh drawing surface of its box size, so a scene never has
to know where on the page it lands.
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
STORY = json.load(open(os.path.join(HERE, "stories.json")))

W, H = 1024, 1024
PAPER = (246, 241, 230)
INK = (26, 26, 26)
RED = (179, 35, 27)
BLUE = (31, 78, 121)
TEAL = (14, 92, 96)
GOLD = (176, 124, 24)
GREY = (110, 108, 100)
LIGHT = (233, 226, 210)

FONTDIR = "/usr/share/fonts/truetype/dejavu"
def load(name, size):
    return ImageFont.truetype(os.path.join(FONTDIR, name), size)
T_MAST = load("DejaVuSerif-Bold.ttf", 58)
T_DATE = load("DejaVuSans-Bold.ttf", 20)
T_SUB = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf", 19)
T_TINY = load("DejaVuSans.ttf", 12)
T_LEADH = load("DejaVuSerif-Bold.ttf", 23)
T_LEADD = load("DejaVuSans.ttf", 14)
T_KICK = load("DejaVuSans-Bold.ttf", 11)
T_MIDH = load("DejaVuSerif-Bold.ttf", 14)
T_MIDD = load("DejaVuSans.ttf", 11)
T_ALSO = load("DejaVuSans.ttf", 11)
T_ALSOH = load("DejaVuSans-Bold.ttf", 12)
T_CHIP = load("DejaVuSans-Bold.ttf", 11)
T_FOOT = load("DejaVuSans.ttf", 11)
T_FOOTB = load("DejaVuSans-Bold.ttf", 11)
T_MAP = load("DejaVuSans-Bold.ttf", 10)
T_TL = load("DejaVuSans.ttf", 10)

def wrap_text(d, s, fnt, width):
    """Greedy word wrap to a pixel width; returns the lines."""
    out, cur = [], ""
    for word in s.split(" "):
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out

def put_text(d, xy, s, fnt, fill=INK, anchor="la"):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)

def put_centred(d, cx, y, s, fnt, fill=INK):
    d.text((cx, y), s, font=fnt, fill=fill, anchor="ma")

def grad(d, box, top, bottom):
    x0, y0, x1, y1 = box
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / n
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)

def disc(d, cx, cy, r, color=(250, 196, 66)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)

def puff(d, x, y, s, color=(255, 255, 255)):
    d.ellipse([x, y, x + 46 * s, y + 16 * s], fill=color)
    d.ellipse([x + 10 * s, y - 8 * s, x + 40 * s, y + 12 * s], fill=color)
    d.ellipse([x + 26 * s, y - 4 * s, x + 58 * s, y + 14 * s], fill=color)

def blocks(d, x, ybase, widths, heights, color, win=(250, 220, 130)):
    for w, h in zip(widths, heights):
        d.rectangle([x, ybase - h, x + w, ybase], fill=color)
        for wy in range(ybase - h + 6, ybase - 4, 12):
            for wx in range(x + 4, x + w - 4, 10):
                if (wx * 7 + wy * 3) % 11 < 6:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=win)
        x += w + 3

def fume(d, x, y, r, color=(90, 88, 84)):
    for dx, dy, rr in [(0, 0, r), (-r, -r * 0.7, r * 0.75),
                       (r * 0.8, -r * 1.1, r * 0.6)]:
        d.ellipse([x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr],
                  fill=color)

def blaze(d, x, y, s):
    d.polygon([(x, y - 22 * s), (x - 12 * s, y + 4 * s), (x + 12 * s, y + 4 * s)],
              fill=(235, 110, 20))
    d.polygon([(x, y - 12 * s), (x - 7 * s, y + 4 * s), (x + 7 * s, y + 4 * s)],
              fill=(250, 196, 66))

def waves(d, box, color=(38, 110, 150)):
    d.rectangle(box, fill=color)
    x0, y0, x1, y1 = box
    for wy in range(y0 + 8, y1, 12):
        for wx in range(x0, x1, 34):
            d.arc([wx, wy, wx + 22, wy + 10], 200, 340, fill=(210, 235, 245), width=2)

def star(d, cx, cy, r, color):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)

# ---------------------------------------------------------------- scenes
# Each scene draws inside its own box: w is the box width, h its height.
def sc_kunar(d, w, h):
    grad(d, (0, 0, w, h), (232, 196, 130), (210, 160, 100))
    disc(d, 30, 24, 15, (255, 225, 150))
    d.polygon([(0, h), (60, 62), (120, 88), (180, 58), (250, 92),
               (w, 76), (w, h)], fill=(146, 118, 82))
    d.polygon([(60, 62), (78, 76), (44, 78)], fill=(245, 240, 228))
    d.rectangle([30, h - 44, 150, h], fill=(196, 178, 140))
    d.rectangle([30, h - 52, 150, h - 44], fill=(150, 40, 32))
    for wx in range(42, 146, 20):
        d.rectangle([wx, h - 34, wx + 10, h - 20], fill=(60, 70, 90))
    fume(d, 210, 30, 16, (70, 66, 60))
    blaze(d, 210, 62, 1.3)
    d.polygon([(186, h), (210, h - 34), (234, h)], fill=(90, 84, 76))

def sc_drones(d, w, h):
    grad(d, (0, 0, w, h), (16, 22, 48), (64, 52, 96))
    for sx, sy in [(30, 14), (120, 30), (210, 12), (260, 34), (70, 44)]:
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    disc(d, 250, 26, 13, (235, 225, 200))
    for mx, my, ln in [(40, 20, 70), (150, 10, 90), (230, 44, 60)]:
        d.line([(mx, my), (mx + ln * 0.6, my + ln)], fill=(250, 180, 60), width=3)
        d.ellipse([mx + ln * 0.6 - 4, my + ln - 4, mx + ln * 0.6 + 4, my + ln + 4],
                  fill=(255, 120, 30))
    blocks(d, 6, h, [46, 34, 58, 40, 52], [52, 78, 44, 66, 58],
           (12, 12, 22), win=(250, 200, 90))
    for dx, dy in [(90, 58), (190, 40)]:
        d.ellipse([dx - 10, dy - 3, dx + 10, dy + 3], fill=(200, 200, 205))
        d.line([(dx - 14, dy), (dx + 14, dy)], fill=(160, 160, 165), width=2)

def sc_taiwan(d, w, h):
    grad(d, (0, 0, w, h), (150, 200, 235), (210, 232, 245))
    puff(d, 20, 16, 0.8)
    puff(d, 130, 34, 0.6)
    cx = int(w * 0.62)
    for i, ww in enumerate([86, 70, 56, 42]):
        d.rectangle([cx - ww // 2, 24 + i * 16, cx + ww // 2,
                     42 + i * 16], fill=(40, 90, 130))
    d.rectangle([cx - 4, 12, cx + 4, 26], fill=(40, 90, 130))
    d.rectangle([cx - 26, h - 26, cx + 26, h], fill=(90, 100, 110))
    d.rectangle([14, h - 36, 58, h - 6], fill=(176, 124, 24))
    d.rectangle([20, h - 42, 52, h - 36], fill=(140, 96, 16))
    d.rectangle([30, h - 54, 42, h - 42], fill=(255, 255, 255))
    d.line([(32, h - 48), (40, h - 44)], fill=RED, width=2)
    disc(d, 220, 22, 12, (200, 60, 50))

def sc_victoria(d, w, h):
    grad(d, (0, 0, w, h), (170, 205, 235), (215, 232, 245))
    puff(d, 16, 12, 0.8)
    d.rectangle([30, h - 52, 170, h - 8], fill=(210, 200, 175))
    for cx in range(44, 168, 18):
        d.rectangle([cx, h - 52, cx + 8, h - 8], fill=(150, 140, 118))
    d.polygon([(26, h - 52), (100, h - 66), (174, h - 52)], fill=(176, 124, 24))
    d.line([(100, 6), (100, 22)], fill=INK, width=2)
    d.polygon([(100, 6), (116, 10), (100, 14)], fill=(31, 78, 121))
    d.rectangle([180, h - 34, 216, h - 6], fill=(31, 78, 121))
    d.rectangle([186, h - 40, 210, h - 34], fill=(20, 58, 96))
    d.rectangle([194, h - 52, 202, h - 40], fill=(255, 255, 255))

def sc_blackfriday(d, w, h):
    grad(d, (0, 0, w, h), (250, 220, 140), (240, 190, 110))
    disc(d, 220, 22, 14)
    d.rectangle([24, 30, 216, h - 6], fill=(150, 40, 32))
    d.rectangle([24, 30, 216, 56], fill=(120, 28, 22))
    put_centred(d, 120, 34, "SALE", load("DejaVuSans-Bold.ttf", 18),
                (255, 220, 80))
    d.rectangle([40, h - 30, 96, h - 6], fill=(210, 190, 150))
    d.rectangle([120, h - 30, 176, h - 6], fill=(210, 190, 150))
    for bx, col in [(190, (31, 78, 121)), (214, (176, 124, 24))]:
        d.polygon([(bx, h - 26), (bx + 8, h - 34), (bx + 26, h - 34),
                   (bx + 34, h - 26), (bx + 30, h - 2), (bx + 4, h - 2)],
                  fill=col)
        d.arc([bx + 10, h - 44, bx + 24, h - 30], 180, 360, fill=INK, width=2)

def sc_gulf(d, w, h):
    grad(d, (0, 0, w, int(h * 0.45)), (250, 178, 90), (232, 120, 60))
    disc(d, int(w * 0.8), 26, 18)
    waves(d, (0, int(h * 0.45), w, h))
    tx, ty = 18, int(h * 0.52)
    d.polygon([(tx, ty), (tx + 150, ty), (tx + 138, ty + 26), (tx + 10, ty + 26)],
              fill=(120, 32, 28))
    d.rectangle([tx + 8, ty - 22, tx + 46, ty], fill=(210, 210, 205))
    d.rectangle([tx + 52, ty - 16, tx + 96, ty], fill=(40, 90, 120))
    nx, ny = 130, int(h * 0.46)
    d.polygon([(nx, ny), (nx + 90, ny), (nx + 80, ny + 16), (nx + 8, ny + 16)],
              fill=(90, 100, 110))
    d.rectangle([nx + 20, ny - 12, nx + 44, ny], fill=(70, 80, 90))
    star(d, 60, 34, 10, (250, 196, 66))

def sc_myanmar(d, w, h):
    grad(d, (0, 0, w, h), (226, 214, 190), (190, 170, 140))
    d.polygon([(20, h - 40), (110, h - 40), (130, h - 22),
               (130, h), (0, h)], fill=(150, 120, 84))
    d.rectangle([30, h - 40, 100, h - 30], fill=(120, 40, 32))
    for rx, ry, rw in [(140, h - 26, 18), (164, h - 16, 14),
                       (118, h - 12, 12)]:
        d.rectangle([rx, ry, rx + rw, ry + 8], fill=(100, 92, 82))
    fume(d, 70, 12, 11, (105, 100, 92))
    fume(d, 150, 20, 9, (95, 90, 82))
    for i, col in enumerate([(200, 60, 50), (250, 196, 66), (31, 78, 121)]):
        d.polygon([(150 + i * 16, 40), (164 + i * 16, 40),
                   (157 + i * 16, 54)], fill=col)

def sc_falklands(d, w, h):
    grad(d, (0, 0, w, int(h * 0.5)), (200, 220, 238), (170, 195, 220))
    waves(d, (0, int(h * 0.5), w, h), color=(52, 110, 140))
    rx = 30
    d.line([(rx, h - 6), (rx + 20, 18)], fill=(60, 60, 64), width=4)
    d.line([(rx + 60, h - 6), (rx + 40, 18)], fill=(60, 60, 64), width=4)
    d.rectangle([rx + 8, 12, rx + 52, 26], fill=(90, 90, 94))
    d.line([(rx + 30, 12), (rx + 30, -2)], fill=(60, 60, 64), width=3)
    gx, gy = 150, 22
    d.rectangle([gx, gy, gx + 44, gy + 10], fill=(120, 90, 50))
    d.rectangle([gx + 18, gy - 12, gx + 26, gy], fill=(90, 66, 36))
    d.ellipse([gx + 6, gy + 20, gx + 38, gy + 30], fill=(90, 66, 36))
    d.rectangle([16, h - 24, 116, h - 6], fill=RED)
    put_centred(d, 66, h - 21, "18 – 3", load("DejaVuSans-Bold.ttf", 13),
                (255, 255, 255))

def sc_kenya(d, w, h):
    grad(d, (0, 0, w, h), (240, 200, 140), (220, 170, 110))
    disc(d, 200, 20, 14, (255, 220, 140))
    d.rectangle([40, 40, 48, h - 10], fill=(90, 66, 36))
    d.ellipse([8, 22, 80, 44], fill=(90, 120, 60))
    d.rectangle([110, h - 44, 210, h], fill=(210, 200, 175))
    for cx in range(120, 206, 22):
        d.rectangle([cx, h - 44, cx + 10, h - 6], fill=(150, 140, 118))
    d.polygon([(106, h - 44), (160, h - 62), (214, h - 44)],
              fill=(176, 124, 24))
    d.rectangle([150, h - 20, 178, h - 12], fill=(120, 90, 50))

def sc_gaza(d, w, h):
    grad(d, (0, 0, w, h), (226, 214, 190), (190, 170, 140))
    blocks(d, 4, h, [40, 30, 46, 34, 40], [30, 42, 26, 36, 32],
           (120, 108, 88), win=(60, 55, 45))
    fume(d, 44, 8, 10, (105, 100, 92))
    fume(d, 120, 12, 9, (95, 90, 82))
    d.rectangle([100, h - 30, 160, h], fill=(240, 240, 235))
    d.rectangle([124, h - 28, 136, h - 12], fill=(200, 60, 50))
    d.rectangle([116, h - 24, 144, h - 16], fill=(200, 60, 50))

def sc_spain(d, w, h):
    grad(d, (0, 0, w, h), (250, 220, 140), (240, 190, 110))
    disc(d, 30, 22, 14)
    d.rectangle([60, h - 40, 140, h - 4], fill=(170, 30, 30))
    d.rectangle([68, h - 46, 132, h - 40], fill=(140, 20, 20))
    d.rectangle([92, h - 52, 108, h - 46], fill=(255, 255, 255))
    d.rectangle([60, h - 32, 140, h - 24], fill=(255, 204, 0))
    d.rectangle([60, h - 24, 140, h - 16], fill=(170, 30, 30))

def sc_markets(d, w, h):
    grad(d, (0, 0, w, h), (215, 230, 240), (185, 205, 225))
    pts = [(12, h - 22), (55, h - 40), (95, h - 30),
           (135, h - 52), (175, h - 62)]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(14, 92, 96), width=4)
    for px, ph in [(20, 18), (60, 30), (100, 24), (140, 44), (180, 56)]:
        d.rectangle([px, h - ph, px + 18, h], fill=(31, 78, 121))
    d.polygon([(175, h - 62), (163, h - 58), (171, h - 46)], fill=(14, 92, 96))
    put_text(d, (12, 8), "+1.6%", load("DejaVuSans-Bold.ttf", 15),
             fill=(14, 92, 96))

def sc_hierro(d, w, h):
    grad(d, (0, 0, w, int(h * 0.4)), (200, 220, 238), (170, 195, 220))
    disc(d, 30, 18, 13)
    waves(d, (0, int(h * 0.4), w, h))
    bx, by = 60, int(h * 0.55)
    d.polygon([(bx, by), (bx + 90, by), (bx + 78, by + 18), (bx + 10, by + 18)],
              fill=(200, 60, 50))
    d.rectangle([bx + 30, by - 14, bx + 56, by], fill=(255, 255, 255))
    d.ellipse([160, 30, 184, 54], fill=(255, 255, 255))
    d.ellipse([168, 38, 176, 46], fill=(38, 110, 150))

SCENES = {"kunar": sc_kunar, "drones": sc_drones, "taiwan": sc_taiwan,
          "victoria": sc_victoria, "blackfriday": sc_blackfriday,
          "gulf": sc_gulf, "myanmar": sc_myanmar,
          "falklands": sc_falklands, "kenya": sc_kenya,
          "gaza": sc_gaza, "spain": sc_spain,
          "markets": sc_markets, "hierro": sc_hierro}

def place(img, name, box):
    """Draw one scene into its own surface, then paste it in place."""
    x0, y0, x1, y1 = box
    tmp = Image.new("RGB", (x1 - x0, y1 - y0), PAPER)
    td = ImageDraw.Draw(tmp)
    SCENES[name](td, x1 - x0, y1 - y0)
    img.paste(tmp, (x0, y0))
    ImageDraw.Draw(img).rectangle(box, outline=INK, width=1)

# ------------------------------------------------------- simplified world map
LAND = [
    # North America
    [(0.03, 0.10), (0.10, 0.05), (0.20, 0.06), (0.27, 0.12), (0.24, 0.20),
     (0.20, 0.26), (0.16, 0.34), (0.12, 0.42), (0.08, 0.36), (0.05, 0.26),
     (0.02, 0.18)],
    # South America
    [(0.22, 0.48), (0.28, 0.44), (0.33, 0.48), (0.34, 0.58), (0.30, 0.72),
     (0.27, 0.84), (0.25, 0.72), (0.22, 0.58)],
    # Europe
    [(0.44, 0.10), (0.50, 0.06), (0.57, 0.08), (0.58, 0.14), (0.54, 0.20),
     (0.48, 0.20), (0.44, 0.16)],
    # Africa
    [(0.46, 0.30), (0.53, 0.28), (0.60, 0.32), (0.62, 0.42), (0.58, 0.56),
     (0.54, 0.66), (0.50, 0.58), (0.46, 0.44)],
    # Asia
    [(0.60, 0.08), (0.72, 0.04), (0.86, 0.06), (0.95, 0.12), (0.92, 0.22),
     (0.84, 0.26), (0.80, 0.34), (0.74, 0.44), (0.70, 0.38), (0.66, 0.30),
     (0.60, 0.22)],
    # SE Asia islands
    [(0.78, 0.48), (0.82, 0.46), (0.84, 0.52), (0.80, 0.54)],
    # Australia / Oceania
    [(0.82, 0.62), (0.90, 0.60), (0.94, 0.66), (0.90, 0.74), (0.84, 0.72)],
]

def render_map(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(214, 228, 238))
    d.rectangle(box, outline=(120, 140, 155), width=1)
    mw, mh = x1 - x0, y1 - y0
    for poly in LAND:
        pts = [(x0 + px * mw, y0 + py * mh) for px, py in poly]
        d.polygon(pts, fill=(232, 222, 196), outline=(150, 140, 115))
    d.line([(x0, y0 + mh * 0.5), (x1, y0 + mh * 0.5)], fill=(170, 190, 205), width=1)
    for gx in [0.25, 0.5, 0.75]:
        d.line([(x0 + mw * gx, y0), (x0 + mw * gx, y1)], fill=(190, 205, 215), width=1)
    for pin in STORY["pins"]:
        px, py = x0 + pin["x"] * mw, y0 + pin["y"] * mh
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=2)
        put_text(d, (px, py - 1), str(pin["n"]), T_MAP, fill=(255, 255, 255),
                 anchor="mm")
        put_text(d, (px + pin.get("lx", 11), py + pin.get("ly", -6)), pin["label"],
                 T_MAP, fill=INK)
    put_text(d, (x0 + 6, y0 + 4), "THE WORLD — 10 PINS", T_MAP, fill=BLUE)

# ------------------------------------------------------------------ layout
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 26
    CW = W - 2 * M  # 972
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=2)
    d.rectangle([12, 12, W - 13, H - 13], outline=GREY, width=1)

    # masthead
    y = 20
    put_centred(d, W // 2, y, STORY["title"], T_MAST, INK)
    y = 82
    put_text(d, (M, y), "40 STORIES · 10 REGIONS", T_DATE, fill=RED)
    put_centred(d, W // 2, y, STORY["date"].upper(), T_DATE, INK)
    put_text(d, (W - M, y), "NEWS TO 23:59 UTC", T_DATE, fill=RED, anchor="ra")
    y = 108
    d.line([(M, y), (W - M, y)], fill=RED, width=3)
    y = 116
    put_centred(d, W // 2, y, STORY["subhead"], T_SUB, INK)
    # numbers strip
    y = 142
    nums = STORY["numbers"]
    bw = (CW - 4 * 6) // 5
    for i, (lab, val) in enumerate(nums):
        x = M + i * (bw + 6)
        d.rectangle([x, y, x + bw, y + 34], outline=INK, width=1)
        d.rectangle([x, y, x + bw, y + 34], fill=LIGHT)
        put_centred(d, x + bw // 2, y + 2, lab, T_TINY, GREY)
        put_centred(d, x + bw // 2, y + 14, val, load("DejaVuSans-Bold.ttf", 19), INK)
    # leads
    y = 188
    lw = (CW - 2 * 12) // 3
    for i, lead in enumerate(STORY["leads"]):
        x = M + i * (lw + 12)
        put_text(d, (x, y), lead["kicker"], T_KICK, fill=RED)
        iy = y + 16
        place(img, lead["scene"], (x, iy, x + lw, iy + 150))
        hy = iy + 158
        for li, line in enumerate(wrap_text(d, lead["headline"], T_LEADH, lw)):
            put_text(d, (x, hy + li * 25), line, T_LEADH, INK)
        dy = hy + 25 * len(wrap_text(d, lead["headline"], T_LEADH, lw)) + 2
        for li, line in enumerate(wrap_text(d, lead["deck"], T_LEADD, lw)):
            put_text(d, (x, dy + li * 17), line, T_LEADD, GREY)
    # region chips
    y = 462
    chips = STORY["regions"]
    widths = [d.textlength(c, font=T_CHIP) + 18 for c in chips]
    total = sum(widths) + 6 * (len(chips) - 1)
    x = (W - total) // 2
    for c, w in zip(chips, widths):
        d.rounded_rectangle([x, y, x + w, y + 22], radius=11, outline=BLUE, width=1)
        put_centred(d, x + w // 2, y + 4, c, T_CHIP, BLUE)
        x += w + 6
    # mid cards: 5 cols x 2 rows
    y = 492
    mw = (CW - 4 * 6) // 5
    mh = 112
    for idx, mid in enumerate(STORY["mids"]):
        r, c = divmod(idx, 5)
        x = M + c * (mw + 6)
        yy = y + r * (mh + 6)
        place(img, mid["scene"], (x, yy, x + mw, yy + 52))
        hy = yy + 56
        lines = wrap_text(d, mid["headline"], T_MIDH, mw)
        for li, line in enumerate(lines[:2]):
            put_text(d, (x, hy + li * 16), line, T_MIDH, INK)
        dy = hy + 16 * min(2, len(lines)) + 1
        for li, line in enumerate(wrap_text(d, mid["deck"], T_MIDD, mw)[:2]):
            put_text(d, (x, dy + li * 13), line, T_MIDD, GREY)
    # also-on list
    y = 730
    put_text(d, (M, y), "ALSO ON THIS DAY — 27 MORE STORIES", T_ALSOH, fill=RED)
    d.line([(M, y + 18), (W - M, y + 18)], fill=INK, width=1)
    y = 754
    colw = (CW - 2 * 16) // 3
    for idx, item in enumerate(STORY["also"]):
        r, c = divmod(idx, 3)
        x = M + c * (colw + 16)
        yy = y + r * 13
        s = "• " + item["text"]
        while d.textlength(s, font=T_ALSO) > colw and len(s) > 4:
            s = s[:-4] + "…"
        put_text(d, (x, yy), s, T_ALSO, INK)
    # world map
    y = 880
    render_map(d, (M, y, W - M, y + 78))
    # UTC timeline
    y = 956
    put_text(d, (M, y), "THE DAY IN UTC", T_ALSOH, fill=BLUE)
    d.line([(M + 110, y + 8), (W - M, y + 8)], fill=GREY, width=1)
    tl = STORY["timeline"]
    span = W - M - 130
    for i, (hh, label) in enumerate(tl):
        cx = M + 130 + i * span // (len(tl) - 1)
        d.ellipse([cx - 3, y + 5, cx + 3, y + 11], fill=RED)
        put_centred(d, cx, y + 14, hh, T_TL, GREY)
        anchor = "la" if i == 0 else ("ra" if i == len(tl) - 1 else "ma")
        ax = cx if anchor == "ma" else (M + 130 if i == 0 else W - M)
        put_text(d, (ax, y + 26), label, T_TL, INK, anchor=anchor)
    # footer
    y = 997
    d.line([(M, y), (W - M, y)], fill=INK, width=1)
    put_text(d, (M, y + 5), STORY["datecheck"], T_FOOTB, fill=(0, 110, 40))
    put_text(d, (W - M, y + 5), "Sources: AP · Reuters · BBC · AFP · ABC · One Turn",
             T_FOOT, fill=GREY, anchor="ra")
    return img

def main():
    img = render()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes", img.size)

if __name__ == "__main__":
    main()
