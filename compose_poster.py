#!/usr/bin/env python3
"""Draw the 28 November 2026 world-news broadsheet: 40 stories, 10 regions.

Fresh code written for news-image-20261128. Reads stories.json beside it,
draws every scene procedurally with PIL, writes entry.png (1024x1024).
"""
import json, math, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "stories.json")))

W, H = 1024, 1024
PAPER = (246, 241, 230)
INK = (26, 26, 26)
RED = (179, 35, 27)
BLUE = (31, 78, 121)
TEAL = (14, 92, 96)
GOLD = (176, 124, 24)
GREY = (110, 108, 100)
LIGHT = (233, 226, 210)

FD = "/usr/share/fonts/truetype/dejavu"
def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)
F_TITLE = font("DejaVuSerif-Bold.ttf", 58)
F_DATE = font("DejaVuSans-Bold.ttf", 20)
F_SUB = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf", 19)
F_NUM_SMALL = font("DejaVuSans.ttf", 12)
F_LEAD_H = font("DejaVuSerif-Bold.ttf", 23)
F_LEAD_D = font("DejaVuSans.ttf", 14)
F_KICK = font("DejaVuSans-Bold.ttf", 11)
F_MID_H = font("DejaVuSerif-Bold.ttf", 14)
F_MID_D = font("DejaVuSans.ttf", 11)
F_ALSO = font("DejaVuSans.ttf", 11)
F_ALSO_H = font("DejaVuSans-Bold.ttf", 12)
F_CHIP = font("DejaVuSans-Bold.ttf", 11)
F_FOOT = font("DejaVuSans.ttf", 11)
F_FOOT_B = font("DejaVuSans-Bold.ttf", 11)
F_MAP_L = font("DejaVuSans-Bold.ttf", 10)
F_TL = font("DejaVuSans.ttf", 10)

def wrap(d, text, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def text(d, xy, s, fnt, fill=INK, anchor="la"):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)

def center(d, cx, y, s, fnt, fill=INK):
    d.text((cx, y), s, font=fnt, fill=fill, anchor="ma")

def sky(d, box, top, bottom):
    x0, y0, x1, y1 = box
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / n
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=c)

def sun(d, cx, cy, r, color=(250, 196, 66)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)

def cloud(d, x, y, s, color=(255, 255, 255)):
    d.ellipse([x, y, x + 46 * s, y + 16 * s], fill=color)
    d.ellipse([x + 10 * s, y - 8 * s, x + 40 * s, y + 12 * s], fill=color)
    d.ellipse([x + 26 * s, y - 4 * s, x + 58 * s, y + 14 * s], fill=color)

def buildings(d, x, ybase, widths, heights, color, win=(250, 220, 130)):
    for w, h in zip(widths, heights):
        d.rectangle([x, ybase - h, x + w, ybase], fill=color)
        for wy in range(ybase - h + 6, ybase - 4, 12):
            for wx in range(x + 4, x + w - 4, 10):
                if (wx * 7 + wy * 3) % 11 < 6:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=win)
        x += w + 3

def smoke(d, x, y, r, color=(90, 88, 84)):
    for dx, dy, rr in [(0, 0, r), (-r, -r * 0.7, r * 0.75),
                       (r * 0.8, -r * 1.1, r * 0.6)]:
        d.ellipse([x + dx - rr, y + dy - rr, x + dx + rr, y + dy + rr],
                  fill=color)

def flame(d, x, y, s):
    d.polygon([(x, y - 22 * s), (x - 12 * s, y + 4 * s), (x + 12 * s, y + 4 * s)],
              fill=(235, 110, 20))
    d.polygon([(x, y - 12 * s), (x - 7 * s, y + 4 * s), (x + 7 * s, y + 4 * s)],
              fill=(250, 196, 66))

def sea(d, box, color=(38, 110, 150)):
    d.rectangle(box, fill=color)
    x0, y0, x1, y1 = box
    for wy in range(y0 + 8, y1, 12):
        for wx in range(x0, x1, 34):
            d.arc([wx, wy, wx + 22, wy + 10], 200, 340, fill=(210, 235, 245), width=2)

def star5(d, cx, cy, r, color):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)

# ---------------------------------------------------------------- scenes
def scene_kunar(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (232, 196, 130), (210, 160, 100))
    sun(d, x0 + 30, y0 + 24, 15, (255, 225, 150))
    # mountain ridge
    d.polygon([(x0, y1), (x0 + 60, y0 + 62), (x0 + 120, y0 + 88),
               (x0 + 180, y0 + 58), (x0 + 250, y0 + 92), (x1, y0 + 76),
               (x1, y1)], fill=(146, 118, 82))
    d.polygon([(x0 + 60, y0 + 62), (x0 + 78, y0 + 76), (x0 + 44, y0 + 78)],
              fill=(245, 240, 228))
    # school block
    d.rectangle([x0 + 30, y1 - 44, x0 + 150, y1], fill=(196, 178, 140))
    d.rectangle([x0 + 30, y1 - 52, x0 + 150, y1 - 44], fill=(150, 40, 32))
    for wx in range(x0 + 42, x0 + 146, 20):
        d.rectangle([wx, y1 - 34, wx + 10, y1 - 20], fill=(60, 70, 90))
    # blast plume
    smoke(d, x0 + 210, y0 + 30, 16, (70, 66, 60))
    flame(d, x0 + 210, y0 + 62, 1.3)
    d.polygon([(x0 + 186, y1), (x0 + 210, y1 - 34), (x0 + 234, y1)],
              fill=(90, 84, 76))

def scene_drones(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (16, 22, 48), (64, 52, 96))
    for sx, sy in [(x0 + 30, y0 + 14), (x0 + 120, y0 + 30), (x0 + 210, y0 + 12),
                   (x0 + 260, y0 + 34), (x0 + 70, y0 + 44)]:
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
    sun(d, x0 + 250, y0 + 26, 13, (235, 225, 200))
    # interceptor trails
    for mx, my, ln in [(x0 + 40, y0 + 20, 70), (x0 + 150, y0 + 10, 90),
                       (x0 + 230, y0 + 44, 60)]:
        d.line([(mx, my), (mx + ln * 0.6, my + ln)], fill=(250, 180, 60), width=3)
        d.ellipse([mx + ln * 0.6 - 4, my + ln - 4, mx + ln * 0.6 + 4, my + ln + 4],
                  fill=(255, 120, 30))
    buildings(d, x0 + 6, y1, [46, 34, 58, 40, 52], [52, 78, 44, 66, 58],
              (12, 12, 22), win=(250, 200, 90))
    # drone silhouettes
    for dx, dy in [(x0 + 90, y0 + 58), (x0 + 190, y0 + 40)]:
        d.ellipse([dx - 10, dy - 3, dx + 10, dy + 3], fill=(200, 200, 205))
        d.line([(dx - 14, dy), (dx + 14, dy)], fill=(160, 160, 165), width=2)

def scene_taiwan(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (150, 200, 235), (210, 232, 245))
    cloud(d, x0 + 20, y0 + 16, 0.8)
    cloud(d, x0 + 130, y0 + 34, 0.6)
    # Taipei 101-like tower, stepped
    cx = x0 + int((x1 - x0) * 0.62)
    for i, w in enumerate([86, 70, 56, 42]):
        d.rectangle([cx - w // 2, y0 + 24 + i * 16, cx + w // 2,
                     y0 + 42 + i * 16], fill=(40, 90, 130))
    d.rectangle([cx - 4, y0 + 12, cx + 4, y0 + 26], fill=(40, 90, 130))
    d.rectangle([cx - 26, y1 - 26, cx + 26, y1], fill=(90, 100, 110))
    # ballot box + ballot
    d.rectangle([x0 + 14, y1 - 36, x0 + 58, y1 - 6], fill=(176, 124, 24))
    d.rectangle([x0 + 20, y1 - 42, x0 + 52, y1 - 36], fill=(140, 96, 16))
    d.rectangle([x0 + 30, y1 - 54, x0 + 42, y1 - 42], fill=(255, 255, 255))
    d.line([(x0 + 32, y1 - 48), (x0 + 40, y1 - 44)], fill=RED, width=2)
    # sun emblem
    sun(d, x0 + 220, y0 + 22, 12, (200, 60, 50))

def scene_victoria(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (170, 205, 235), (215, 232, 245))
    cloud(d, x0 + 16, y0 + 12, 0.8)
    # parliament house: pediment + colonnade
    d.rectangle([x0 + 30, y1 - 52, x0 + 170, y1 - 8], fill=(210, 200, 175))
    for cx in range(x0 + 44, x0 + 168, 18):
        d.rectangle([cx, y1 - 52, cx + 8, y1 - 8], fill=(150, 140, 118))
    d.polygon([(x0 + 26, y1 - 52), (x0 + 100, y1 - 66), (x0 + 174, y1 - 52)],
              fill=(176, 124, 24))
    # flag on the roofline, visible in the small box too
    d.line([(x0 + 100, y0 + 6), (x0 + 100, y0 + 22)], fill=INK, width=2)
    d.polygon([(x0 + 100, y0 + 6), (x0 + 116, y0 + 10), (x0 + 100, y0 + 14)],
              fill=(31, 78, 121))
    # ballot box, blue ribbon
    d.rectangle([x0 + 180, y1 - 34, x0 + 216, y1 - 6], fill=(31, 78, 121))
    d.rectangle([x0 + 186, y1 - 40, x0 + 210, y1 - 34], fill=(20, 58, 96))
    d.rectangle([x0 + 194, y1 - 52, x0 + 202, y1 - 40], fill=(255, 255, 255))

def scene_blackfriday(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (250, 220, 140), (240, 190, 110))
    sun(d, x0 + 220, y0 + 22, 14)
    # storefront with sale banner
    d.rectangle([x0 + 24, y0 + 30, x0 + 216, y1 - 6], fill=(150, 40, 32))
    d.rectangle([x0 + 24, y0 + 30, x0 + 216, y0 + 56], fill=(120, 28, 22))
    text(d, (x0 + 120, y0 + 34), "SALE", font("DejaVuSans-Bold.ttf", 18),
         fill=(255, 220, 80), anchor="ma")
    d.rectangle([x0 + 40, y1 - 30, x0 + 96, y1 - 6], fill=(210, 190, 150))
    d.rectangle([x0 + 120, y1 - 30, x0 + 176, y1 - 6], fill=(210, 190, 150))
    # shopping bags
    for bx, col in [(x0 + 190, (31, 78, 121)), (x0 + 214, (176, 124, 24))]:
        d.polygon([(bx, y1 - 26), (bx + 8, y1 - 34), (bx + 26, y1 - 34),
                   (bx + 34, y1 - 26), (bx + 30, y1 - 2), (bx + 4, y1 - 2)],
                  fill=col)
        d.arc([bx + 10, y1 - 44, bx + 24, y1 - 30], 180, 360, fill=INK, width=2)

def scene_gulf(d, box):
    x0, y0, x1, y1 = box
    sky(d, (x0, y0, x1, y0 + int((y1 - y0) * 0.45)), (250, 178, 90), (232, 120, 60))
    sun(d, x0 + int((x1 - x0) * 0.8), y0 + 26, 18)
    sea(d, (x0, y0 + int((y1 - y0) * 0.45), x1, y1))
    # tanker, listing
    tx, ty = x0 + 18, y0 + int((y1 - y0) * 0.52)
    d.polygon([(tx, ty), (tx + 150, ty), (tx + 138, ty + 26), (tx + 10, ty + 26)],
              fill=(120, 32, 28))
    d.rectangle([tx + 8, ty - 22, tx + 46, ty], fill=(210, 210, 205))
    d.rectangle([tx + 52, ty - 16, tx + 96, ty], fill=(40, 90, 120))
    # grey naval ship behind
    nx, ny = x0 + 130, y0 + int((y1 - y0) * 0.46)
    d.polygon([(nx, ny), (nx + 90, ny), (nx + 80, ny + 16), (nx + 8, ny + 16)],
              fill=(90, 100, 110))
    d.rectangle([nx + 20, ny - 12, nx + 44, ny], fill=(70, 80, 90))
    # warning burst
    star5(d, x0 + 60, y0 + 34, 10, (250, 196, 66))

def scene_myanmar(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (226, 214, 190), (190, 170, 140))
    # village hall + rubble
    d.polygon([(x0 + 20, y1 - 40), (x0 + 110, y1 - 40), (x0 + 130, y1 - 22),
               (x0 + 130, y1), (x0, y1)], fill=(150, 120, 84))
    d.rectangle([x0 + 30, y1 - 40, x0 + 100, y1 - 30], fill=(120, 40, 32))
    for rx, ry, rw in [(x0 + 140, y1 - 26, 18), (x0 + 164, y1 - 16, 14),
                       (x0 + 118, y1 - 12, 12)]:
        d.rectangle([rx, ry, rx + rw, ry + 8], fill=(100, 92, 82))
    smoke(d, x0 + 70, y0 + 12, 11, (105, 100, 92))
    smoke(d, x0 + 150, y0 + 20, 9, (95, 90, 82))
    # prayer flags
    for i, col in enumerate([(200, 60, 50), (250, 196, 66), (31, 78, 121)]):
        d.polygon([(x0 + 150 + i * 16, y0 + 40), (x0 + 164 + i * 16, y0 + 40),
                   (x0 + 157 + i * 16, y0 + 54)], fill=col)

def scene_falklands(d, box):
    x0, y0, x1, y1 = box
    sky(d, (x0, y0, x1, y0 + int((y1 - y0) * 0.5)), (200, 220, 238), (170, 195, 220))
    sea(d, (x0, y0 + int((y1 - y0) * 0.5), x1, y1), color=(52, 110, 140))
    # oil rig
    rx = x0 + 30
    d.line([(rx, y1 - 6), (rx + 20, y0 + 18)], fill=(60, 60, 64), width=4)
    d.line([(rx + 60, y1 - 6), (rx + 40, y0 + 18)], fill=(60, 60, 64), width=4)
    d.rectangle([rx + 8, y0 + 12, rx + 52, y0 + 26], fill=(90, 90, 94))
    d.line([(rx + 30, y0 + 12), (rx + 30, y0 - 2)], fill=(60, 60, 64), width=3)
    # gavel + sound block
    gx, gy = x0 + 150, y0 + 22
    d.rectangle([gx, gy, gx + 44, gy + 10], fill=(120, 90, 50))
    d.rectangle([gx + 18, gy - 12, gx + 26, gy], fill=(90, 66, 36))
    d.ellipse([gx + 6, gy + 20, gx + 38, gy + 30], fill=(90, 66, 36))
    # red 18-3 banner
    d.rectangle([x0 + 16, y1 - 24, x0 + 116, y1 - 6], fill=RED)
    text(d, (x0 + 66, y1 - 21), "18 – 3", font("DejaVuSans-Bold.ttf", 13),
         fill=(255, 255, 255), anchor="ma")

def scene_kenya(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (240, 200, 140), (220, 170, 110))
    sun(d, x0 + 200, y0 + 20, 14, (255, 220, 140))
    # acacia tree
    d.rectangle([x0 + 40, y0 + 40, x0 + 48, y1 - 10], fill=(90, 66, 36))
    d.ellipse([x0 + 8, y0 + 22, x0 + 80, y0 + 44], fill=(90, 120, 60))
    # courthouse steps + columns
    d.rectangle([x0 + 110, y1 - 44, x0 + 210, y1], fill=(210, 200, 175))
    for cx in range(x0 + 120, x0 + 206, 22):
        d.rectangle([cx, y1 - 44, cx + 10, y1 - 6], fill=(150, 140, 118))
    d.polygon([(x0 + 106, y1 - 44), (x0 + 160, y1 - 62), (x0 + 214, y1 - 44)],
              fill=(176, 124, 24))
    # gavel on the steps
    d.rectangle([x0 + 150, y1 - 20, x0 + 178, y1 - 12], fill=(120, 90, 50))

def scene_gaza(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (226, 214, 190), (190, 170, 140))
    buildings(d, x0 + 4, y1, [40, 30, 46, 34, 40], [30, 42, 26, 36, 32],
              (120, 108, 88), win=(60, 55, 45))
    smoke(d, x0 + 44, y0 + 8, 10, (105, 100, 92))
    smoke(d, x0 + 120, y0 + 12, 9, (95, 90, 82))
    # clinic with red cross
    d.rectangle([x0 + 100, y1 - 30, x0 + 160, y1], fill=(240, 240, 235))
    d.rectangle([x0 + 124, y1 - 28, x0 + 136, y1 - 12], fill=(200, 60, 50))
    d.rectangle([x0 + 116, y1 - 24, x0 + 144, y1 - 16], fill=(200, 60, 50))

def scene_spain(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (250, 220, 140), (240, 190, 110))
    sun(d, x0 + 30, y0 + 22, 14)
    # ballot box + ballots
    d.rectangle([x0 + 60, y1 - 40, x0 + 140, y1 - 4], fill=(170, 30, 30))
    d.rectangle([x0 + 68, y1 - 46, x0 + 132, y1 - 40], fill=(140, 20, 20))
    d.rectangle([x0 + 92, y1 - 52, x0 + 108, y1 - 46], fill=(255, 255, 255))
    # spanish flag stripes on the box front
    d.rectangle([x0 + 60, y1 - 32, x0 + 140, y1 - 24], fill=(255, 204, 0))
    d.rectangle([x0 + 60, y1 - 24, x0 + 140, y1 - 16], fill=(170, 30, 30))

def scene_markets(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (215, 230, 240), (185, 205, 225))
    # rising chart line + bars
    pts = [(x0 + 12, y1 - 22), (x0 + 55, y1 - 40), (x0 + 95, y1 - 30),
           (x0 + 135, y1 - 52), (x0 + 175, y1 - 62)]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(14, 92, 96), width=4)
    for px, ph in [(x0 + 20, 18), (x0 + 60, 30), (x0 + 100, 24),
                   (x0 + 140, 44), (x0 + 180, 56)]:
        d.rectangle([px, y1 - ph, px + 18, y1], fill=(31, 78, 121))
    # arrowhead
    d.polygon([(x0 + 175, y1 - 62), (x0 + 163, y1 - 58), (x0 + 171, y1 - 46)],
              fill=(14, 92, 96))
    text(d, (x0 + 12, y0 + 8), "+1.6%", font("DejaVuSans-Bold.ttf", 15),
         fill=(14, 92, 96))

def scene_hierro(d, box):
    x0, y0, x1, y1 = box
    sky(d, (x0, y0, x1, y0 + int((y1 - y0) * 0.4)), (200, 220, 238), (170, 195, 220))
    sun(d, x0 + 30, y0 + 18, 13)
    sea(d, (x0, y0 + int((y1 - y0) * 0.4), x1, y1))
    # rescue boat
    bx, by = x0 + 60, y0 + int((y1 - y0) * 0.55)
    d.polygon([(bx, by), (bx + 90, by), (bx + 78, by + 18), (bx + 10, by + 18)],
              fill=(200, 60, 50))
    d.rectangle([bx + 30, by - 14, bx + 56, by], fill=(255, 255, 255))
    # lifebuoy
    d.ellipse([x0 + 160, y0 + 30, x0 + 184, y0 + 54], fill=(255, 255, 255))
    d.ellipse([x0 + 168, y0 + 38, x0 + 176, y0 + 46], fill=(38, 110, 150))

SCENES = {"kunar": scene_kunar, "drones": scene_drones, "taiwan": scene_taiwan,
          "victoria": scene_victoria, "blackfriday": scene_blackfriday,
          "gulf": scene_gulf, "myanmar": scene_myanmar,
          "falklands": scene_falklands, "kenya": scene_kenya,
          "gaza": scene_gaza, "spain": scene_spain,
          "markets": scene_markets, "hierro": scene_hierro}

def blit_scene(img, name, box):
    """Draw a scene into a temp image so nothing spills past its box."""
    x0, y0, x1, y1 = box
    tmp = Image.new("RGB", (x1 - x0, y1 - y0), PAPER)
    td = ImageDraw.Draw(tmp)
    SCENES[name](td, (0, 0, x1 - x0, y1 - y0))
    img.paste(tmp, (x0, y0))
    ImageDraw.Draw(img).rectangle(box, outline=INK, width=1)

# ------------------------------------------------------- simplified world map
CONTINENTS = [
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

def draw_map(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(214, 228, 238))
    d.rectangle(box, outline=(120, 140, 155), width=1)
    mw, mh = x1 - x0, y1 - y0
    for poly in CONTINENTS:
        pts = [(x0 + px * mw, y0 + py * mh) for px, py in poly]
        d.polygon(pts, fill=(232, 222, 196), outline=(150, 140, 115))
    d.line([(x0, y0 + mh * 0.5), (x1, y0 + mh * 0.5)], fill=(170, 190, 205), width=1)
    for gx in [0.25, 0.5, 0.75]:
        d.line([(x0 + mw * gx, y0), (x0 + mw * gx, y1)], fill=(190, 205, 215), width=1)
    for pin in DATA["pins"]:
        px, py = x0 + pin["x"] * mw, y0 + pin["y"] * mh
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=2)
        text(d, (px, py - 1), str(pin["n"]), F_MAP_L, fill=(255, 255, 255),
             anchor="mm")
        text(d, (px + pin.get("lx", 11), py + pin.get("ly", -6)), pin["label"],
             F_MAP_L, fill=INK)
    text(d, (x0 + 6, y0 + 4), "THE WORLD — 10 PINS", F_MAP_L, fill=BLUE)

# ------------------------------------------------------------------ layout
def draw_poster():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 26
    CW = W - 2 * MX  # 972
    # frame
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=2)
    d.rectangle([12, 12, W - 13, H - 13], outline=GREY, width=1)

    # masthead
    y = 20
    center(d, W // 2, y, DATA["title"], F_TITLE, INK)
    y = 82
    text(d, (MX, y), "40 STORIES · 10 REGIONS", F_DATE, fill=RED)
    center(d, W // 2, y, DATA["date"].upper(), F_DATE, INK)
    text(d, (W - MX, y), "NEWS TO 23:59 UTC", F_DATE, fill=RED, anchor="ra")
    y = 108
    d.line([(MX, y), (W - MX, y)], fill=RED, width=3)
    y = 116
    center(d, W // 2, y, DATA["subhead"], F_SUB, INK)
    # numbers strip
    y = 142
    nums = DATA["numbers"]
    bw = (CW - 4 * 6) // 5
    for i, (lab, val) in enumerate(nums):
        x = MX + i * (bw + 6)
        d.rectangle([x, y, x + bw, y + 34], outline=INK, width=1)
        d.rectangle([x, y, x + bw, y + 34], fill=LIGHT)
        center(d, x + bw // 2, y + 2, lab, F_NUM_SMALL, GREY)
        center(d, x + bw // 2, y + 14, val, font("DejaVuSans-Bold.ttf", 19), INK)
    # leads
    y = 188
    lw = (CW - 2 * 12) // 3
    for i, lead in enumerate(DATA["leads"]):
        x = MX + i * (lw + 12)
        text(d, (x, y), lead["kicker"], F_KICK, fill=RED)
        iy = y + 16
        blit_scene(img, lead["scene"], (x, iy, x + lw, iy + 150))
        hy = iy + 158
        for li, line in enumerate(wrap(d, lead["headline"], F_LEAD_H, lw)):
            text(d, (x, hy + li * 25), line, F_LEAD_H, INK)
        dy = hy + 25 * len(wrap(d, lead["headline"], F_LEAD_H, lw)) + 2
        for li, line in enumerate(wrap(d, lead["deck"], F_LEAD_D, lw)):
            text(d, (x, dy + li * 17), line, F_LEAD_D, GREY)
    # region chips
    y = 462
    chips = DATA["regions"]
    widths = [d.textlength(c, font=F_CHIP) + 18 for c in chips]
    total = sum(widths) + 6 * (len(chips) - 1)
    x = (W - total) // 2
    for c, w in zip(chips, widths):
        d.rounded_rectangle([x, y, x + w, y + 22], radius=11, outline=BLUE, width=1)
        center(d, x + w // 2, y + 4, c, F_CHIP, BLUE)
        x += w + 6
    # mid cards: 5 cols x 2 rows
    y = 492
    mw = (CW - 4 * 6) // 5
    mh = 112
    for idx, mid in enumerate(DATA["mids"]):
        r, c = divmod(idx, 5)
        x = MX + c * (mw + 6)
        yy = y + r * (mh + 6)
        blit_scene(img, mid["scene"], (x, yy, x + mw, yy + 52))
        hy = yy + 56
        lines = wrap(d, mid["headline"], F_MID_H, mw)
        for li, line in enumerate(lines[:2]):
            text(d, (x, hy + li * 16), line, F_MID_H, INK)
        dy = hy + 16 * min(2, len(lines)) + 1
        for li, line in enumerate(wrap(d, mid["deck"], F_MID_D, mw)[:2]):
            text(d, (x, dy + li * 13), line, F_MID_D, GREY)
    # also-on list
    y = 730
    text(d, (MX, y), "ALSO ON THIS DAY — 27 MORE STORIES", F_ALSO_H, fill=RED)
    d.line([(MX, y + 18), (W - MX, y + 18)], fill=INK, width=1)
    y = 754
    colw = (CW - 2 * 16) // 3
    for idx, item in enumerate(DATA["also"]):
        r, c = divmod(idx, 3)
        x = MX + c * (colw + 16)
        yy = y + r * 13
        s = "• " + item["text"]
        while d.textlength(s, font=F_ALSO) > colw and len(s) > 4:
            s = s[:-4] + "…"
        text(d, (x, yy), s, F_ALSO, INK)
    # world map
    y = 880
    draw_map(d, (MX, y, W - MX, y + 78))
    # UTC timeline
    y = 956
    text(d, (MX, y), "THE DAY IN UTC", F_ALSO_H, fill=BLUE)
    d.line([(MX + 110, y + 8), (W - MX, y + 8)], fill=GREY, width=1)
    tl = DATA["timeline"]
    span = W - MX - 130
    for i, (hh, label) in enumerate(tl):
        cx = MX + 130 + i * span // (len(tl) - 1)
        d.ellipse([cx - 3, y + 5, cx + 3, y + 11], fill=RED)
        center(d, cx, y + 14, hh, F_TL, GREY)
        anchor = "la" if i == 0 else ("ra" if i == len(tl) - 1 else "ma")
        ax = cx if anchor == "ma" else (MX + 130 if i == 0 else W - MX)
        text(d, (ax, y + 26), label, F_TL, INK, anchor=anchor)
    # footer
    y = 997
    d.line([(MX, y), (W - MX, y)], fill=INK, width=1)
    text(d, (MX, y + 5), DATA["datecheck"], F_FOOT_B, fill=(0, 110, 40))
    text(d, (W - MX, y + 5), "Sources: AP · Reuters · BBC · AFP · ABC · One Turn",
         F_FOOT, fill=GREY, anchor="ra")
    return img

def main():
    img = draw_poster()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes", img.size)

if __name__ == "__main__":
    main()
