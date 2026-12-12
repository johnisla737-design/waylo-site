"""Full-screen themed bouncing-ball ring escape with voiced facts (no captions).
Usage: make_bounce2.py <episode.json> [preview_times]
episode: name, voice, speed, title, tag, footer, theme (galaxy|whiteboard|arcade|chalk|ocean),
         mode (escape|race|speedup), rings, seed, lines: [say, ...]
Each ring's gap is too narrow for the ball until its scheduled opening time, so the rings break
evenly through the video and the final escape lands at the end."""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import themes
cfg = json.load(open(sys.argv[1]))
PREV = sys.argv[2] if len(sys.argv) > 2 else None
work = os.path.join(HERE, "ep_" + cfg["name"]); os.makedirs(work, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 48000
LEAD, GAP = 0.5, 0.35
TH = cfg.get("theme", "galaxy"); MODE = cfg.get("mode", "escape")
TAU = 2 * math.pi
FD = os.path.join(HERE, "fonts_dl")
def F(n, s, var=None): return themes.load_font(os.path.join(FD, n), s, var)
def INTER(n, s): return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/{n}", s)

# ---------------- voice (cached) ----------------
lines = cfg["lines"]
lj = f"{work}/lines.json"
key = json.dumps([lines, cfg.get("voice", "am_fenrir"), cfg.get("speed", 1.1)])
if not (os.path.exists(f"{work}/key.json") and open(f"{work}/key.json").read() == key):
    json.dump(lines, open(lj, "w"))
    subprocess.run([sys.executable, f"{HERE}/tts_local.py", lj, f"{work}/vo", cfg.get("voice", "am_fenrir"), str(cfg.get("speed", 1.1))],
                   check=True, stdout=subprocess.DEVNULL)
    open(f"{work}/key.json", "w").write(key)
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
clips = [rd(f"{work}/vo/t{i}.wav") for i in range(len(lines))]
starts, ends, t = [], [], LEAD
for c in clips:
    starts.append(t); ends.append(t + len(c) / SR); t += len(c) / SR + GAP
N = math.ceil(ends[-1] + 8) * FPS  # simulate long, trim after the escape

# ---------------- physics ----------------
# ---------------- physics ----------------
LAYOUT = cfg.get("layout", "split" if cfg.get("host") else "full")
HOSTED = bool(cfg.get("host"))
SPLIT = LAYOUT in ("split", "split_rev", "theater")      # small-ring geometry
TOPH, BAND1 = 960, 1048          # split: host 0..960, title band, game below
CX = 540
CY = {"full": 1000, "facecam": 960, "split": 1494, "split_rev": 452, "theater": 690}[LAYOUT]
R0, DR = (80, 46) if SPLIT else (118, 50)
NR = cfg.get("rings", 7 if SPLIT else 8)
RMAX = (28 if MODE == "race" else 34) if SPLIT else (36 if MODE == "race" else 44)
BR0 = 15.0 if SPLIT else (18.0 if MODE == "race" else 20.0)
G = 1500.0
QUIET = cfg.get("quiet", False)   # voice only while talking; one sound after the escape
t_first, t_last = 2.4, (ends[-1] + 0.1 if QUIET else ends[-1] - 1.7)
def gap_of(rg, br, t):
    hw = math.asin(min(0.95, br / rg["R"]))
    if t < rg["open"]: return 2 * hw * 0.55, False
    return min(3.2, 2 * hw + 0.5 + 1.0 * (t - rg["open"])), True

def simulate(seed):
    global rng
    rng = np.random.default_rng(seed)
    rings = [dict(R=R0 + DR * k, ang=rng.uniform(0, TAU), w=(1 if k % 2 else -1) * (1.0 + 0.16 * k),
                  open=t_first + (t_last - t_first) * k / (NR - 1), alive=True, broke=-1, by=-1, idx=k) for k in range(NR)]
    if MODE == "race":
        balls = [dict(x=CX - 40, y=CY - 15, vx=-230.0, vy=-90.0, r=BR0, score=0),
                 dict(x=CX + 40, y=CY - 15, vx=230.0, vy=-110.0, r=BR0, score=0)]
    else:
        balls = [dict(x=CX, y=CY - 25, vx=240.0, vy=-100.0, r=BR0, score=0)]

    sub = 8; dt = 1.0 / FPS / sub
    speedf = 1.0; nbroke = 0; esc_t = None; last_by = -1
    frames, bounces, breaks = [], [], []
    for fi in range(N):
        for s_ in range(sub):
            t = fi / FPS + s_ * dt
            for rg in rings: rg["ang"] = (rg["ang"] + rg["w"] * speedf * dt) % TAU
            inner = next((rg for rg in rings if rg["alive"]), None)
            brmax = max(b["r"] for b in balls)
            for bi, b in enumerate(balls):
                if b.get("gone"): continue
                b["vy"] += G * dt; b["x"] += b["vx"] * dt; b["y"] += b["vy"] * dt
                if inner is None:
                    if math.hypot(b["x"] - CX, b["y"] - CY) > 1500: b["gone"] = True
                    continue
                dx, dy = b["x"] - CX, b["y"] - CY; d = math.hypot(dx, dy) or 1e-6
                if d + b["r"] < inner["R"] - 20: b["pass"] = -1
                if d + b["r"] >= inner["R"] - 5:
                    gap, op = gap_of(inner, brmax, t)
                    a = math.atan2(dy, dx) % TAU; rel = (a - inner["ang"]) % TAU
                    hw = math.asin(min(0.95, b["r"] / max(d, b["r"] + 1)))
                    passing = b.get("pass") == inner["idx"] or (op and hw <= rel <= gap - hw)
                    if passing:
                        b["pass"] = inner["idx"]
                        if d - b["r"] > inner["R"] + 5:
                            inner["alive"] = False; inner["broke"] = fi; inner["by"] = bi; b["score"] += 1; last_by = bi
                            breaks.append((t, bi, inner["idx"])); nbroke += 1
                            if MODE == "speedup": speedf = 1 + 0.17 * nbroke
                            inner = next((rg for rg in rings if rg["alive"]), None)
                            if inner is None: esc_t = t
                    else:
                        nx, ny = dx / d, dy / d
                        vn = b["vx"] * nx + b["vy"] * ny
                        if vn > 0:
                            b["vx"] -= 2 * vn * nx; b["vy"] -= 2 * vn * ny
                            sp = math.hypot(b["vx"], b["vy"]); want = min(2300, max(sp * 1.01, 900 * speedf))
                            b["vx"], b["vy"] = b["vx"] / sp * want, b["vy"] / sp * want
                            b["vx"] += rng.normal(0, 40)
                            b["x"], b["y"] = CX + nx * (inner["R"] - 5 - b["r"]), CY + ny * (inner["R"] - 5 - b["r"])
                            b["r"] = min(RMAX, b["r"] + 0.5)
                            bounces.append((t, bi, nbroke))
            if len(balls) == 2 and not any(b.get("gone") for b in balls):
                A, B = balls
                dx, dy = B["x"] - A["x"], B["y"] - A["y"]; d = math.hypot(dx, dy)
                if 0 < d < A["r"] + B["r"]:
                    nx, ny = dx / d, dy / d
                    rv = (A["vx"] - B["vx"]) * nx + (A["vy"] - B["vy"]) * ny
                    if rv > 0:
                        A["vx"] -= rv * nx; A["vy"] -= rv * ny; B["vx"] += rv * nx; B["vy"] += rv * ny
                        if t - max([b_[0] for b_ in bounces[-6:] if b_[1] == 2] or [-1]) > 0.25:
                            bounces.append((t, 2, nbroke))
                    ov = (A["r"] + B["r"] - d) / 2
                    A["x"] -= nx * ov; A["y"] -= ny * ov; B["x"] += nx * ov; B["y"] += ny * ov
        brmax = max(b["r"] for b in balls)
        frames.append({"balls": [(b["x"], b["y"], b["r"], bool(b.get("gone"))) for b in balls],
                       "rings": [(rg["R"], rg["ang"], gap_of(rg, brmax, fi / FPS)[0], rg["alive"], rg["broke"], rg["idx"]) for rg in rings],
                       "spd": speedf, "scores": [b["score"] for b in balls], "left": sum(rg["alive"] for rg in rings)})
    return dict(frames=frames, bounces=bounces, breaks=breaks, esc_t=esc_t, balls=balls, last_by=last_by, rings=rings)

seed = cfg.get("seed", 7)
for _try in range(40):
    S_ = simulate(seed)
    sc_ = [b["score"] for b in S_["balls"]]
    w_ = None if MODE != "race" else (0 if sc_[0] > sc_[1] else 1 if sc_[1] > sc_[0] else S_["last_by"])
    if cfg.get("winner") is None or w_ == cfg["winner"]: break
    seed += 1
frames, bounces, breaks, esc_t, balls, last_by, rings = (S_[k] for k in ("frames", "bounces", "breaks", "esc_t", "balls", "last_by", "rings"))
print("seed", seed, flush=True)
if esc_t is None: print("WARNING: no escape", [rg["alive"] for rg in rings])
DUR = math.ceil(max(ends[-1] + 1.4, (esc_t or ends[-1]) + 2.0))
N = DUR * FPS
frames = frames[:N]
bounces = [b for b in bounces if b[0] < DUR]; breaks = [b for b in breaks if b[0] < DUR]
voice = np.zeros(SR * DUR, np.float32)
for c, s in zip(clips, starts): voice[int(s * SR): int(s * SR) + len(c)] += c
winner = None
if MODE == "race":
    sc = [b["score"] for b in balls]
    winner = 0 if sc[0] > sc[1] else 1 if sc[1] > sc[0] else last_by

# ---------------- audio ----------------
KIND = {"theater": "bell", "galaxy": "bell", "whiteboard": "pluck", "arcade": "square", "chalk": "wood", "ocean": "bloop"}[TH]
def tone(f, kind, dur=0.4):
    n = int(dur * SR); tt = np.arange(n) / SR
    if kind == "bell": s = (np.sin(TAU * f * tt) + 0.4 * np.sin(TAU * 2.76 * f * tt) * np.exp(-tt * 6)) * np.exp(-tt * 7)
    elif kind == "pluck": s = sum(np.sin(TAU * f * h * tt) * np.exp(-tt * (7 + 6 * h)) / h for h in (1, 2, 3, 4))
    elif kind == "square":
        s = np.sign(np.sin(TAU * f * tt)) * np.exp(-tt * 16) * 0.45
    elif kind == "wood": s = (np.sin(TAU * f * tt) + 0.5 * np.sin(TAU * 3.9 * f * tt) * np.exp(-tt * 30)) * np.exp(-tt * 20)
    else: s = np.sin(TAU * np.cumsum(f * (1 + 2.2 * tt)) / SR) * np.exp(-tt * 15)
    return s.astype(np.float32)
def lp(x, k): return np.convolve(x, np.ones(k) / k, "same")
def add(mix, sig, t0, g):
    j = int(t0 * SR)
    if j < 0 or j >= len(mix): return
    mix[j: j + len(sig)] += sig[: len(mix) - j] * g
def break_snd():
    tt = np.arange(int(0.8 * SR)) / SR; nz = rng.normal(0, 1, len(tt))
    if TH in ("galaxy", "theater"): return np.sin(TAU * 60 * tt * (1 - tt * 0.4)) * np.exp(-tt * 6) + lp(nz, 40) * np.exp(-tt * 5) * 1.5
    if TH == "whiteboard": return (tone(784, "pluck", 0.8) + tone(988, "pluck", 0.8)) * 0.8 + nz * np.exp(-tt * 40) * 0.2
    if TH == "arcade":
        crush = np.repeat(nz[::10], 10)[: len(tt)] * np.exp(-tt * 7) * 0.6
        arp = np.zeros_like(tt)
        for k, f in enumerate((523, 659, 784, 1047)):
            j = int(k * 0.05 * SR); s = tone(f, "square", 0.12); arp[j: j + len(s)] += s[: len(arp) - j]
        return crush + arp * 0.7
    if TH == "chalk": return nz * np.exp(-tt * 70) * 0.8 + np.sin(TAU * 110 * tt) * np.exp(-tt * 12)
    s = lp(nz, 60) * np.exp(-tt * 5) * 2.0
    for k, f in enumerate((300, 420, 560)):
        j = int(k * 0.07 * SR); b = tone(f, "bloop", 0.3); s[j: j + len(b)] += b[: len(s) - j] * 0.6
    return s
mix = voice.copy()
scale = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3, 784.0, 880.0]
for i, (bt, bi, nb) in enumerate([] if QUIET else bounces):
    f = scale[i % len(scale)] * (2 if bi == 0 and MODE == "race" else 1)
    if MODE == "speedup": f *= 2 ** (nb / 12)
    if bi == 2: f = 196
    add(mix, tone(f, KIND), bt, 0.09 if KIND != "square" else 0.06)
for bt, _, _ in ([] if QUIET else breaks): add(mix, break_snd(), bt, 0.26)
if esc_t:
    for k, f in enumerate((523.3, 659.3, 784.0, 1046.5, 1318.5)):
        add(mix, tone(f, KIND, 0.7), max(esc_t, ends[-1] + 0.2 if QUIET else 0) + 0.08 * k, 0.16)
if QUIET:
    for s_, e_ in zip(starts, ends):
        a_, b_ = int((s_ - 0.05) * SR), int((e_ + 0.1) * SR); mix[max(0, a_):b_] = voice[max(0, a_):b_]
with wave.open(f"{work}/mix.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())

# ---------------- theme assets ----------------
def hsv(h, s=0.85, v=1.0):
    i = int(h * 6) % 6; f = h * 6 - int(h * 6); p, q, t_ = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    r, g, b = [(v, t_, p), (q, v, p), (p, v, t_), (p, q, v), (t_, p, v), (v, p, q)][i]
    return (int(r * 255), int(g * 255), int(b * 255))
def vgrad(c0, c1, h=H):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c0, np.float32) * (1 - y) + np.array(c1, np.float32) * y
    return Image.fromarray(np.repeat(a, W, 1).astype(np.uint8)).convert("RGBA")
R2 = np.random.default_rng(99)
if TH == "galaxy":
    yy, xx = np.mgrid[0:H, 0:W]
    rr = np.hypot(xx - CX, (yy - CY) * 0.9) / 1100
    a = (np.array([46, 18, 92]) * np.clip(1 - rr, 0, 1)[..., None] + np.array([4, 4, 18]) * np.clip(rr, 0, 1)[..., None])
    BG = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
    neb = Image.new("RGBA", (W, H), (0, 0, 0, 0)); nd = ImageDraw.Draw(neb)
    for (x, y, r_, c) in ((250, 500, 300, (255, 60, 200, 60)), (850, 1500, 340, (40, 200, 255, 55)), (700, 300, 200, (120, 80, 255, 50))):
        nd.ellipse((x - r_, y - r_, x + r_, y + r_), fill=c)
    BG.alpha_composite(neb.filter(ImageFilter.GaussianBlur(120)))
    STARS = [(R2.uniform(0, W), R2.uniform(0, H), R2.uniform(0.6, 2.4), R2.uniform(0, TAU), R2.uniform(1, 4)) for _ in range(320)]
    RCOL = [hsv(k / NR * 0.85 + 0.5) for k in range(NR)]
    GLOW = 9
    TF = F("Orbitron[wght].ttf", 66, "Black"); HF = F("Orbitron[wght].ttf", 40, "Bold"); GF = F("ChakraPetch-Medium.ttf", 36); BF = F("Orbitron[wght].ttf", 120, "Black")
    INK = (255, 255, 255)
elif TH == "whiteboard":
    BG = themes.bg_whiteboard(themes.get("whiteboard"))
    d = ImageDraw.Draw(BG)
    sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sm)
    for _ in range(9):
        x, y = R2.uniform(100, 980), R2.uniform(300, 1750)
        sd.ellipse((x - 160, y - 40, x + 160, y + 40), fill=(150, 160, 175, 18))
    BG.alpha_composite(sm.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(BG)
    if LAYOUT == "full": d.rounded_rectangle((60, 1850, W - 60, 1890), radius=10, fill=(190, 192, 198))
    for k, c in enumerate(() if LAYOUT != "full" else ((30, 30, 30), (30, 80, 200), (200, 40, 40))):
        x = 140 + k * 170
        d.rounded_rectangle((x, 1828, x + 140, 1856), radius=12, fill=(245, 245, 245), outline=(120, 120, 120), width=2)
        d.rectangle((x + 112, 1828, x + 140, 1856), fill=c)
    RCOL = [((30, 30, 34), (30, 80, 200), (205, 40, 40), (30, 140, 60))[k % 4] for k in range(NR)]
    GLOW = 0
    TF = F("PermanentMarker-Regular.ttf", 96); HF = F("PatrickHand-Regular.ttf", 56); GF = F("PatrickHand-Regular.ttf", 48); BF = F("PermanentMarker-Regular.ttf", 130)
    INK = (30, 30, 34)
elif TH == "arcade":
    BG = vgrad((14, 2, 34), (40, 4, 60))
    d = ImageDraw.Draw(BG)
    for _ in range(140):
        x, y = int(R2.uniform(0, W)), int(R2.uniform(0, 1600)); s_ = int(R2.choice([3, 3, 6]))
        d.rectangle((x, y, x + s_, y + s_), fill=(255, 255, 255, int(R2.uniform(60, 200))))
    SCAN = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(SCAN)
    for y in range(0, H, 4): sd.line([(0, y), (W, y)], fill=(0, 0, 0, 46))
    RCOL = [((255, 60, 200), (0, 240, 255), (255, 230, 0), (60, 255, 120))[k % 4] for k in range(NR)]
    GLOW = 10
    TF = F("PressStart2P-Regular.ttf", 58); HF = F("PressStart2P-Regular.ttf", 40); GF = F("ShareTechMono-Regular.ttf", 40); BF = F("PressStart2P-Regular.ttf", 82)
    INK = (255, 255, 255)
    BCOL = [(255, 60, 90), (60, 160, 255)]; BNAME = ["RED", "BLUE"]
elif TH == "chalk":
    BG = themes.bg_chalk(themes.get("chalkboard"))
    RCOL = [((245, 245, 238), (255, 186, 200), (255, 238, 150), (170, 216, 255), (186, 250, 200))[k % 5] for k in range(NR)]
    GLOW = 0
    TF = F("CabinSketch-Bold.ttf", 104); HF = F("CabinSketch-Bold.ttf", 56); GF = F("Schoolbell-Regular.ttf", 46); BF = F("CabinSketch-Bold.ttf", 140)
    INK = (245, 245, 238)
elif TH == "theater":
    SX0, SY0, SX1, SY1 = 70, 200, 1010, 1172
    BG = vgrad((40, 6, 12), (14, 2, 6))
    yy, xx = np.mgrid[0:H, 0:W]
    rr = np.hypot(xx - CX, (yy - CY) * 1.1) / 700
    scr = (np.array([34, 40, 74]) * np.clip(1 - rr, 0, 1)[..., None] + np.array([8, 10, 22]) * np.clip(rr, 0, 1)[..., None])
    scr_im = Image.fromarray(scr.astype(np.uint8)).convert("RGBA")
    BG.paste(scr_im.crop((SX0, SY0, SX1, SY1)), (SX0, SY0))
    OVER = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(OVER)
    for side in (0, 1):  # curtains
        x0, x1 = (0, 150) if side == 0 else (930, W)
        for k in range(10):
            xa = x0 + (x1 - x0) * k / 10; xb = x0 + (x1 - x0) * (k + 1) / 10
            c = (150, 18, 30) if k % 2 else (112, 10, 22)
            od.rectangle((xa, 140, xb, 1250), fill=c + (255,))
        od.line([(x1 if side == 0 else x0, 140), (x1 if side == 0 else x0, 1250)], fill=(70, 4, 12, 255), width=6)
    for k in range(12):  # valance scallops
        x = k * 90
        od.rectangle((x, 140, x + 90, 210), fill=(150, 18, 30, 255))
        od.pieslice((x, 170, x + 90, 250), 0, 180, fill=(150, 18, 30, 255))
        od.arc((x, 170, x + 90, 250), 0, 180, fill=(230, 180, 60, 255), width=6)
    od.rectangle((0, 0, W, 140), fill=(20, 4, 8, 255))
    od.rounded_rectangle((60, 18, W - 60, 128), radius=18, fill=(16, 10, 6, 255), outline=(230, 180, 60, 255), width=6)
    for k in range(22):
        x = 84 + k * 43
        for y in (34, 112):
            od.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 226, 140, 255))
    od.rectangle((0, 1250, W, H), fill=(18, 4, 8, 255))
    od.rectangle((0, SY1, W, 1250), fill=(26, 6, 10, 255))
    for k in range(7):  # seats at the sides of the host
        for x in (20 + k * 0, ):
            pass
    for row, y in enumerate((1660, 1790)):
        for x in list(range(-30, 150, 120)) + list(range(930, 1150, 120)):
            od.rounded_rectangle((x, y, x + 104, y + 150), radius=30, fill=(60 - row * 14, 8, 14, 255))
    OVER.paste(Image.new("RGBA", (SX1 - SX0 - 160, SY1 - 250), (0, 0, 0, 0)), (SX0 + 80, 250))
    RCOL = [((240, 196, 80), (220, 40, 50), (210, 214, 224), (255, 255, 255))[k % 4] for k in range(NR)]
    GLOW = 8
    TF = F("AbrilFatface-Regular.ttf", 70); HF = INTER("InterDisplay-Black.otf", 40); GF = INTER("Inter-Bold.otf", 34); BF = F("AbrilFatface-Regular.ttf", 130)
    INK = (255, 255, 255)
else:  # ocean
    BG = vgrad((24, 150, 196), (4, 18, 58))
    RAYS = Image.new("RGBA", (W + 400, H), (0, 0, 0, 0)); rd_ = ImageDraw.Draw(RAYS)
    for k in range(6):
        x = 80 + k * 230
        rd_.polygon([(x, 0), (x + 90, 0), (x + 420, H), (x + 200, H)], fill=(220, 250, 255, 34))
    RAYS = RAYS.filter(ImageFilter.GaussianBlur(26))
    BUB = [(R2.uniform(0, W), R2.uniform(0, H), R2.uniform(4, 15), R2.uniform(40, 110), R2.uniform(0, TAU)) for _ in range(38)]
    RCOL = [((255, 128, 110), (110, 235, 205), (245, 214, 140), (90, 205, 255))[k % 4] for k in range(NR)]
    GLOW = 7
    TF = INTER("InterDisplay-Black.otf", 92); HF = INTER("InterDisplay-Black.otf", 44); GF = INTER("Inter-Bold.otf", 36); BF = INTER("InterDisplay-Black.otf", 130)
    INK = (255, 255, 255)
if TH != "arcade":
    BCOL = [(235, 50, 60)] if TH == "whiteboard" else [(255, 255, 255)]; BNAME = [""]
if cfg.get("names"): BNAME = cfg["names"]
if cfg.get("colors"): BCOL = [tuple(c) for c in cfg["colors"]]
CHALKMASK = None

# particles: precomputed per break
PARTS = []
for (bt, bi, idx) in breaks:
    R = R0 + DR * idx; final = idx == NR - 1
    n = 70 if final else 34
    for k in range(n):
        a = R2.uniform(0, TAU); sp = R2.uniform(180, 560) * (1.5 if final else 1)
        col = RCOL[idx] if not final or TH == "whiteboard" else RCOL[int(R2.integers(0, NR))]
        PARTS.append((bt, CX + R * math.cos(a), CY + R * math.sin(a), sp * math.cos(a), sp * math.sin(a) - 120,
                      R2.uniform(0.6, 1.1), R2.uniform(4, 11), col))
PG = {"theater": 500, "galaxy": 500, "whiteboard": 900, "arcade": 900, "chalk": 260, "ocean": -260}[TH]

def wob_arc(gd, R, ang, a0, a1, col, width, seed, amp):
    n = max(6, int((a1 - a0) / math.radians(2.5)))
    pts = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; u = a - ang
        rr = R + amp * math.sin(5 * u + seed) + amp * 0.6 * math.sin(13 * u + seed * 2.3)
        pts.append((CX + rr * math.cos(a), CY + rr * math.sin(a)))
    gd.line(pts, fill=col, width=width, joint="curve")

def draw_rings(gd, fr, fi):
    for (R, ang, gap, alive, broke, idx) in fr["rings"]:
        if not alive: continue
        col = RCOL[idx]
        a0, a1 = ang + gap, ang + TAU
        if TH == "arcade":
            seg, step = math.radians(7), math.radians(10)
            a = a0
            while a < a1 - 0.01:
                gd.arc((CX - R, CY - R, CX + R, CY + R), math.degrees(a), math.degrees(min(a + seg, a1)), fill=col, width=11)
                a += step
        elif TH in ("whiteboard", "chalk"):
            wob_arc(gd, R, ang, a0, a1, col, 10 if TH == "whiteboard" else 11, idx * 1.7, 3.0)
            if TH == "whiteboard":
                wob_arc(gd, R + 3, ang, a0 + 0.03, a1 - 0.02, col + (110,), 3, idx * 1.7 + 0.6, 3.5)
        else:
            gd.arc((CX - R, CY - R, CX + R, CY + R), math.degrees(a0), math.degrees(a1), fill=col, width=9)
            if TH == "galaxy":
                pa = ang + gap + math.pi
                px, py = CX + R * math.cos(pa), CY + R * math.sin(pa)
                gd.ellipse((px - 11, py - 11, px + 11, py + 11), fill=col)
                gd.ellipse((px - 5, py - 7, px + 1, py - 1), fill=(255, 255, 255))

def draw_parts(gd, t):
    for (bt, x0, y0, vx, vy, life, sz, col) in PARTS:
        age = t - bt
        if age < 0 or age > life: continue
        k = age / life
        x = x0 + vx * age; y = y0 + vy * age + 0.5 * PG * age * age
        s = sz * (1 - k * 0.7)
        al = int(255 * (1 - k))
        if TH in ("galaxy", "theater"):
            gd.polygon([(x, y - 2.2 * s), (x + 0.6 * s, y), (x, y + 2.2 * s), (x - 0.6 * s, y)], fill=col + (al,))
            gd.polygon([(x - 2.2 * s, y), (x, y + 0.6 * s), (x + 2.2 * s, y), (x, y - 0.6 * s)], fill=col + (al,))
        elif TH == "arcade":
            q = int(s * 1.3) // 3 * 3 + 3
            gd.rectangle((x - q, y - q, x + q, y + q), fill=col + (al,))
        elif TH == "whiteboard":
            pts = [(x + s * 1.3 * (0.7 + 0.5 * math.sin(j * 2.1 + x)) * math.cos(j * TAU / 7),
                    y + s * 1.3 * (0.7 + 0.5 * math.cos(j * 1.7 + y)) * math.sin(j * TAU / 7)) for j in range(7)]
            gd.polygon(pts, fill=col + (al,))
        elif TH == "chalk":
            gd.ellipse((x - s, y - s, x + s, y + s), fill=(235, 235, 228, int(al * 0.8)))
        else:
            gd.ellipse((x - s, y - s, x + s, y + s), outline=(235, 250, 255, al), width=3)

def draw_balls(gd, fi):
    fr = frames[fi]
    for bi, (x, y, r, gone) in enumerate(fr["balls"]):
        if gone: continue
        col = BCOL[bi]
        hist = [frames[j]["balls"][bi] for j in range(max(0, fi - 12), fi)]
        for k, (tx, ty, tr, tg) in enumerate(hist):
            if tg: continue
            f = (k + 1) / (len(hist) + 1)
            if TH == "galaxy":
                c = hsv((0.5 + 0.35 * f) % 1, 0.6, 1.0); rr = r * f * 0.85
                gd.ellipse((tx - rr, ty - rr, tx + rr, ty + rr), fill=c + (int(200 * f),))
            elif TH == "theater":
                rr = r * f * 0.8; gd.ellipse((tx - rr, ty - rr, tx + rr, ty + rr), fill=(255, 210, 110, int(170 * f)))
            elif TH == "arcade":
                q = r * f * 0.7
                gd.rectangle((tx - q, ty - q, tx + q, ty + q), fill=col + (int(180 * f),))
            elif TH == "whiteboard":
                if k % 2 == 0: gd.ellipse((tx - 4, ty - 4, tx + 4, ty + 4), fill=(150, 150, 160, 255))
            elif TH == "chalk":
                rr = r * f * 0.6; gd.ellipse((tx - rr, ty - rr, tx + rr, ty + rr), fill=(240, 240, 232, int(120 * f)))
            else:
                if k % 3 == 0:
                    rr = 3 + 5 * f; gd.ellipse((tx - rr, ty - rr, tx + rr, ty + rr), outline=(230, 250, 255, int(220 * f)), width=2)
        if TH == "ocean":
            gd.ellipse((x - r, y - r, x + r, y + r), fill=(200, 240, 255, 80), outline=(255, 255, 255, 235), width=5)
            gd.ellipse((x - r * 0.55, y - r * 0.6, x - r * 0.15, y - r * 0.25), fill=(255, 255, 255, 230))
        elif TH == "whiteboard":
            gd.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=(30, 30, 34), width=5)
            gd.arc((x - r * 0.6, y - r * 0.6, x + r * 0.3, y + r * 0.3), 190, 260, fill=(255, 200, 200), width=5)
        else:
            gd.ellipse((x - r, y - r, x + r, y + r), fill=col)
            if TH == "arcade":
                gd.ellipse((x - r * 0.5, y - r * 0.55, x - r * 0.1, y - r * 0.15), fill=(255, 255, 255, 200))

def dyn_bg(img, t):
    if TH == "galaxy":
        d = ImageDraw.Draw(img)
        for (x, y, s, ph, w) in STARS:
            yy_ = (y + t * 14 * s) % H
            b = 0.55 + 0.45 * math.sin(t * w + ph)
            c = int(255 * b)
            d.ellipse((x - s, yy_ - s, x + s, yy_ + s), fill=(c, c, min(255, c + 20)))
    elif TH == "arcade":
        d = ImageDraw.Draw(img)
        hz = {"full": 1640, "split": 1860}.get(LAYOUT, 99999)
        if hz > H: return
        d.rectangle((0, hz, W, H), fill=(18, 0, 30))
        for k in range(-12, 13):
            d.line([(CX + k * 40, hz), (CX + k * 260, H)], fill=(255, 40, 200), width=2)
        off = (t * 0.9) % 1
        for k in range(10):
            z = (k + off) / 10
            y = hz + (H - hz) * z * z
            d.line([(0, y), (W, y)], fill=(255, 40, 200), width=2)
        d.line([(0, hz), (W, hz)], fill=(0, 240, 255), width=3)
    elif TH == "ocean":
        ox = int(200 + 60 * math.sin(t * 0.6))
        img.alpha_composite(RAYS.crop((ox, 0, ox + W, H)))
        d = ImageDraw.Draw(img)
        for (x, y, s, v, ph) in BUB:
            yy_ = (y - t * v) % (H + 60) - 30
            xx_ = x + 12 * math.sin(t * 1.3 + ph)
            d.ellipse((xx_ - s, yy_ - s, xx_ + s, yy_ + s), outline=(220, 250, 255, 120), width=2)

def backout(x):
    x = min(1, max(0, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def text_c(d, y, s, font, fill, **kw):
    d.text((W / 2 - font.getlength(s) / 2, y), s, font=font, fill=fill, **kw)

BANDSTY = {"galaxy": ((120, 64, 255), (255, 255, 255)), "whiteboard": ((248, 248, 244), (30, 30, 34)),
           "arcade": ((10, 0, 24), (255, 255, 255)), "chalk": ((122, 84, 52), (245, 245, 238)), "ocean": ((0, 56, 110), (255, 255, 255))}
def hud_split(d, fr, t):
    bc, tc = BANDSTY[TH]
    d.rectangle((0, TOPH, W, BAND1), fill=bc + (255,))
    if TH == "arcade":
        d.line([(0, TOPH + 2), (W, TOPH + 2)], fill=(0, 240, 255), width=5); d.line([(0, BAND1 - 3), (W, BAND1 - 3)], fill=(255, 40, 200), width=5)
    elif TH == "whiteboard":
        d.line([(0, TOPH + 2), (W, TOPH + 2)], fill=(30, 30, 34), width=5); d.line([(0, BAND1 - 3), (W, BAND1 - 3)], fill=(30, 30, 34), width=5)
    elif TH == "chalk":
        d.line([(0, BAND1 - 4), (W, BAND1 - 4)], fill=(150, 108, 70), width=8)
    title = cfg["title"]
    f = TF
    while f.size > 20 and (f.getbbox("Ag")[3] - f.getbbox("Ag")[1] > 62 or f.getlength(title) > W - 80): f = f.font_variant(size=f.size - 2)
    bb = f.getbbox(title); ty = (TOPH + BAND1) / 2 - (bb[1] + bb[3]) / 2
    if TH == "arcade":
        parts = [(BNAME[0], BCOL[0]), (" vs ", (255, 255, 255)), (BNAME[1], BCOL[1])]
        x = W / 2 - sum(f.getlength(p) for p, _ in parts) / 2
        for p, c in parts: d.text((x, ty), p, font=f, fill=c); x += f.getlength(p)
    else:
        if TH == "whiteboard":
            tw = f.getlength(title); d.rectangle((W / 2 - tw / 2 - 14, ty + bb[3] - 26, W / 2 + tw / 2 + 14, ty + bb[3] + 4), fill=(255, 230, 0, 160))
        text_c(d, ty, title, f, tc)
    hf = HF.font_variant(size=int(HF.size * 0.72))
    y = BAND1 + 14
    ink = (30, 30, 34) if TH == "whiteboard" else (255, 255, 255)
    if MODE == "race":
        s0, s1 = fr["scores"]
        parts = [(f"{BNAME[0]} {s0}", BCOL[0]), ("  :  ", (255, 255, 255)), (f"{s1} {BNAME[1]}", BCOL[1])]
        x = W / 2 - sum(hf.getlength(p) for p, _ in parts) / 2
        for p, c in parts: d.text((x, y), p, font=hf, fill=c); x += hf.getlength(p)
    elif MODE == "speedup":
        text_c(d, y, f"SPEED x{fr['spd']:.1f}   RINGS LEFT: {fr['left']}", hf, ink)
    else:
        text_c(d, y, f"RINGS LEFT: {fr['left']}", hf, ink)
    if t >= starts[-1] - 0.2:
        ff = INTER("Inter-Medium.otf", 26)
        text_c(d, 1878, cfg.get("footer", ""), ff, (110, 110, 120) if TH == "whiteboard" else (210, 210, 220))

def race_line(d, fr, y, f):
    s0, s1 = fr["scores"]
    parts = [(f"{BNAME[0]} {s0}", BCOL[0]), ("  :  ", (255, 255, 255)), (f"{s1} {BNAME[1]}", BCOL[1])]
    x = W / 2 - sum(f.getlength(p) for p, _ in parts) / 2
    for p, c in parts:
        d.text((x, y), p, font=f, fill=c, stroke_width=3, stroke_fill=(0, 0, 0)); x += f.getlength(p)
def footer_at(d, t, y, col=(230, 230, 236)):
    if t >= starts[-1] - 0.2:
        ff = INTER("Inter-Medium.otf", 26)
        text_c(d, y, cfg.get("footer", ""), ff, col, stroke_width=3, stroke_fill=(0, 0, 0))
def hud_rev(d, fr, t):
    BY0, BY1 = 872, 960
    bc, tc = BANDSTY.get(TH, ((20, 20, 30), (255, 255, 255)))
    d.rectangle((0, BY0, W, BY1), fill=bc + (255,))
    if TH == "arcade":
        d.line([(0, BY0 + 2), (W, BY0 + 2)], fill=(0, 240, 255), width=5); d.line([(0, BY1 - 3), (W, BY1 - 3)], fill=(255, 40, 200), width=5)
    f = TF
    while f.size > 20 and (f.getbbox("Ag")[3] - f.getbbox("Ag")[1] > 54 or f.getlength(cfg["title"]) > W - 80): f = f.font_variant(size=f.size - 2)
    bb = f.getbbox(cfg["title"]); ty = (BY0 + BY1) / 2 - (bb[1] + bb[3]) / 2
    if MODE == "race":
        parts = [(BNAME[0], BCOL[0]), (" vs ", (255, 255, 255)), (BNAME[1], BCOL[1])]
        x = W / 2 - sum(f.getlength(p) for p, _ in parts) / 2
        for p, c in parts: d.text((x, ty), p, font=f, fill=c); x += f.getlength(p)
        race_line(d, fr, 26, HF.font_variant(size=int(HF.size * 0.7)))
    else:
        text_c(d, ty, cfg["title"], f, tc)
        text_c(d, 26, f"RINGS LEFT: {fr['left']}", HF.font_variant(size=int(HF.size * 0.7)), INK)
    footer_at(d, t, 1880)
CARDS = {c["line"]: c for c in cfg.get("cards", [])}
CBIG = F("Orbitron[wght].ttf", 104, "Black"); CSM = F("ChakraPetch-Bold.ttf", 40)
def hud_face(d, fr, t):
    tf = TF.font_variant(size=int(TF.size * 0.8))
    tw = tf.getlength(cfg["title"])
    d.rounded_rectangle((W / 2 - tw / 2 - 34, 58, W / 2 + tw / 2 + 34, 58 + tf.size + 34), radius=40, fill=(120, 64, 255, 255))
    text_c(d, 72, cfg["title"], tf, (255, 255, 255))
    li = max([i for i, s0 in enumerate(starts) if t >= s0 - 0.1] or [0])
    c = CARDS.get(li)
    if c and t <= ends[li] + 0.35:
        k = backout((t - starts[li] + 0.1) / 0.35)
        if k > 0.05:
            big, sm = c["big"], c.get("small", "")
            bw = max(CBIG.getlength(big), CSM.getlength(sm)) + 80
            card = Image.new("RGBA", (int(bw) + 20, 240), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
            cd.rounded_rectangle((6, 6, bw, 226), radius=34, fill=(255, 255, 255, 240), outline=(120, 64, 255, 255), width=8)
            cd.text((bw / 2 + 3 - CBIG.getlength(big) / 2, 22), big, font=CBIG, fill=(40, 16, 90))
            cd.text((bw / 2 + 3 - CSM.getlength(sm) / 2, 160), sm, font=CSM, fill=(120, 64, 255))
            cs = card.resize((max(1, int(card.width * k)), max(1, int(card.height * k))), Image.BILINEAR)
            d._image.alpha_composite(cs, (int(W / 2 - cs.width / 2), int(330 - cs.height / 2)))
    lab = f"RINGS LEFT: {fr['left']}"
    hf = HF.font_variant(size=int(HF.size * 0.8))
    d.text((W - 50 - hf.getlength(lab), 1600), lab, font=hf, fill=INK)
    if t >= starts[-1] - 0.2:
        ff = INTER("Inter-Medium.otf", 26); ft = cfg.get("footer", "")
        d.text((W - 50 - ff.getlength(ft), 1680), ft, font=ff, fill=(210, 210, 220))
def hud_theater(d, fr, t):
    tf = TF
    while tf.getlength(cfg["title"]) > W - 260: tf = tf.font_variant(size=tf.size - 2)
    bb = tf.getbbox(cfg["title"])
    d.text((W / 2 - tf.getlength(cfg["title"]) / 2, 73 - (bb[1] + bb[3]) / 2), cfg["title"], font=tf, fill=(255, 214, 90))
    hf = HF.font_variant(size=int(HF.size * 0.7))
    text_c(d, 262, f"RINGS LEFT: {fr['left']}", hf, (255, 226, 160))
    footer_at(d, t, 1125)
def hud(d, fr, t, fi):
    if LAYOUT == "split": return hud_split(d, fr, t)
    if LAYOUT == "split_rev": return hud_rev(d, fr, t)
    if LAYOUT == "facecam": return hud_face(d, fr, t)
    if LAYOUT == "theater": return hud_theater(d, fr, t)
    title = cfg["title"]; tag = cfg.get("tag", "")
    if TH == "galaxy":
        tw = TF.getlength(title)
        d.rounded_rectangle((W / 2 - tw / 2 - 40, 130, W / 2 + tw / 2 + 40, 226), radius=48, fill=(120, 64, 255, 255))
        text_c(d, 140, title, TF, INK)
        text_c(d, 250, tag, GF, (200, 190, 255))
    elif TH == "whiteboard":
        tw = TF.getlength(title)
        d.rectangle((W / 2 - tw / 2 - 20, 205, W / 2 + tw / 2 + 20, 250), fill=(255, 230, 0, 150))
        text_c(d, 120, title, TF, INK)
        text_c(d, 270, tag, GF, (200, 40, 40))
    elif TH == "arcade":
        parts = [(BNAME[0], BCOL[0]), (" vs ", (255, 255, 255)), (BNAME[1], BCOL[1])]
        tw = sum(TF.getlength(p) for p, _ in parts); x = W / 2 - tw / 2
        for p, c in parts:
            d.text((x + 6, 146), p, font=TF, fill=(80, 0, 80)); d.text((x, 140), p, font=TF, fill=c); x += TF.getlength(p)
        text_c(d, 250, tag, GF, (0, 240, 255))
    elif TH == "chalk":
        text_c(d, 110, title, TF, INK)
        tw = TF.getlength(title)
        d.line([(W / 2 - tw / 2, 238), (W / 2 + tw / 2, 232)], fill=(255, 238, 150), width=6)
        text_c(d, 262, tag, GF, (255, 238, 150))
    else:
        tw = TF.getlength(title)
        d.rounded_rectangle((W / 2 - tw / 2 - 40, 122, W / 2 + tw / 2 + 40, 236), radius=57, fill=(0, 50, 100, 170))
        text_c(d, 130, title, TF, INK)
        text_c(d, 262, tag, GF, (200, 245, 255))
    # bottom hud
    y = 1560
    if MODE == "race":
        s0, s1 = fr["scores"]
        parts = [(f"{BNAME[0]} {s0}", BCOL[0]), ("  :  ", (255, 255, 255)), (f"{s1} {BNAME[1]}", BCOL[1])]
        tw = sum(HF.getlength(p) for p, _ in parts); x = W / 2 - tw / 2
        for p, c in parts:
            d.text((x, y), p, font=HF, fill=c); x += HF.getlength(p)
    elif MODE == "speedup":
        text_c(d, y, f"SPEED x{fr['spd']:.1f}   RINGS LEFT: {fr['left']}", HF, INK)
    else:
        lab = f"RINGS LEFT: {fr['left']}"
        if TH == "galaxy": text_c(d, y, lab, HF, INK)
        elif TH == "whiteboard": text_c(d, y, lab, HF, INK)
        else: text_c(d, y, lab, HF, INK, stroke_width=3, stroke_fill=(0, 30, 60))
    if t >= starts[-1] - 0.2:
        ft = cfg.get("footer", "")
        fc = (110, 110, 120) if TH == "whiteboard" else (200, 200, 210)
        text_c(d, 1750 if TH == "whiteboard" else 1780, ft, GF if TH in ("whiteboard", "chalk") else INTER("Inter-Medium.otf", 28), fc)

BANNER = None
def banner_img():
    s = "ESCAPED!" if MODE != "race" else f"{BNAME[winner]} WINS!"
    col = {"theater": (255, 214, 90), "galaxy": (255, 230, 80), "whiteboard": (205, 40, 40), "chalk": (255, 238, 150), "ocean": (255, 255, 255)}.get(TH)
    if MODE == "race": col = BCOL[winner]
    f = BF
    while f.getlength(s) > W - 80: f = f.font_variant(size=f.size - 6)
    im = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sw = 0 if TH in ("whiteboard", "chalk") else 10
    sf = (20, 10, 40) if TH != "ocean" else (0, 40, 80)
    d.text((W / 2 - f.getlength(s) / 2, 60), s, font=f, fill=col, stroke_width=sw, stroke_fill=sf)
    if TH == "whiteboard":
        d.line([(120, 240), (W - 120, 232)], fill=(255, 230, 0, 170), width=26)
        d.text((W / 2 - f.getlength(s) / 2, 60), s, font=f, fill=col)
    return im

def frame(fi):
    global CHALKMASK, BANNER
    t = fi / FPS; fr = frames[fi]
    img = BG.copy()
    dyn_bg(img, t)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(L)
    draw_rings(gd, fr, fi); draw_parts(gd, t); draw_balls(gd, fi)
    if TH == "chalk": L = themes.fx_chalk(L)
    ox = oy = 0
    for (bt, _, idx) in breaks:
        a = t - bt
        if 0 <= a < 0.22:
            amp = (26 if idx == NR - 1 else 9) * (1 - a / 0.22)
            ox, oy = int(amp * math.sin(a * 110)), int(amp * math.cos(a * 90))
    if ox or oy:
        S = Image.new("RGBA", (W, H), (0, 0, 0, 0)); S.paste(L, (ox, oy)); L = S
    if GLOW:
        g = L.filter(ImageFilter.GaussianBlur(GLOW)); img.alpha_composite(g)
        if TH != "ocean": img.alpha_composite(g)
    img.alpha_composite(L)
    if TH == "theater": img.alpha_composite(OVER)
    if HOSTED:
        hfull = host_frame(fi)
        if LAYOUT == "split":
            img.paste(hfull.crop((0, HOST_Y0, W, HOST_Y0 + TOPH)), (0, 0))
        elif LAYOUT == "split_rev":
            img.paste(hfull.crop((0, HOST_Y0, W, HOST_Y0 + 960)), (0, 960))
        elif LAYOUT == "facecam":
            D = 400; fc = hfull.crop((60, 120, 1020, 1080)).resize((D, D), Image.LANCZOS).convert("RGBA"); fc.putalpha(FMASK)
            ImageDraw.Draw(img).ellipse((40 - 10, 1480 - 10, 40 + D + 10, 1480 + D + 10), fill=(120, 64, 255, 255))
            img.alpha_composite(fc, (40, 1480))
        elif LAYOUT == "theater":
            hw_, hh_ = 740, 700
            th_ = hfull.crop((0, 110, W, 110 + int(W * hh_ / hw_))).resize((hw_, hh_), Image.LANCZOS)
            dd = ImageDraw.Draw(img); x0 = (W - hw_) // 2; y0 = 1200
            dd.rounded_rectangle((x0 - 12, y0 - 12, x0 + hw_ + 12, y0 + hh_ + 12), radius=26, fill=(230, 180, 60))
            img.paste(th_, (x0, y0))
    T = Image.new("RGBA", (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(T)
    hud(td, fr, t, fi)
    if TH == "chalk": T = themes.fx_chalk(T)
    img.alpha_composite(T)
    if esc_t and t >= esc_t:
        if BANNER is None: BANNER = banner_img()
        k = backout((t - esc_t) / 0.4)
        if k > 0.02:
            b = BANNER.resize((max(1, int(W * k)), max(1, int(300 * k))), Image.BILINEAR)
            img.alpha_composite(b, (int(W / 2 - b.width / 2), int(CY - b.height / 2)))
        fa = 1 - (t - esc_t) / 0.3
        if fa > 0 and TH != "whiteboard":
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * fa))))
    if TH == "arcade": img.alpha_composite(SCAN)
    return img.convert("RGB")

HOST_Y0 = 150
FMASK = Image.new("L", (400, 400), 0); ImageDraw.Draw(FMASK).ellipse((0, 0, 399, 399), fill=255)
if HOSTED:
    with wave.open(f"{work}/voice.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(voice, -1, 1) * 32767).astype(np.int16).tobytes())
    json.dump({"starts": starts, "ends": ends}, open(f"{work}/timing.json", "w"))
    hkey = json.dumps([key, cfg["host"], DUR])
    if not (os.path.exists(f"{work}/a2d.mp4") and os.path.exists(f"{work}/a2d.key") and open(f"{work}/a2d.key").read() == hkey):
        subprocess.run([sys.executable, f"{HERE}/render_2d.py", f"{work}/voice.wav", f"{work}/timing.json", f"{work}/a2d.mp4"], check=True,
                       env={**os.environ, "DUR": str(DUR), "SWEATER_STYLE": cfg["host"], "EPISODE": os.path.abspath(sys.argv[1])},
                       stdout=subprocess.DEVNULL)
        open(f"{work}/a2d.key", "w").write(hkey)
    _dec = None
    def host_frame(fi):
        global _dec
        if PREV:
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{fi / FPS:.3f}", "-i", f"{work}/a2d.mp4", "-frames:v", "1",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        else:
            if _dec is None:
                _dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", f"{work}/a2d.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                        stdout=subprocess.PIPE)
            raw = _dec.stdout.read(1080 * 1400 * 3)
            if len(raw) < 1080 * 1400 * 3: raw = host_frame.last
        host_frame.last = raw
        return Image.frombytes("RGB", (1080, 1400), raw)
    host_frame.last = bytes(1080 * 1400 * 3)

out = os.path.join(HERE, cfg["name"] + ".mp4")
print("dur", DUR, "bounces", len(bounces), "breaks", [round(b[0], 1) for b in breaks], "esc", esc_t and round(esc_t, 2),
      "speech end", round(ends[-1], 2), "winner", winner, flush=True)
if PREV:
    for ts in PREV.split(","):
        frame(min(N - 1, int(((esc_t or 0) + 0.7 if ts == "LAST" else float(ts)) * FPS))).save(f"{work}/prev_{ts}.png")
    sys.exit()
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", f"{work}/mix.wav", "-t", str(DUR), "-af", "loudnorm=I=-14:TP=-1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                        "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for fi in range(N):
    enc.stdin.write(frame(fi).tobytes())
enc.stdin.close(); enc.wait()
print("wrote", out, DUR)
