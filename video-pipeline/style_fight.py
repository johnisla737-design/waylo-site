"""Pixel-art fighting game: two balls box inside a ring, health bars drain on every clash.
Rendered at 270x480 and upscaled 4x (nearest) so it reads as true pixel art. Host sits in a pixel CRT TV."""
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from stylekit import *

C = Ctx(sys.argv[1])
cfg = C.cfg
LW, LH, S = 270, 480, 4
GOLD, BLUE = (255, 196, 40), (60, 160, 255)
PX = ImageFont.truetype(f"{FD}/PressStart2P-Regular.ttf", 8)
PX16 = ImageFont.truetype(f"{FD}/PressStart2P-Regular.ttf", 16)
FIGHT_END = C.ends[-1] - 0.2
rng = np.random.default_rng(7)

# ---------------- physics (low-res coords) ----------------
AX0, AY0, AX1, AY1 = 26, 78, 244, 262
R = 11
pos = np.array([[70.0, 120.0], [200.0, 220.0]]); vel = np.array([[150.0, 95.0], [-130.0, -120.0]])
SP = 205.0
frames, hits = [], []
sub = 8; dt = 1 / 30 / sub
last_hit = -9
for fi in range(C.N):
    t = fi / 30
    for _ in range(sub):
        if t < FIGHT_END:
            d = pos[1] - pos[0]; dist = np.linalg.norm(d)
            pull = d / max(dist, 1) * 60 * dt          # they keep coming at each other
            vel[0] += pull; vel[1] -= pull
            for k in range(2):
                sp = np.linalg.norm(vel[k]); vel[k] *= SP / sp
            pos += vel * dt
            for k in range(2):
                if pos[k, 0] < AX0 + R: pos[k, 0] = AX0 + R; vel[k, 0] = abs(vel[k, 0])
                if pos[k, 0] > AX1 - R: pos[k, 0] = AX1 - R; vel[k, 0] = -abs(vel[k, 0])
                if pos[k, 1] < AY0 + R: pos[k, 1] = AY0 + R; vel[k, 1] = abs(vel[k, 1])
                if pos[k, 1] > AY1 - R: pos[k, 1] = AY1 - R; vel[k, 1] = -abs(vel[k, 1])
            d = pos[1] - pos[0]; dist = np.linalg.norm(d)
            if dist < 2 * R:
                n = d / dist; rv = np.dot(vel[1] - vel[0], n)
                if rv < 0:
                    vel[0] += rv * n; vel[1] -= rv * n
                    vel += rng.normal(0, 25, (2, 2))
                    if t - last_hit > 0.45:
                        hits.append((t, tuple((pos[0] + pos[1]) / 2))); last_hit = t
                ov = 2 * R - dist; pos[0] -= n * ov / 2; pos[1] += n * ov / 2
        else:
            # winner hops in place, loser slumps in its corner
            pass
    frames.append(pos.copy())
frames = np.array(frames)
# assign hits: Joshua lands 158/248 of the clashes, spread evenly
nh = len(hits); JR = 158 / 248
who, acc = [], 0.7
for i in range(nh):
    acc += JR
    if acc >= 1: who.append(0); acc -= 1
    else: who.append(1)
nJ, nF = who.count(0), who.count(1)
dmgF = 86 / max(1, nJ); dmgJ = 52 / max(1, nF)
print("hits", nh, "J", nJ, "F", nF, flush=True)

def health(t, lag=0.0):
    hJ, hF = 100.0, 100.0
    for (ht, _), w in zip(hits, who):
        if ht + lag <= t:
            if w == 0: hF -= dmgF
            else: hJ -= dmgJ
    return max(0, hJ), max(0, hF)
def punches(t):
    a = sum(1 for (ht, _), w in zip(hits, who) if ht <= t and w == 0)
    b = sum(1 for (ht, _), w in zip(hits, who) if ht <= t and w == 1)
    return round(158 * a / max(1, nJ)), round(90 * b / max(1, nF))

# ---------------- static pixel art ----------------
def make_bg():
    im = Image.new("RGB", (LW, LH), (14, 10, 34)); d = ImageDraw.Draw(im)
    for y in range(LH):  # dithered gradient
        for x in range(0, LW, 2):
            if (x // 2 + y) % 4 == 0 and y > 40: d.point((x + (y % 2), y), fill=(24, 16, 52))
    for y in range(64, 280, 7):   # crowd heads
        for x in range(2, LW, 6):
            if AX0 - 14 < x < AX1 + 14 and AY0 - 14 < y < AY1 + 14: continue
            c = [(120, 80, 70), (200, 150, 110), (60, 40, 40), (230, 190, 150)][int(rng.integers(4))]
            d.rectangle((x, y + int(rng.integers(0, 3)), x + 3, y + 3 + int(rng.integers(0, 2))), fill=c)
    # ring apron + canvas
    d.rectangle((AX0 - 10, AY0 - 10, AX1 + 10, AY1 + 10), fill=(40, 40, 70))
    d.rectangle((AX0, AY0, AX1, AY1), fill=(176, 190, 214))
    for y in range(AY0, AY1, 4):
        for x in range(AX0 + (y // 4) % 2 * 2, AX1, 4): d.point((x, y), fill=(164, 178, 204))
    # center logo
    d.ellipse((135 - 30, 170 - 30, 135 + 30, 170 + 30), outline=(150, 164, 192), width=2)
    # ropes
    for k, col in enumerate([(220, 40, 50), (240, 240, 240), (40, 80, 220)]):
        o = 3 + k * 3
        d.rectangle((AX0 - o, AY0 - o, AX1 + o, AY1 + o), outline=col)
    # corner posts
    for (x, y), col in zip([(AX0, AY0), (AX1, AY0), (AX0, AY1), (AX1, AY1)], [GOLD, (200, 200, 200), (200, 200, 200), BLUE]):
        d.rectangle((x - 13, y - 13, x - 13 + 6, y - 13 + 6) if x == AX0 and y == AY0 else
                    (x + 7, y - 13, x + 13, y - 7) if y == AY0 else (x - 13, y + 7, x - 7, y + 13) if x == AX0 else
                    (x + 7, y + 7, x + 13, y + 13), fill=col)
    # TV body
    d.rectangle((44, 290, 226, 470), fill=(70, 64, 84)); d.rectangle((44, 290, 226, 470), outline=(20, 16, 30))
    d.rectangle((46, 292, 224, 294), fill=(110, 104, 128))
    d.rectangle((54, 298, 216, 450), fill=(10, 10, 14))
    for x in (64, 80): d.ellipse((x, 455, x + 8, 463), fill=(30, 26, 40)); d.point((x + 4, 456), fill=(200, 200, 210))
    d.text((150, 455), "AJ-TV", font=PX, fill=(200, 196, 220))
    d.line((110, 289, 92, 276), fill=(170, 170, 180)); d.line((160, 289, 178, 276), fill=(170, 170, 180))
    return im
BG = make_bg()
FLASH_PTS = [(int(rng.integers(2, LW)), int(rng.integers(64, 280))) for _ in range(60)]

def pix_text(d, xy, s, f, fill, anchor="mm", shadow=(0, 0, 0)):
    x, y = xy
    if shadow: d.text((x + 1, y + 1), s, font=f, fill=shadow, anchor=anchor)
    d.text((x, y), s, font=f, fill=fill, anchor=anchor)

WORDS = ["POW!", "BAM!", "WHAM!", "BOOM!", "SMACK!"]
def burst(d, x, y, k, age, col):
    r = 6 + age * 40
    for a in range(10):
        ang = a / 10 * TAU + k
        x1, y1 = x + math.cos(ang) * r * 0.5, y + math.sin(ang) * r * 0.5
        x2, y2 = x + math.cos(ang) * r, y + math.sin(ang) * r
        d.line((x1, y1, x2, y2), fill=col)
    if age < 0.35:
        pix_text(d, (x, y - 18 - age * 20), WORDS[k % len(WORDS)], PX, (255, 255, 255), shadow=(200, 30, 40))

def ball(d, x, y, col, label, flash):
    c = (255, 255, 255) if flash else col
    d.ellipse((x - R, y - R, x + R, y + R), fill=c, outline=(0, 0, 0))
    d.ellipse((x - R + 3, y - R + 3, x - R + 7, y - R + 6), fill=(255, 255, 255))
    d.text((x + 1, y + 1), label, font=PX, fill=(0, 0, 0), anchor="mm")

SCAN = Image.new("RGBA", (620, 576), (0, 0, 0, 0)); sd = ImageDraw.Draw(SCAN)
for y in range(0, 576, 4): sd.rectangle((0, y, 619, y + 1), fill=(0, 0, 0, 46))
TVM = round_mask(620, 576, 26)
def fanfare():
    out = chord([523.3, 659.3, 784.0, 1046.5], 0.11, 0.5, "square", 0.12, 5)
    tail = chord([784.0, 1046.5, 1318.5], 0.0, 1.0, "square", 0.09, 3)
    j = int(0.5 * SR); full = np.zeros(len(out) + len(tail), np.float32); full[:len(out)] += out; full[j:j + len(tail)] += tail
    return full

def frame(fi, t, host):
    im = BG.copy(); d = ImageDraw.Draw(im); d.fontmode = "1"
    li, lp, ls = C.line_at(t)
    # camera flashes in the crowd
    for k, (x, y) in enumerate(FLASH_PTS):
        if (fi + k * 7) % 53 < 2: d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(255, 255, 230))
    # HUD
    hJ, hF = health(t); gJ, gF = health(t, 0.6)
    d.rectangle((0, 0, LW, 56), fill=(8, 6, 20))
    pix_text(d, (8, 12), "JOSHUA", PX, GOLD, "lm"); pix_text(d, (LW - 8, 12), "FURY", PX, BLUE, "rm")
    for side, h, g, col in ((0, hJ, gJ, GOLD), (1, hF, gF, BLUE)):
        x0, x1 = (8, 120) if side == 0 else (150, 262)
        d.rectangle((x0 - 1, 21, x1 + 1, 31), fill=(255, 255, 255)); d.rectangle((x0, 22, x1, 30), fill=(70, 20, 30))
        wg, wh = (x1 - x0) * g / 100, (x1 - x0) * h / 100
        if side == 0:
            d.rectangle((x1 - wg, 22, x1, 30), fill=(255, 255, 255)); d.rectangle((x1 - wh, 22, x1, 30), fill=col)
        else:
            d.rectangle((x0, 22, x0 + wg, 30), fill=(255, 255, 255)); d.rectangle((x0, 22, x0 + wh, 30), fill=col)
    rnd = min(12, 1 + int(12 * min(t, FIGHT_END - 0.01) / FIGHT_END))
    pix_text(d, (LW / 2, 26), "VS", PX, (255, 255, 255))
    pix_text(d, (LW / 2, 44), f"ROUND {rnd}", PX, (255, 230, 120) if (fi // 8) % 2 or t > FIGHT_END else (255, 255, 255))
    # shake
    shake = 0
    for ht, _ in hits:
        if 0 <= t - ht < 0.18: shake = 2 if (fi % 2) else -2
    arena = im.crop((0, 60, LW, 282)); im.paste(arena, (shake, 60 + (shake // 2)))
    d = ImageDraw.Draw(im); d.fontmode = "1"
    # bursts
    for k, ((ht, (hx, hy)), w) in enumerate(zip(hits, who)):
        age = t - ht
        if 0 <= age < 0.5: burst(d, hx + shake, hy, k, age, GOLD if w == 0 else BLUE)
    P = frames[fi]
    flashJ = any(0 <= t - ht < 0.12 and w == 1 for (ht, _), w in zip(hits, who))
    flashF = any(0 <= t - ht < 0.12 and w == 0 for (ht, _), w in zip(hits, who))
    bJ, bF = P[0].copy(), P[1].copy()
    if t > FIGHT_END:
        a = t - FIGHT_END
        bJ = np.array([135.0, 236 - abs(math.sin(a * 7)) * 22]); bF = np.array([AX1 - 22.0, AY1 - 18.0])
    ball(d, bF[0] + shake, bF[1], BLUE, "TF", flashF)
    ball(d, bJ[0] + shake, bJ[1], GOLD, "AJ", flashJ)
    # punch counter / like-follow strip
    d.rectangle((0, 268, LW, 286), fill=(8, 6, 20))
    if li == cfg.get("like_line", 4) and t < C.ends[li] + 0.3:
        if (fi // 6) % 2 == 0:
            hx, hy = 60, 277
            d.polygon([(hx - 6, hy - 2), (hx - 3, hy - 5), (hx, hy - 2), (hx + 3, hy - 5), (hx + 6, hy - 2), (hx, hy + 5)], fill=(255, 60, 90))
        pix_text(d, (150, 277), "LIKE + FOLLOW", PX, (255, 255, 255))
    else:
        pJ, pF = punches(t)
        pix_text(d, (8, 277), f"PUNCHES {pJ:>3}", PX, GOLD, "lm"); pix_text(d, (LW - 8, 277), f"{pF:>3}", PX, BLUE, "rm")
    # end banner
    if t > FIGHT_END:
        a = t - FIGHT_END
        if a > 0.15:
            d.rectangle((14, 112, LW - 14, 176), fill=(10, 8, 24)); d.rectangle((14, 112, LW - 14, 176), outline=GOLD)
            if (fi // 5) % 2 == 0 or a > 1.2: pix_text(d, (LW / 2, 134), "JOSHUA WINS!", PX16, GOLD, shadow=(120, 40, 0))
            pix_text(d, (LW / 2, 160), "MAJORITY DECISION", PX, (255, 255, 255))
            for k in range(40):  # pixel confetti
                x = (k * 37 + int(a * 60) * (k % 3 + 1)) % LW; y = 64 + ((k * 53 + a * (40 + k * 3)) % 210)
                d.rectangle((x, y, x + 1, y + 1), fill=[GOLD, (255, 80, 90), (255, 255, 255), (90, 220, 140)][k % 4])
    # footer
    big = im.resize((W, H), Image.NEAREST).convert("RGBA")
    # host in the TV screen (hi-res), with scanlines
    hc = host.crop((110, 96, 970, 894)).resize((620, 576), Image.BILINEAR).convert("RGBA")
    hc.alpha_composite(SCAN)
    big.paste(hc, (230, 1206), TVM)
    dd = ImageDraw.Draw(big)
    dd.text((W / 2, 1904), cfg["footer"], font=font("PressStart2P-Regular.ttf", 14), fill=(150, 146, 180), anchor="mm")
    return big.convert("RGB")

C.run(frame, end_sound=fanfare())
