"""Game-show Plinko: gummies, cans and (later) CBD leaves drop through chrome pegs into a wide
BANNED bin or a narrow STILL LEGAL bin. Marquee sign headline per beat, host on a contestant podium."""
import math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from stylekit import *

C = Ctx(sys.argv[1]); cfg = C.cfg
rng = np.random.default_rng(11)
GOLD, RED, GREEN, WHITE, NAVY = (255, 205, 60), (235, 50, 70), (60, 210, 120), (255, 255, 255), (20, 24, 70)
BOLD = lambda s: font("Inter-ExtraBold.otf", s)
DISP = lambda s: font("AbrilFatface-Regular.ttf", s)

# ---------- board geometry ----------
BX0, BX1, BY0, BY1 = 40, 1040, 470, 1880
ROWS, SPX, SPY, PR, BR = 13, 84, 66, 9, 25
PEGS = []
for r in range(ROWS):
    y = BY0 + 120 + r * SPY
    off = 0 if r % 2 == 0 else SPX / 2
    x = BX0 + 40 + off
    while x < BX1 - 30:
        PEGS.append((x, y)); x += SPX
PEGS = np.array(PEGS)
FLOOR = 1830
BIN_TOP = BY0 + 120 + ROWS * SPY + 10
LEGAL_X1 = 190                     # narrow legal bin on the left
# ---------- spawn schedule ----------
s0, s_end = C.starts[0] + 0.6, C.ends[-1] - 0.5
spawn, t = [], s0
while t < s_end:
    li = C.line_at(t)[0]
    gap = 0.22 if li == 3 else 0.5
    spawn.append(t); t += gap * rng.uniform(0.7, 1.3)
items = []
for k, st in enumerate(spawn):
    li = C.line_at(st)[0]
    kind = "leaf" if li == 6 else ("can" if k % 3 == 1 else "bear")
    legal = (k % 10 == 4)
    items.append(dict(t0=st, kind=kind, legal=legal, col=[(255, 70, 80), (255, 160, 40), (255, 220, 60), (90, 220, 120), (90, 160, 255)][k % 5],
                      x=W / 2 + rng.uniform(-50, 50) - (300 if legal else 0), y=BY0 + 30.0, vx=rng.uniform(-30, 30), vy=0.0, done=None))
# ---------- simulate ----------
G = 1500.0; sub = 6; dt = 1 / 30 / sub
traj = np.full((len(items), C.N, 3), np.nan, np.float32)   # x, y, angle
piles = {"legal": 0, "banned": 0}
land = [None] * len(items)
for fi in range(C.N):
    t = fi / 30
    for k, it in enumerate(items):
        if t < it["t0"]: continue
        if it["done"] is not None:
            traj[k, fi] = it["done"]; continue
        for _ in range(sub):
            it["vy"] += G * dt
            if it["legal"] and it["y"] < BIN_TOP: it["vx"] += (-320 if it["x"] > LEGAL_X1 - 60 else 40) * dt
            elif it["x"] < LEGAL_X1 + 40 and it["y"] > BIN_TOP - 300: it["vx"] += 400 * dt
            it["x"] += it["vx"] * dt; it["y"] += it["vy"] * dt
            dx = PEGS[:, 0] - it["x"]; dy = PEGS[:, 1] - it["y"]; dd = np.hypot(dx, dy)
            j = int(np.argmin(dd))
            if dd[j] < PR + BR:
                nx, ny = -dx[j] / dd[j], -dy[j] / dd[j]
                vn = it["vx"] * nx + it["vy"] * ny
                if vn < 0:
                    it["vx"] -= 1.5 * vn * nx; it["vy"] -= 1.5 * vn * ny
                    it["vx"] += rng.normal(0, 30)
                pen = PR + BR - dd[j]; it["x"] += nx * pen; it["y"] += ny * pen
            if it["x"] < BX0 + BR: it["x"] = BX0 + BR; it["vx"] = abs(it["vx"]) * 0.5
            if it["x"] > BX1 - BR: it["x"] = BX1 - BR; it["vx"] = -abs(it["vx"]) * 0.5
            if it["y"] > BIN_TOP + 20 and LEGAL_X1 - BR < it["x"] < LEGAL_X1 + BR and it["y"] < FLOOR:
                it["vx"] = -it["vx"]; it["x"] += (-1 if it["x"] < LEGAL_X1 else 1) * 2
            if it["y"] >= FLOOR - BR:
                lg = it["x"] < LEGAL_X1
                key = "legal" if lg else "banned"; n = piles[key]; piles[key] += 1
                if lg: px = BX0 + 42 + (n % 2) * 66; py = FLOOR - 14 - (n // 2) * 52
                else:
                    cols = 14; px = LEGAL_X1 + 48 + (n % cols) * 59 + (n // cols % 2) * 28; py = FLOOR - 14 - (n // cols) * 52
                it["done"] = (px, py, rng.uniform(-30, 30)); land[k] = (t, lg)
                break
        if it["done"] is None: traj[k, fi] = (it["x"], it["y"], it["vx"] * 0.05)
        else: traj[k, fi] = it["done"]
nb = sum(1 for l in land if l and not l[1]); nl = sum(1 for l in land if l and l[1])
print("items", len(items), "banned", nb, "legal", nl, flush=True)

def counts(t):
    a = sum(1 for l in land if l and l[0] <= t and not l[1]); b = sum(1 for l in land if l and l[0] <= t and l[1]); return a, b

# ---------- sprites ----------
def bear(col):
    im = Image.new("RGBA", (56, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = col + (235,)
    d.ellipse((14, 4, 26, 16), fill=c); d.ellipse((30, 4, 42, 16), fill=c)
    d.ellipse((15, 8, 41, 30), fill=c); d.ellipse((12, 24, 44, 54), fill=c)
    d.ellipse((6, 28, 18, 40), fill=c); d.ellipse((38, 28, 50, 40), fill=c)
    d.ellipse((20, 13, 24, 17), fill=(40, 20, 20, 255)); d.ellipse((32, 13, 36, 17), fill=(40, 20, 20, 255))
    d.ellipse((18, 28, 26, 36), fill=(255, 255, 255, 140))
    return im
def can():
    im = Image.new("RGBA", (56, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((14, 4, 42, 52), 7, fill=(40, 200, 190, 255), outline=(220, 230, 235, 255), width=3)
    d.rectangle((14, 20, 42, 36), fill=(255, 255, 255, 255))
    d.text((28, 28), "THC", font=BOLD(11), fill=(30, 40, 60, 255), anchor="mm")
    return im
def leaf():
    im = Image.new("RGBA", (56, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a in (-60, -30, 0, 30, 60):
        r = math.radians(a - 90); L = 30 if a == 0 else 24
        d.polygon([(28, 42), (28 + math.cos(r - 0.25) * L * 0.6, 40 + math.sin(r - 0.25) * L * 0.6), (28 + math.cos(r) * L, 40 + math.sin(r) * L),
                   (28 + math.cos(r + 0.25) * L * 0.6, 40 + math.sin(r + 0.25) * L * 0.6)], fill=(60, 190, 90, 255))
    d.line((28, 40, 28, 52), fill=(40, 140, 60, 255), width=3)
    d.text((28, 47), "CBD", font=BOLD(10), fill=(255, 255, 255, 255), anchor="mm")
    return im
SPR = {}
def sprite(it, ang):
    key = (it["kind"], it["col"] if it["kind"] == "bear" else 0, int(ang // 15))
    if key not in SPR:
        base = bear(it["col"]) if it["kind"] == "bear" else can() if it["kind"] == "can" else leaf()
        SPR[key] = base.resize((80, 80), Image.LANCZOS).rotate(int(ang // 15) * 15, resample=Image.BICUBIC)
    return SPR[key]

# ---------- static backdrop ----------
def backdrop():
    a = np.zeros((H, W, 3), np.float32); y = np.linspace(0, 1, H)[:, None, None]
    a[:] = np.array([70, 20, 110]) * (1 - y) + np.array([25, 8, 50]) * y
    im = Image.fromarray(a.astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
    # sunburst
    sb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sb)
    for k in range(24):
        a0 = k / 24 * TAU; a1 = a0 + TAU / 48
        sd.polygon([(W / 2, 1100), (W / 2 + math.cos(a0) * 2000, 1100 + math.sin(a0) * 2000), (W / 2 + math.cos(a1) * 2000, 1100 + math.sin(a1) * 2000)], fill=(255, 255, 255, 14))
    im.alpha_composite(sb)
    # board
    d.rounded_rectangle((BX0 - 16, BY0 - 16, BX1 + 16, BY1 + 6), 30, fill=GOLD + (255,))
    bd = Image.new("RGBA", (BX1 - BX0, BY1 - BY0), (0, 0, 0, 0)); bdd = ImageDraw.Draw(bd)
    for yy in range(BY1 - BY0):
        f = yy / (BY1 - BY0); bdd.line((0, yy, BX1 - BX0, yy), fill=(int(30 + 20 * f), int(40 + 30 * f), int(120 + 40 * f), 255))
    im.paste(bd, (BX0, BY0), round_mask(BX1 - BX0, BY1 - BY0, 22))
    # bins
    d.rectangle((BX0, BIN_TOP, LEGAL_X1, BY1 - 4), fill=(20, 90, 60, 255))
    d.rectangle((LEGAL_X1, BIN_TOP, BX1, BY1 - 4), fill=(110, 20, 40, 255))
    d.rectangle((LEGAL_X1 - 5, BIN_TOP - 30, LEGAL_X1 + 5, BY1 - 4), fill=(240, 240, 250, 255))
    # pegs (chrome)
    peg = Image.new("RGBA", (2 * PR + 6, 2 * PR + 6), (0, 0, 0, 0)); pd = ImageDraw.Draw(peg)
    pd.ellipse((3, 5, 2 * PR + 3, 2 * PR + 5), fill=(0, 0, 0, 90))
    pd.ellipse((2, 2, 2 * PR + 2, 2 * PR + 2), fill=(200, 205, 220, 255)); pd.ellipse((5, 4, PR + 2, PR), fill=(255, 255, 255, 255))
    for x, y in PEGS: im.alpha_composite(peg, (int(x - PR - 2), int(y - PR - 2)))
    # sign frame + podium frame
    d.rounded_rectangle((24, 40, 640, 420), 26, fill=(140, 20, 40, 255), outline=GOLD + (255,), width=8)
    d.rounded_rectangle((664, 40, 1056, 420), 26, fill=GOLD + (255,))
    return im
BG = backdrop()
BULBS = []
for k in range(15): BULBS.append((52 + k * 40, 58)); BULBS.append((52 + k * 40, 402))
for k in range(1, 9): BULBS.append((42, 58 + k * 43)); BULBS.append((622, 58 + k * 43))
HM = round_mask(372, 360, 20)

HEAD = ["THC BAN", "0.4 mg", "MOST FAIL", "LAST CALL", "LIKE + FOLLOW", "90%", "CBD TOO", "CONGRESS?", "GOOD IDEA?"]
SUB = ["federal law", "per container", "seltzers + gummies", "open till midnight", "for more news", "of one company's sales", "some products", "no fix yet", "comment below"]

def ding():
    return chord([1318.5, 1046.5, 1318.5, 1568.0], 0.14, 0.6, "bell", 0.16, 5)

def frame(fi, t, host):
    im = BG.copy(); d = ImageDraw.Draw(im)
    li, lp, ls = C.line_at(t)
    for k, (x, y) in enumerate(BULBS):
        on = (k + fi // 4) % 3 != 0
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 245, 190, 255) if on else (120, 80, 40, 255))
    # headline (pops in per line)
    sc = back(ls / 0.35) if ls >= 0 else 0
    h = HEAD[li]; base = 120
    while DISP(base).getlength(h) > 540: base -= 4
    f = DISP(max(4, int(base * max(0.05, sc))))
    d.text((332, 205), h, font=f, fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=(70, 0, 20))
    d.text((332, 320), SUB[li], font=BOLD(40), fill=GOLD, anchor="mm")
    # bin labels + counts
    nb_, nl_ = counts(t)
    d.text((LEGAL_X1 + 450, BIN_TOP + 34), f"BANNED  {nb_}", font=BOLD(46), fill=(255, 200, 210), anchor="mm")
    d.text(((BX0 + LEGAL_X1) / 2, BIN_TOP + 26), "STILL", font=BOLD(22), fill=(200, 255, 220), anchor="mm")
    d.text(((BX0 + LEGAL_X1) / 2, BIN_TOP + 50), f"LEGAL {nl_}", font=BOLD(22), fill=(200, 255, 220), anchor="mm")
    # items
    for k, it in enumerate(items):
        x, y, a = traj[k, fi]
        if np.isnan(x): continue
        sp = sprite(it, a % 360)
        im.alpha_composite(sp, (int(x - 40), int(y - 40)))
    # host podium
    im.paste(host.crop((60, 120, 1020, 1050)).resize((372, 360), Image.BILINEAR), (674, 50), HM)
    d.rounded_rectangle((760, 382, 960, 430), 12, fill=NAVY + (255,))
    d.text((860, 406), "YOUR HOST", font=BOLD(24), fill=GOLD, anchor="mm")
    # end flash
    if t > C.ends[-1] + 0.2:
        a = t - C.ends[-1] - 0.2
        if (fi // 6) % 2 == 0: d.text((W / 2 + 60, 1000), "BANNED!", font=DISP(150), fill=(255, 230, 90), anchor="mm", stroke_width=8, stroke_fill=(120, 0, 30))
    d.text((W / 2, 1906), cfg["footer"], font=BOLD(22), fill=(200, 170, 230), anchor="mm")
    return im.convert("RGB")

C.run(frame, end_sound=ding())
