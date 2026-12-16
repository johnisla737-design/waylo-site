"""Synthwave rate coaster: a neon track that climbs with every hike, side-scrolling camera
follows a $ cart, neon billboards for each beat, host in a neon circle."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from stylekit import *

C = Ctx(sys.argv[1]); cfg = C.cfg
CYAN, PINK, ORANGE, YEL, WHITE, PURP = (60, 240, 255), (255, 60, 190), (255, 150, 50), (255, 230, 90), (255, 255, 255), (170, 90, 255)
ORB = lambda s: font("Orbitron[wght].ttf", s)
HORIZON = 1180

# track keypoints (world x, screen y) and which line reaches which x
KP = [(0, 1050), (500, 1050), (1300, 720), (1600, 690), (2300, 690), (2700, 690), (3100, 580), (3500, 580),
      (4400, 580), (4700, 520), (4850, 540), (5150, 460), (5450, 440), (5700, 440), (6150, 1080), (6500, 1080),
      (7300, 760), (7700, 760), (9000, 760)]
FORECAST = (4400, 5700)
LINE_X = [150, 1350, 2200, 3000, 3700, 4500, 5500, 6550, 7400]   # cart x at the start of each line
END_X = 8400
BILL = [  # (world x, y, kind, text, color, line)
    (0, 330, "txt", "+0.25%", YEL, 0),
    (0, 330, "txt", "4.00-4.25%", CYAN, 1),
    (0, 330, "check", "UNANIMOUS", YEL, 2),
    (0, 330, "txt", "HIKE #2 SINCE SEPT", PINK, 3),
    (0, 310, "heart", "LIKE + FOLLOW", PINK, 4),
    (0, 330, "txt", "2027: +2 MORE?", PURP, 5),
    (0, 330, "txt", "TRUMP: 1% OR LESS", ORANGE, 6),
    (0, 360, "icons", "", CYAN, 7),
    (0, 330, "txt", "COMMENT BELOW", YEL, 8),
]

xs = np.array([k[0] for k in KP], float); ys = np.array([min(1150, k[1] + 90) for k in KP], float)
def ty(x):
    y = np.interp(x, xs, ys)
    # smooth corners a little
    return 0.5 * y + 0.25 * np.interp(x - 60, xs, ys) + 0.25 * np.interp(x + 60, xs, ys)

LS = C.starts + [C.ends[-1] + 0.6]
LX = LINE_X + [END_X]
def cart_x(t):
    if t <= LS[0]: return LX[0]
    for k in range(len(LS) - 1):
        if t < LS[k + 1]:
            p = (t - LS[k]) / (LS[k + 1] - LS[k])
            if k == 6: p = p ** 1.8          # the drop accelerates
            return LX[k] + (LX[k + 1] - LX[k]) * p
    a = t - LS[-1]
    return END_X + a * 700

def make_bg():
    a = np.zeros((H, W, 3), np.float32); y = np.linspace(0, 1, HORIZON)[:, None]
    top, mid, bot = np.array([18, 6, 48]), np.array([110, 20, 120]), np.array([255, 110, 90])
    for i in range(HORIZON):
        f = i / HORIZON
        c = top + (mid - top) * (f / 0.65) if f < 0.65 else mid + (bot - mid) * ((f - 0.65) / 0.35)
        a[i] = c
    a[HORIZON:] = np.array([12, 4, 30])
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    # sun with stripes
    sun = Image.new("RGBA", (520, 520), (0, 0, 0, 0)); sd = ImageDraw.Draw(sun)
    for r in range(260, 0, -2):
        f = 1 - r / 260
        sd.ellipse((260 - r, 260 - r, 260 + r, 260 + r), fill=(255, int(220 - 120 * (1 - f) * 0.2), int(60 + 80 * (1 - f)), 255))
    for k in range(7):
        yy = 300 + k * 30; sd.rectangle((0, yy, 520, yy + 4 + k * 2), fill=(0, 0, 0, 0))
    im.paste(sun, (280, HORIZON - 400), sun)
    # mountains
    rng = np.random.default_rng(3); pts = [(0, HORIZON)]
    for x in range(0, W + 60, 60): pts.append((x, HORIZON - 60 - rng.integers(0, 140) * (0.4 + 0.6 * abs(math.sin(x / 300)))))
    pts.append((W, HORIZON)); d.polygon(pts, fill=(36, 10, 70))
    for (x0, y0), (x1, y1) in zip(pts[1:-2], pts[2:-1]): d.line((x0, y0, x1, y1), fill=(200, 60, 220), width=2)
    # stars
    for _ in range(90):
        x, y = rng.integers(0, W), rng.integers(0, HORIZON - 420); d.point((x, y), fill=(255, 255, 255))
    return im
BG = make_bg()
HOST_D = 500
HM = circle_mask(HOST_D)

def grid(camx):
    lay = Image.new("RGBA", (W, H - HORIZON), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hgt = H - HORIZON
    for k in range(14):
        z = ((k + (camx / 160) % 1) / 14)
        yy = hgt * (z ** 2.2)
        d.line((0, yy, W, yy), fill=PINK + (int(80 + 150 * z),), width=2)
    vx = W / 2
    for k in range(-14, 15):
        xb = vx + (k - (camx / 120) % 1) * 170
        d.line((vx + (xb - vx) * 0.05, 0, xb, hgt), fill=PINK + (150,), width=2)
    return lay

def neon_text(lay, xy, s, f, col):
    d = ImageDraw.Draw(lay)
    d.text(xy, s, font=f, fill=col + (255,), anchor="mm", stroke_width=2, stroke_fill=col + (255,))
    d.text(xy, s, font=f, fill=(255, 255, 255, 255), anchor="mm")

def heart(d, cx, cy, s, col, w=6):
    pts = []
    for k in range(60):
        a = k / 60 * TAU
        x = 16 * math.sin(a) ** 3; y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((cx + x * s, cy + y * s))
    d.line(pts + [pts[0]], fill=col + (255,), width=w, joint="curve")

def card_icon(d, cx, cy, col):
    d.rounded_rectangle((cx - 90, cy - 56, cx + 90, cy + 56), 12, outline=col + (255,), width=6)
    d.rectangle((cx - 90, cy - 28, cx + 90, cy - 12), fill=col + (255,))
    d.rectangle((cx - 66, cy + 18, cx - 20, cy + 32), outline=col + (255,), width=4)
def car_icon(d, cx, cy, col):
    d.line([(cx - 100, cy + 20), (cx - 100, cy - 10), (cx - 60, cy - 14), (cx - 30, cy - 50), (cx + 40, cy - 50), (cx + 70, cy - 14),
            (cx + 100, cy - 8), (cx + 100, cy + 20), (cx - 100, cy + 20)], fill=col + (255,), width=6, joint="curve")
    for x in (-55, 55): d.ellipse((cx + x - 22, cy + 4, cx + x + 22, cy + 48), outline=col + (255,), width=6)
def up_arrow(d, cx, cy, col, h=70):
    d.line((cx, cy + h / 2, cx, cy - h / 2), fill=col + (255,), width=8)
    d.line([(cx - 24, cy - h / 2 + 24), (cx, cy - h / 2), (cx + 24, cy - h / 2 + 24)], fill=col + (255,), width=8)

def billboard(lay, sx, b, t):
    wx, y, kind, txt, col, li = b
    d = ImageDraw.Draw(lay)
    if not (C.starts[li] - 0.2 <= t < (C.starts[li + 1] - 0.15 if li + 1 < len(C.starts) else 1e9)): return
    flick = 1.0 if (t - C.starts[li]) > 0.35 else (0.3 if int((t - C.starts[li]) * 30) % 3 else 1.0)
    c = tuple(int(v * flick) for v in col)
    if kind == "txt":
        f = ORB(84 if len(txt) < 12 else 58)
        w = d.textlength(txt, font=f) + 70
        d.rounded_rectangle((sx - w / 2, y - 70, sx + w / 2, y + 76), 18, outline=c + (255,), width=5, fill=(20, 6, 40, 200))
        neon_text(lay, (sx, y + 5), txt, f, c)
    elif kind == "check":
        d.rounded_rectangle((sx - 330, y - 70, sx + 330, y + 76), 18, outline=c + (255,), width=5, fill=(20, 6, 40, 200))
        d.line([(sx - 285, y), (sx - 255, y + 34), (sx - 200, y - 36)], fill=c + (255,), width=12, joint="curve")
        neon_text(lay, (sx + 50, y + 5), txt, ORB(70), c)
    elif kind == "heart":
        s = 5.2 + 0.5 * math.sin(t * 8)
        heart(d, sx, y - 50, s, c, 8)
        neon_text(lay, (sx, y + 95), txt, ORB(64), c)
    elif kind == "icons":
        card_icon(d, sx - 150, y, c); car_icon(d, sx + 150, y, c)
        up_arrow(d, sx - 150, y - 140, YEL); up_arrow(d, sx + 150, y - 140, YEL)

def cart(lay, sx, sy, ang):
    c = Image.new("RGBA", (180, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((10, 20, 170, 100), 22, fill=(255, 40, 160, 255), outline=(255, 255, 255, 255), width=4)
    d.ellipse((34, 92, 66, 124), fill=(30, 20, 40, 255), outline=CYAN + (255,), width=4)
    d.ellipse((114, 92, 146, 124), fill=(30, 20, 40, 255), outline=CYAN + (255,), width=4)
    d.text((90, 60), "$", font=ORB(62), fill=(255, 240, 120, 255), anchor="mm", stroke_width=3, stroke_fill=(90, 0, 60, 255))
    c = c.rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=True)
    lay.alpha_composite(c, (int(sx - c.width / 2), int(sy - c.height / 2 - 52 * math.cos(ang))))

def whoosh():
    n = int(1.4 * SR); tt = np.arange(n) / SR
    f = 220 * 2 ** (tt * 1.4)
    s = np.zeros(n, np.float32)
    for m in (1, 1.5, 2):
        s += np.sin(TAU * np.cumsum(f * m) / SR) * 0.06
    return (s * np.minimum(1, tt / 0.1) * np.exp(-np.maximum(0, tt - 0.9) * 8)).astype(np.float32)

trail = []
def frame(fi, t, host):
    im = BG.copy().convert("RGBA")
    cx = cart_x(t); camx = cx - 360
    g = grid(camx); im.alpha_composite(glow(g, 6), (0, HORIZON))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    # supports + track
    x0 = int(camx // 40 * 40) - 40
    for wx in range(x0, int(camx + W + 80), 80):
        sx = wx - camx; y = ty(wx); d.line((sx, y + 10, sx, HORIZON + 40), fill=(90, 50, 140, 255), width=4)
    pts = [(wx - camx, ty(wx)) for wx in range(x0, int(camx + W + 80), 8)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        wxa = ax + camx
        fc = FORECAST[0] <= wxa <= FORECAST[1]
        if fc and int(wxa // 32) % 2: continue
        col = PURP if fc else CYAN
        d.line((ax, ay, bx, by), fill=col + (255,), width=8)
        d.line((ax, ay + 18, bx, by + 18), fill=col + (200,), width=4)
    for b in BILL:
        cam0 = cart_x(C.starts[b[5]]) - 360
        billboard(lay, W / 2 - (camx - cam0) * 0.1, b, t)
    # cart + trail
    sy = ty(cx); ang = math.atan2(ty(cx + 20) - ty(cx - 20), 40)
    for k in range(10):
        tx_ = cx - (k + 1) * 26 * (1 + 2 * (5450 < cx < 6200))
        d.line((tx_ - camx, ty(tx_) - 40 - k * 0.5, tx_ - camx + 24, ty(tx_ + 24) - 40), fill=PINK + (int(200 - k * 18),), width=10 - k // 2)
    cart(lay, cx - camx, sy, ang)
    im.alpha_composite(glow(lay, 12))
    # header
    hd = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); neon_text(hd, (W / 2, 110), "RATE COASTER", ORB(84), CYAN)
    im.alpha_composite(glow(hd, 10))
    # host neon circle
    hc = host.crop((65, 140, 1015, 1090)).resize((HOST_D, HOST_D), Image.BILINEAR)
    hx, hy = (W - HOST_D) // 2, 1345
    ring = Image.new("RGBA", (HOST_D + 60, HOST_D + 60), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((22, 22, HOST_D + 38, HOST_D + 38), outline=PINK + (255,), width=10)
    im.alpha_composite(glow(ring, 10), (hx - 30, hy - 30))
    im.paste(hc, (hx, hy), HM)
    ImageDraw.Draw(im).text((W / 2, 1890), cfg["footer"], font=ORB(24), fill=(200, 150, 220), anchor="mm")
    return im.convert("RGB")

C.run(frame, end_sound=whoosh())
