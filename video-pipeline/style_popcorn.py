"""Vintage-film box office: popcorn pours into glass columns that measure dollars.
Whole frame gets film grain, flicker, scratches, sprocket strips; host in an oval cameo with silent-film intertitles."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from stylekit import *

C = Ctx(sys.argv[1]); cfg = C.cfg
rng = np.random.default_rng(21)
CREAM, GOLD, RED, DARK, SAND = (245, 232, 200), (222, 180, 80), (200, 40, 40), (24, 14, 12), (226, 170, 90)
DECO = lambda s: font("AbrilFatface-Regular.ttf", s)
SERIF = lambda s: font("OldStandard-Bold.ttf", s)

COLX = [200, 540, 880]; CW = 250; CY0, CY1 = 900, 1700
PXM = (CY1 - CY0) / 320.0          # pixels per $1M
LABEL = [("SPIDER-MAN", "NO WAY HOME"), ("AVENGERS", "DOOMSDAY"), ("DUNE", "PART THREE")]
S = C.starts; E = C.ends
def level(col, t):
    """$M shown in a column at time t"""
    if col == 1:
        a = 30 * ease((t - S[0] - 0.8) / 2.5)
        b = 170 * ease((t - S[1] - 1.0) / max(0.5, E[1] - S[1] - 1.0))
        c = 120 * ease((t - S[2] - 0.6) / max(0.5, E[2] - S[2] - 0.6))
        return a + b + c                                    # 200 at end of line 1, 320 (overflowing) during line 2
    if col == 0:
        return 260 * ease((t - S[3] - 0.5) / max(0.5, E[3] - S[3] - 1.0))
    return 0
PLATE = ["ON TRACK FOR A RECORD", "OPENS DEC. 18", "PROJECTED: $300M+", "DECEMBER RECORD: $260M", "LIKE + FOLLOW",
         "PLOT TWIST", "DUNE GETS IMAX", "AVENGERS OR DUNE?"]

# popcorn sprites
def kernel(seed):
    r = np.random.default_rng(seed); im = Image.new("RGBA", (40, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k in range(6):
        x, y, rr = 20 + r.uniform(-9, 9), 20 + r.uniform(-9, 9), r.uniform(6, 10)
        sh = int(r.uniform(225, 255)); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(sh, int(sh * 0.95), int(sh * 0.78), 255), outline=(200, 160, 90, 255))
    d.ellipse((17, 17, 23, 23), fill=(230, 170, 60, 255))
    return im
KER = [kernel(i) for i in range(10)]
# packed pile positions per column (bottom-up), revealed as level rises
PILE = []
for ci in range(2):
    pts = []
    for row in range(int((CY1 - CY0 + 60) / 22)):
        y = CY1 - 18 - row * 22
        for k in range(7):
            x = COLX[ci] - CW / 2 + 22 + k * 34 + (row % 2) * 17 + rng.uniform(-4, 4)
            if x < COLX[ci] + CW / 2 - 18: pts.append((x, y + rng.uniform(-4, 4), int(rng.integers(10)), rng.uniform(0, 360)))
    PILE.append(pts)
SPR = {}
def ksprite(i, a):
    k = (i, int(a // 30))
    if k not in SPR: SPR[k] = KER[i].rotate(int(a // 30) * 30)
    return SPR[k]

def backdrop():
    a = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H * 0.45) / (H * 0.6)) ** 2)
    a[..., 0] = 70 * v; a[..., 1] = 22 * v; a[..., 2] = 20 * v
    # velvet folds
    a[..., 0] += 14 * np.sin(xx / 22.0) ** 2
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
    # sprocket strips
    for x0 in (0, W - 52):
        d.rectangle((x0, 0, x0 + 52, H), fill=(14, 10, 8, 255))
        for y in range(10, H, 64): d.rounded_rectangle((x0 + 12, y, x0 + 40, y + 36), 6, fill=(235, 225, 200, 255))
    # cameo frame
    d.ellipse((260, 50, 820, 690), fill=GOLD + (255,)); d.ellipse((276, 66, 804, 674), fill=(120, 80, 30, 255))
    for k in range(24):
        ang = k / 24 * TAU; cx, cy = 540 + math.cos(ang) * 282, 370 + math.sin(ang) * 322
        d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(255, 225, 140, 255))
    # plate
    d.polygon([(110, 712), (970, 712), (1000, 770), (970, 828), (110, 828), (80, 770)], fill=(30, 18, 12, 255), outline=GOLD + (255,))
    d.line((130, 724, 950, 724), fill=GOLD + (255,), width=2); d.line((130, 816, 950, 816), fill=GOLD + (255,), width=2)
    # columns (glass)
    gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gld = ImageDraw.Draw(gl)
    for ci, cx in enumerate(COLX):
        x0, x1 = cx - CW / 2, cx + CW / 2
        d.rectangle((x0 - 10, CY1, x1 + 10, CY1 + 26), fill=GOLD + (255,))
        gld.rectangle((x0, CY0, x1, CY1), fill=(255, 255, 255, 22), outline=(255, 240, 210, 150), width=4)
    im.alpha_composite(gl)
    # dollar scale
    for m in range(0, 321, 50):
        y = CY1 - m * PXM; d.line((COLX[0] - CW / 2 - 10, y, COLX[0] - CW / 2 - 2, y), fill=CREAM + (180,), width=2)
    return im
BG = backdrop()
CAMEO = Image.new("L", (528, 608), 0); ImageDraw.Draw(CAMEO).ellipse((0, 0, 527, 607), fill=255)
VIG = Image.new("L", (W, H), 0)
_v = np.zeros((H, W), np.float32); yy, xx = np.mgrid[0:H, 0:W]
_v = np.clip((((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2 - 0.55) * 220, 0, 200)
VIG = Image.fromarray(_v.astype(np.uint8))
GRAIN = [Image.fromarray((np.random.default_rng(i).normal(128, 34, (H // 3, W // 3))).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR) for i in range(6)]
GLASS = Image.new("RGBA", (CW, CY1 - CY0), (0, 0, 0, 0)); gd = ImageDraw.Draw(GLASS)
gd.rectangle((18, 10, 36, CY1 - CY0 - 10), fill=(255, 255, 255, 50)); gd.rectangle((46, 10, 52, CY1 - CY0 - 10), fill=(255, 255, 255, 30))

def stamp(im, txt, xy, ang, col, size, p):
    if p <= 0: return
    s = 1 + 1.2 * (1 - back(p)) if p < 1 else 1
    f = DECO(int(size * s))
    w = int(f.getlength(txt) + 40); h = int(size * s * 1.5)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((3, 3, w - 4, h - 4), 10, fill=(30, 18, 12, 240), outline=col + (255,), width=6)
    d.text((w / 2, h / 2), txt, font=f, fill=col + (255,), anchor="mm")
    lay = lay.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(lay, (int(xy[0] - lay.width / 2), int(xy[1] - lay.height / 2)))

def imax_badge(im, xy, p):
    if p <= 0: return
    x, y = xy[0], xy[1] - 500 * (1 - ease(p))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x - 105, y - 44, x + 105, y + 44), 12, fill=(20, 60, 140, 255), outline=CREAM + (255,), width=4)
    d.text((x, y), "IMAX", font=DECO(62), fill=CREAM, anchor="mm")

def ta_da():
    return chord([392.0, 493.9, 587.3, 784.0], 0.09, 1.0, "bell", 0.15, 3)

def frame(fi, t, host):
    im = BG.copy(); d = ImageDraw.Draw(im)
    li, lp, ls = C.line_at(t)
    # host cameo
    im.paste(host.crop((100, 110, 980, 1124)).resize((528, 608), Image.BILINEAR), (276, 66), CAMEO)
    # intertitle plate (letters type in)
    txt = PLATE[li]; n = int(len(txt) * min(1, ls / 0.6)) if ls > 0 else 0
    base = 56
    while DECO(base).getlength(txt) > 820: base -= 2
    d.text((540, 770), txt[:n], font=DECO(base), fill=CREAM, anchor="mm")
    # popcorn columns
    for ci in range(2):
        m = level(ci, t); top = CY1 - m * PXM
        for (x, y, ki, a) in PILE[ci]:
            if y >= max(top, CY0 - 50):
                im.alpha_composite(ksprite(ki, a), (int(x - 20), int(y - 20)))
        # pouring stream while filling
        filling = level(ci, t + 0.25) - level(ci, t - 0.25) > 0.5
        if filling:
            for k in range(14):
                ph = (t * 2.2 + k / 14) % 1
                yk = 760 + ph * (max(top, CY0) - 760) if ci == 1 else 860 + ph * (max(top, CY0) - 860)
                xk = COLX[ci] + math.sin(k * 7.3 + t * 3) * 40
                if yk < max(top, CY0) - 10: im.alpha_composite(ksprite(k % 10, (k * 47 + fi * 9) % 360), (int(xk - 20), int(yk - 20)))
        # overflow spill for Doomsday
        if ci == 1 and m > 318:
            sp = t - (S[2] + 0.6 + (E[2] - S[2] - 0.6))
            for k in range(24):
                ph = (t * 0.9 + k / 24) % 1
                side = -1 if k % 2 else 1
                xk = COLX[1] + side * (CW / 2 + ph * 70 + (k % 5) * 6); yk = CY0 - 20 + ph * ph * 760 * (0.6 + (k % 3) * 0.2)
                if yk < CY1 + 40: im.alpha_composite(ksprite(k % 10, (k * 31 + fi * 7) % 360), (int(xk - 20), int(yk - 20)))
        if m > 0.5:
            lab = f"${int(round(min(m, 300)))}M" + ("+" if ci == 1 and m > 300 else "")
            if ci == 1 and t > S[2]: lab = "$300M+"
            d.rounded_rectangle((COLX[ci] - 95, max(top, CY0) - 78, COLX[ci] + 95, max(top, CY0) - 22), 10, fill=(30, 18, 12, 230), outline=GOLD + (255,), width=3)
            d.text((COLX[ci], max(top, CY0) - 50), lab, font=DECO(40), fill=CREAM, anchor="mm")
    for ci, cx in enumerate(COLX):
        im.alpha_composite(GLASS, (cx - CW // 2, CY0))
        dim = ci == 2 and t < S[5]
        col = (120, 110, 100) if dim else CREAM
        d.text((cx, 1760), LABEL[ci][0], font=SERIF(36), fill=col, anchor="mm")
        d.text((cx, 1802), LABEL[ci][1], font=SERIF(30), fill=GOLD if not dim else (110, 90, 60), anchor="mm")
        if ci == 1 and S[1] <= t < S[2]:
            yl = max(CY1 - level(1, t) * PXM, CY0) - 100
            d.text((cx, yl), "PRESALES", font=SERIF(30), fill=CREAM, anchor="mm", stroke_width=3, stroke_fill=(30, 18, 12))
    # record line
    if t > S[3] + 0.5:
        y = CY1 - 260 * PXM; p = ease((t - S[3] - 0.5) / 1.0)
        for x in range(60, int(60 + 960 * p), 30): d.line((x, y, x + 16, y), fill=(255, 80, 70), width=5)
        if p > 0.9: d.text((1000, y - 20), "OLD RECORD", font=SERIF(24), fill=(255, 120, 110), anchor="rs")
    # Dune column: sand dunes + IMAX
    if t > S[5]:
        p = ease((t - S[5]) / 1.2)
        pts = [(COLX[2] - CW / 2 + 4, CY1)]
        for k in range(21):
            x = COLX[2] - CW / 2 + 4 + k * (CW - 8) / 20
            pts.append((x, CY1 - p * (70 + 30 * math.sin(k * 0.6 + t * 1.5))))
        pts.append((COLX[2] + CW / 2 - 4, CY1)); d.polygon(pts, fill=SAND + (255,))
        if p > 0.3:
            d.text((COLX[2], CY0 + 200), "SAME", font=DECO(44), fill=CREAM, anchor="mm")
            d.text((COLX[2], CY0 + 250), "WEEKEND", font=DECO(44), fill=CREAM, anchor="mm")
    if t > S[6] + 0.4: imax_badge(im, (COLX[2], CY0 + 380), (t - S[6] - 0.4) / 0.6)
    if t > S[6] + 1.6: stamp(im, "NO IMAX", (COLX[1], CY0 + 120), 12, (230, 60, 50), 46, (t - S[6] - 1.6) / 0.35)
    if S[3] + 3.0 < t < S[4]: stamp(im, "NEW RECORD?", (COLX[1] + 40, CY0 + 300), -8, (255, 210, 90), 48, (t - S[3] - 3.0) / 0.35)
    # like/follow ticket
    if li == 4:
        p = back(ls / 0.5)
        x = -700 + p * 1240
        tk = Image.new("RGBA", (640, 230), (0, 0, 0, 0)); td = ImageDraw.Draw(tk)
        td.rounded_rectangle((0, 0, 639, 229), 22, fill=(232, 70, 60, 255))
        for y in range(18, 230, 36): td.ellipse((-14, y, 14, y + 22), fill=(0, 0, 0, 0)); td.ellipse((626, y, 654, y + 22), fill=(0, 0, 0, 0))
        td.rectangle((24, 24, 615, 205), outline=CREAM + (255,), width=4)
        td.text((320, 80), "ADMIT ONE", font=SERIF(44), fill=CREAM, anchor="mm")
        td.text((320, 152), "LIKE + FOLLOW", font=DECO(66), fill=(255, 240, 200), anchor="mm")
        tk = tk.rotate(-6, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(tk, (int(x - tk.width / 2), 1180))
    if t > E[-1] + 0.2:
        a = t - E[-1] - 0.2
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(min(1, a / 0.5) * 150))))
        d = ImageDraw.Draw(im)
        if a > 0.2:
            d.text((540, 1150), "THE END?", font=DECO(130), fill=CREAM, anchor="mm")
    d = ImageDraw.Draw(im)
    d.text((540, 1880), cfg["footer"], font=SERIF(26), fill=(200, 170, 140), anchor="mm")
    # ---- film look ----
    out = im.convert("RGB")
    a = np.asarray(out).astype(np.float32)
    a = a * np.array([1.04, 0.98, 0.88]) + 6                       # warm tint
    a *= 0.95 + 0.05 * math.sin(fi * 1.7) * (1 if fi % 7 else 1.6)  # flicker
    g = np.asarray(GRAIN[fi % 6]).astype(np.float32) - 128
    a += g[..., None] * 0.22
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    r = np.random.default_rng(fi // 2)
    for _ in range(int(r.integers(0, 3))):
        x = int(r.integers(80, W - 80)); d.line((x, 0, x + int(r.integers(-8, 8)), H), fill=(235, 225, 200), width=1)
    for _ in range(int(r.integers(2, 7))):
        x, y = int(r.integers(60, W - 60)), int(r.integers(0, H)); s = int(r.integers(2, 6)); d.ellipse((x, y, x + s, y + s), fill=(20, 14, 10))
    out.paste((0, 0, 0), (0, 0, W, H), VIG)
    return out

C.run(frame, end_sound=ta_da())
