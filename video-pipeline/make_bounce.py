"""Brain-rot split screen: facts with word-by-word captions on top, bouncing-ball ring escape game below.
Usage: make_bounce.py <episode.json>   (episode: name, voice, speed, title, footer, lines:[{say, show}])"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(sys.argv[1]))
work = os.path.join(HERE, "ep_" + cfg["name"]); os.makedirs(work, exist_ok=True)
W, H, FPS, SR = 1080, 1920, 30, 48000
LEAD, GAP = 0.4, 0.35

# ---------- voice ----------
json.dump([l["say"] for l in cfg["lines"]], open(f"{work}/lines.json", "w"))
subprocess.run([sys.executable, f"{HERE}/tts_local.py", f"{work}/lines.json", f"{work}/vo", cfg.get("voice", "am_fenrir"), str(cfg.get("speed", 1.15))],
               check=True, stdout=subprocess.DEVNULL)
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
clips = [rd(f"{work}/vo/t{i}.wav") for i in range(len(cfg["lines"]))]
starts, ends, t = [], [], LEAD
for c in clips:
    starts.append(t); ends.append(t + len(c) / SR); t += len(c) / SR + GAP
DUR = math.ceil(ends[-1] + 1.2)
N = DUR * FPS
voice = np.zeros(SR * DUR, np.float32)
for c, s in zip(clips, starts): voice[int(s * SR): int(s * SR) + len(c)] += c

# ---------- physics (simulate first, so we know the bounce times) ----------
CX, CY = 540, 1450
rng = np.random.default_rng(cfg.get("seed", 7))
def new_rings():
    rs = []
    for k in range(7):
        rs.append({"R": 130 + k * 52, "ang": rng.uniform(0, 2 * math.pi), "w": (1 if k % 2 else -1) * (1.3 + 0.25 * k),
                   "gap": math.radians(58 - k * 2), "hue": (k / 7.0), "alive": True, "broke": -1})
    return rs
rings = new_rings()
bx, by, vx, vy, br = CX, CY - 20, 260.0, -120.0, 22.0
G = 1500.0
frames, bounces, breaks = [], [], []
sub = 8
dt = 1.0 / FPS / sub
trail = []
for fi in range(N):
    for _ in range(sub):
        vy += G * dt; bx += vx * dt; by += vy * dt
        for rg in rings: rg["ang"] = (rg["ang"] + rg["w"] * dt) % (2 * math.pi)
        inner = next((rg for rg in rings if rg["alive"]), None)
        if inner is None:
            rings = new_rings(); bx, by, vx, vy, br = CX, CY - 20, 220.0, -150.0, 22.0; continue
        dx, dy = bx - CX, by - CY; d = math.hypot(dx, dy)
        if d + br >= inner["R"] - 6:
            a = math.atan2(dy, dx) % (2 * math.pi)
            rel = (a - inner["ang"]) % (2 * math.pi)
            if rel < inner["gap"]:
                if d - br > inner["R"] + 6:
                    inner["alive"] = False; inner["broke"] = fi; breaks.append(fi / FPS)
            else:
                nx, ny = dx / d, dy / d
                vn = vx * nx + vy * ny
                if vn > 0:
                    vx -= 2 * vn * nx; vy -= 2 * vn * ny
                    sp = math.hypot(vx, vy); want = max(sp * 1.01, 900)
                    vx, vy = vx / sp * want, vy / sp * want
                    vx += rng.normal(0, 40)
                    bx, by = CX + nx * (inner["R"] - 6 - br), CY + ny * (inner["R"] - 6 - br)
                    br = min(60, br + 0.8)
                    bounces.append(fi / FPS)
    if not any(rg["alive"] for rg in rings) or math.hypot(bx - CX, by - CY) > 900:
        rings = new_rings(); bx, by, vx, vy, br = CX, CY - 20, 220.0, -150.0, 22.0
    trail.append((bx, by)); trail = trail[-14:]
    frames.append({"b": (bx, by, br), "trail": list(trail),
                   "rings": [(rg["R"], rg["ang"], rg["gap"], rg["hue"], rg["alive"], rg["broke"]) for rg in rings]})

# ---------- audio: voice + bounce notes + break booms ----------
mix = voice * 1.0
notes = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3, 587.3, 659.3, 784.0, 880.0]
tp = np.arange(int(0.35 * SR)) / SR
for i, bt in enumerate(bounces):
    f = notes[i % len(notes)]
    s = (np.sin(2 * np.pi * f * tp) + 0.3 * np.sin(4 * np.pi * f * tp)) * np.exp(-tp * 9) * 0.10
    j = int(bt * SR); mix[j: j + len(s)] += s[: max(0, len(mix) - j)]
tb = np.arange(int(0.6 * SR)) / SR
boom = (np.sin(2 * np.pi * 70 * tb * (1 - tb * 0.5)) * np.exp(-tb * 7) + rng.normal(0, 1, len(tb)) * np.exp(-tb * 25) * 0.4) * 0.28
for bt in breaks:
    j = int(bt * SR); mix[j: j + len(boom)] += boom[: max(0, len(mix) - j)]
with wave.open(f"{work}/mix.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())

# ---------- drawing ----------
BLACK = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 96)
CAPF = {z: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", z) for z in (92, 80, 70)}
SM = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 34)
TINY = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 26)
def hsv(h, s=0.85, v=1.0):
    i = int(h * 6) % 6; f = h * 6 - int(h * 6); p, q, t_ = v * (1 - s), v * (1 - f * s), v * (1 - (1 - f) * s)
    r, g, b = [(v, t_, p), (q, v, p), (p, v, t_), (p, q, v), (t_, p, v), (v, p, q)][i]
    return (int(r * 255), int(g * 255), int(b * 255))
top = Image.new("RGB", (W, 960))
ta = np.zeros((960, W, 3), np.float32)
yy = np.linspace(0, 1, 960)[:, None]
ta[:] = (np.array([28, 12, 60]) * (1 - yy) + np.array([90, 20, 90]) * yy)[:, None, :].reshape(960, 1, 3)
TOP = Image.fromarray(ta.astype(np.uint8)).convert("RGBA")
BOT = Image.new("RGBA", (W, 960), (8, 8, 14, 255))

def phrase_at(li, t):
    words = cfg["lines"][li]["show"].split()
    s, e = starts[li], ends[li]
    wts = np.array([len(w) + 2 for w in words], float); cum = np.cumsum(wts) / wts.sum()
    p = (t - s) / max(0.01, e - s)
    k = int(np.searchsorted(cum, min(max(p, 0), 0.9999)))
    chunk = 3
    c0 = (k // chunk) * chunk
    return words[c0: c0 + chunk], k - c0, p

NC = bool(os.environ.get("NOCAP"))
GY, LABY, FTY, TTY = (500, 1520, 1600, 330) if NC else (960, 880, 900, 90)
def frame(fi):
    t = fi / FPS
    li = 0
    for i, s in enumerate(starts):
        if t >= s - 0.15: li = i
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    if not NC: img.alpha_composite(TOP, (0, 0))
    else: img.alpha_composite(BOT, (0, 0)); img.alpha_composite(BOT, (0, 960))
    d = ImageDraw.Draw(img)
    title = cfg.get("title", "BRAIN ROT FACTS")
    d.rounded_rectangle((W / 2 - SM.getlength(title) / 2 - 30, TTY, W / 2 + SM.getlength(title) / 2 + 30, TTY + 60), radius=30, fill=(255, 220, 40))
    d.text((W / 2 - SM.getlength(title) / 2, TTY + 10), title, font=SM, fill=(20, 10, 40))
    words, cur, p = phrase_at(li, t)
    if not os.environ.get("NOCAP") and t <= ends[li] + GAP and words:
        f = CAPF[92]
        for z in (92, 80, 70):
            f = CAPF[z]
            if f.getlength(" ".join(words)) < W - 100: break
        line = " ".join(words); x = (W - f.getlength(line)) / 2; y = 430
        for j, w in enumerate(words):
            col = (255, 230, 40) if j == cur else (255, 255, 255)
            pop = 1.0
            d.text((x, y), w, font=f, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))
            x += f.getlength(w + " ")
    if li == len(starts) - 1:
        ft = cfg.get("footer", "")
        d.text((W / 2 - TINY.getlength(ft) / 2, FTY), ft, font=TINY, fill=(200, 180, 230))
    # ---- game ----
    g = BOT.copy(); gd = ImageDraw.Draw(g)
    F = frames[fi]
    oy = -960
    for (R, ang, gap, hue, alive, broke) in F["rings"]:
        col = hsv((hue + t * 0.05) % 1.0)
        if alive:
            a0 = math.degrees(ang + gap); a1 = math.degrees(ang) + 360
            gd.arc((CX - R, CY + oy - R, CX + R, CY + oy + R), a0, a1, fill=col, width=10)
        elif broke >= 0 and fi - broke < 18:
            k = (fi - broke) / 18
            for m in range(24):
                aa = 2 * math.pi * m / 24
                rr = R + k * 220
                px, py = CX + rr * math.cos(aa), CY + oy + rr * math.sin(aa) + k * k * 160
                gd.ellipse((px - 7 * (1 - k) - 1, py - 7 * (1 - k) - 1, px + 7 * (1 - k) + 1, py + 7 * (1 - k) + 1), fill=col)
    bx, by, br = F["b"]
    for k, (tx, ty) in enumerate(F["trail"]):
        rr = br * (k + 1) / len(F["trail"]) * 0.8
        c = hsv((t * 0.2) % 1, 0.6, 0.5 + 0.5 * k / len(F["trail"]))
        gd.ellipse((tx - rr, ty + oy - rr, tx + rr, ty + oy + rr), fill=c)
    gd.ellipse((bx - br, by + oy - br, bx + br, by + oy + br), fill=(255, 255, 255))
    glow = g.filter(ImageFilter.GaussianBlur(10))
    out = BOT.copy(); out.alpha_composite(glow); out.alpha_composite(g)
    img.alpha_composite(out, (0, GY))
    d = ImageDraw.Draw(img)
    alive = sum(1 for r_ in F["rings"] if r_[4])
    lab = f"RINGS LEFT: {alive}"
    d.text((W / 2 - SM.getlength(lab) / 2, LABY), lab, font=SM, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    if not NC: d.rectangle((0, 956, W, 964), fill=(255, 220, 40))
    return img.convert("RGB")

out = os.path.join(HERE, cfg["name"] + ".mp4")
if len(sys.argv) > 2:
    for ts in sys.argv[2].split(","):
        frame(int(float(ts) * FPS)).save(f"{work}/prev_{ts}.png")
    print("preview", DUR, "bounces", len(bounces), "breaks", len(breaks)); sys.exit()
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", f"{work}/mix.wav", "-t", str(DUR), "-af", "loudnorm=I=-14:TP=-1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                        "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for fi in range(N):
    enc.stdin.write(frame(fi).tobytes())
enc.stdin.close(); enc.wait()
print("wrote", out, DUR, "bounces", len(bounces), "breaks", len(breaks))
