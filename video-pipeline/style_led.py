"""Arena jumbotron: every graphic is drawn on a 96x72 LED dot-matrix board (bulb-by-bulb),
a scrolling LED ribbon underneath, sweeping spotlights, host on the FAN CAM below."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from stylekit import *

C = Ctx(sys.argv[1]); cfg = C.cfg
GW, GH, P = 96, 72, 9
BX, BY = 108, 124                      # board top-left (px)
P8 = ImageFont.truetype(f"{FD}/PressStart2P-Regular.ttf", 8)
P16 = ImageFont.truetype(f"{FD}/PressStart2P-Regular.ttf", 16)
GREEN, WHITE, GOLD, ORANGE, SILVER, RED = (40, 230, 110), (255, 255, 255), (255, 200, 40), (255, 140, 30), (200, 205, 215), (255, 50, 60)

yy, xx = np.mgrid[0:P, 0:P]
DOT = (((xx - 4.0) ** 2 + (yy - 4.0) ** 2) <= 3.5 ** 2).astype(np.float32)
DOTS = np.tile(DOT, (GH, GW))[..., None]

def led(content):
    """content: RGB uint8 (GH,GW,3) -> RGBA board image with bulbs + glow"""
    c = content.astype(np.float32) / 255
    big = np.repeat(np.repeat(c, P, 0), P, 1)
    off = np.array([0.10, 0.10, 0.12], np.float32)
    img = DOTS * np.maximum(big, off) + (1 - DOTS) * 0.02
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    gl = im.filter(ImageFilter.GaussianBlur(7))
    out = np.clip(np.asarray(im).astype(np.int16) + (np.asarray(gl).astype(np.int16) * 0.8).astype(np.int16), 0, 255).astype(np.uint8)
    return Image.fromarray(out)

def cv():
    im = Image.new("RGB", (GW, GH), (0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = "1"; return im, d
def tx(d, xy, s, f, col, anchor="mm"): d.text(xy, s, font=f, fill=col, anchor=anchor)

def reveal(im, p, mode="cols"):
    """LED wipe-on"""
    a = np.asarray(im).copy()
    if mode == "cols":
        k = int(GW * ease(p)); a[:, k:] = 0
    else:
        k = int(GH * ease(p)); a[k:, :] = 0
    return a

def trophy(d, cx, cy, col):
    d.rectangle((cx - 7, cy - 10, cx + 7, cy - 2), fill=col)
    d.polygon([(cx - 7, cy - 2), (cx + 7, cy - 2), (cx + 2, cy + 3), (cx - 2, cy + 3)], fill=col)
    d.rectangle((cx - 1, cy + 3, cx + 1, cy + 7), fill=col); d.rectangle((cx - 5, cy + 7, cx + 5, cy + 9), fill=col)
    d.rectangle((cx - 10, cy - 9, cx - 8, cy - 4), outline=col); d.rectangle((cx + 8, cy - 9, cx + 10, cy - 4), outline=col)

def heart(d, cx, cy, s, col):
    d.ellipse((cx - 2 * s, cy - 1.6 * s, cx, cy + 0.2 * s), fill=col); d.ellipse((cx, cy - 1.6 * s, cx + 2 * s, cy + 0.2 * s), fill=col)
    d.polygon([(cx - 2 * s + 0.2, cy - 0.5 * s), (cx + 2 * s - 0.2, cy - 0.5 * s), (cx, cy + 1.9 * s)], fill=col)

def bar(d, x, y, w, v, vmax, col, label, p):
    n = int(round(v * ease(p)))
    tx(d, (x, y), label, P8, WHITE, "lm")
    for k in range(vmax):
        cx = x + 26 + k * 2
        d.rectangle((cx, y - 3, cx, y + 3), fill=col if k < n else (30, 30, 34))
    tx(d, (x + 26 + vmax * 2 + 4, y), str(n), P8, col, "lm")

def scene(i, t, ls, lp, fi):
    im, d = cv(); blink = (fi // 8) % 2 == 0
    if i == 0:
        trophy(d, 48, 16, GOLD)
        d.text((48, 40), "CELTICS", font=P8, fill=GREEN, anchor="mm")
        tx(d, (48, 54), "NBA CUP", P8, WHITE); tx(d, (48, 64), "CHAMPS", P8, GOLD if blink else WHITE)
        for k in range(14):
            x, y = (k * 29 + fi * 3) % GW, (k * 17 + fi) % 30
            if (fi + k) % 5 == 0: d.point((x, y), fill=WHITE)
        return reveal(im, ls / 0.7)
    if i == 1:
        tx(d, (48, 8), "FINAL" if lp > 0.85 and blink else "SCORE", P8, ORANGE)
        a = round(94 * ease(min(1, ls / 2.2))); b = round(84 * ease(min(1, ls / 2.2)))
        d.rectangle((2, 18, 46, 40), outline=GREEN); d.rectangle((50, 18, 93, 40), outline=SILVER)
        tx(d, (24, 30), f"{a}", P16, GREEN); tx(d, (72, 30), f"{b}", P16, SILVER)
        tx(d, (24, 50), "BOS", P8, GREEN); tx(d, (72, 50), "SAS", P8, SILVER)
        tx(d, (48, 64), "W", P8, GOLD) if lp > 0.85 else None
        return np.asarray(im)
    if i == 2:
        tx(d, (48, 8), "MVP", P8, GOLD if blink else WHITE); tx(d, (48, 20), "TATUM", P8, GREEN)
        bar(d, 3, 36, 0, 14, 18, GREEN, "PTS", (lp - 0.42) / 0.12)
        bar(d, 3, 48, 0, 18, 18, GREEN, "REB", (lp - 0.6) / 0.12)
        bar(d, 3, 60, 0, 7, 18, GREEN, "AST", (lp - 0.8) / 0.1)
        return reveal(im, ls / 0.5, "rows")
    if i == 3:
        tx(d, (48, 8), "P. GEORGE", P8, WHITE); tx(d, (48, 20), "4TH QTR", P8, ORANGE)
        n = int(15 * ease((lp - 0.35) / 0.5))
        for k in range(22):
            x, y = 7 + (k % 11) * 8, 34 + (k // 11) * 10
            d.rectangle((x, y, x + 5, y + 6), fill=ORANGE if k < n else (40, 40, 46))
        tx(d, (48, 62), f"{n} OF 22", P8, ORANGE if n == 15 and blink else WHITE)
        return reveal(im, ls / 0.5)
    if i == 4:
        s = 9 + 1.5 * math.sin(fi * 0.5)
        heart(d, 48, 28, s / 4.5 * 2.2, RED)
        tx(d, (48, 56), "LIKE" if (fi // 15) % 2 == 0 else "FOLLOW", P8, WHITE)
        tx(d, (48, 66), "+", P8, GOLD)
        return np.asarray(im)
    if i == 5:
        tx(d, (48, 8), "WEMBY", P8, SILVER)
        a = round(30 * ease((lp - 0.3) / 0.35)); b = round(14 * ease((lp - 0.55) / 0.35))
        tx(d, (26, 32), f"{a}", P16, WHITE); tx(d, (70, 32), f"{b}", P16, WHITE)
        tx(d, (26, 48), "PTS", P8, SILVER); tx(d, (70, 48), "REB", P8, SILVER)
        return reveal(im, ls / 0.5, "rows")
    if i == 6:
        tx(d, (48, 8), "SPURS", P8, SILVER); tx(d, (48, 20), "CUP FINALS", P8, WHITE)
        for k in range(2):
            x0 = 24 + k * 48
            on = lp > 0.35 + k * 0.25
            d.rectangle((x0 - 14, 32, x0 + 14, 58), outline=SILVER)
            tx(d, (x0, 45), "L" if on else "", P16, RED)
        tx(d, (48, 66), "0-2", P8, RED if lp > 0.85 else (0, 0, 0))
        return np.asarray(im)
    if i == 7:
        tx(d, (48, 10), "NEXT YEAR", P8, SILVER)
        tx(d, (48, 30), "?", P16, GOLD if blink else WHITE)
        tx(d, (48, 52), "COMMENT", P8, WHITE); tx(d, (48, 63), "BELOW", P8, WHITE)
        return reveal(im, ls / 0.5)
    return np.asarray(im)

def end_scene(a, fi):
    im, d = cv()
    rng = np.random.default_rng(fi // 3)
    for k in range(4):     # LED fireworks
        cx, cy = 14 + k * 22, 18 + (k % 2) * 10
        r = (a * 30 + k * 7) % 22
        for j in range(12):
            ang = j / 12 * TAU
            d.point((cx + math.cos(ang) * r, cy + math.sin(ang) * r), fill=[GREEN, GOLD, WHITE, GREEN][k])
    tx(d, (48, 46), "CELTICS", P8, GREEN); tx(d, (48, 58), "WIN!", P8, GOLD if (fi // 6) % 2 else WHITE)
    return np.asarray(im)

# ---------------- static arena ----------------
def arena():
    im = Image.new("RGB", (W, H), (8, 10, 18)); a = np.asarray(im).astype(np.float32)
    y = np.linspace(0, 1, H)[:, None]
    a[..., 0] = 8 + 20 * y; a[..., 1] = 10 + 14 * y; a[..., 2] = 22 + 26 * y
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    # cables
    for x in (200, 880): d.line((x, 0, x, 96), fill=(60, 64, 80), width=6)
    # jumbotron housing (front + bevel + bottom side panel in perspective)
    d.rounded_rectangle((40, 96, 1040, 870), 18, fill=(26, 28, 36), outline=(90, 96, 120), width=4)
    d.polygon([(40, 870), (1040, 870), (990, 930), (90, 930)], fill=(18, 20, 28), outline=(70, 74, 96))
    for k in range(12): d.ellipse((70 + k * 82, 104, 78 + k * 82, 112), fill=(80, 86, 110))
    # host frame (FAN CAM)
    d.rounded_rectangle((26, 962, 1054, 1874), 26, fill=(14, 120, 70))
    return im
BG = arena()
HM = round_mask(1000, 884, 18)

RIB_TXT = "  BOSTON CELTICS  *  NBA CUP CHAMPIONS  *  TATUM CUP MVP  *  "
rib = Image.new("L", (len(RIB_TXT) * 8, 8), 0); ImageDraw.Draw(rib).text((0, 0), RIB_TXT, font=P8, fill=255)
RIB = np.asarray(rib) > 100
RP = 6
def ribbon(fi):
    cols = 950 // RP
    off = (fi * 1) % RIB.shape[1]
    idx = (np.arange(cols) + off) % RIB.shape[1]
    m = RIB[:, idx].astype(np.float32)
    yy, xx = np.mgrid[0:RP, 0:RP]; dot = (((xx - 2.5) ** 2 + (yy - 2.5) ** 2) <= 2.4 ** 2).astype(np.float32)
    big = np.kron(m, dot); offm = np.kron(np.ones_like(m), dot)
    rgb = np.zeros(big.shape + (3,), np.float32)
    rgb[...] = np.array([0.10, 0.10, 0.12]) * offm[..., None]
    rgb[big > 0] = np.array([1.0, 0.75, 0.15])
    im = Image.fromarray((rgb * 255).astype(np.uint8))
    return Image.fromarray(np.clip(np.asarray(im).astype(np.int16) + np.asarray(im.filter(ImageFilter.GaussianBlur(4))) * 0.9, 0, 255).astype(np.uint8))

def beams(t):
    lay = Image.new("L", (270, 480), 0); d = ImageDraw.Draw(lay)
    for k, (x0, sp, ph) in enumerate([(30, 0.5, 0), (240, 0.4, 2), (135, 0.33, 4)]):
        ang = math.sin(t * sp + ph) * 0.5
        x1 = x0 + math.sin(ang) * 520; y1 = math.cos(ang) * 520
        d.polygon([(x0, -10), (x1 - 40, y1), (x1 + 40, y1)], fill=36)
    return lay.filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BILINEAR)

def fanfare():
    horn = np.zeros(int(1.6 * SR), np.float32); tt = np.arange(len(horn)) / SR
    for f in (220, 277.2, 329.6):
        horn += (np.sign(np.sin(TAU * f * tt)) * 0.5 + np.sin(TAU * f * tt) * 0.5) * 0.08
    env = np.minimum(1, tt / 0.04) * np.exp(-np.maximum(0, tt - 1.0) * 6)
    return (np.convolve(horn * env, np.ones(6) / 6, "same")).astype(np.float32)

SPEECH_END = C.ends[-1]
def frame(fi, t, host):
    im = BG.copy()
    bl = beams(t); im.paste(Image.new("RGB", (W, H), (180, 200, 255)), (0, 0), bl)
    li, lp, ls = C.line_at(t)
    if t > SPEECH_END + 0.2: content = end_scene(t - SPEECH_END, fi)
    else: content = scene(li, t, ls, lp, fi)
    im.paste(led(content), (BX, BY))
    im.paste(ribbon(fi), (66, 798))
    hc = host.crop((0, 140, 1080, 1095)).resize((1000, 884), Image.BILINEAR)
    im.paste(hc, (40, 976), HM)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 996, 300, 1054), 10, fill=(220, 30, 40))
    d.text((180, 1025), "FAN CAM", font=font("PressStart2P-Regular.ttf", 22), fill=WHITE, anchor="mm")
    if (fi // 15) % 2 == 0: d.ellipse((330, 1010, 360, 1040), fill=(255, 50, 60))
    d.text((W / 2, 1896), cfg["footer"], font=font("PressStart2P-Regular.ttf", 15), fill=(120, 126, 150), anchor="mm")
    return im

C.run(frame, end_sound=fanfare())
