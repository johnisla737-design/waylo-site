"""Compose Tostino Turbino: sunburst bg, brick card, title, Italian caption + English subtitle, beat + voice + booms."""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "br"))
work = os.path.join(HERE, "ep_tostino")
W, H, FPS, SR = 1080, 1920, 30, 48000
import importlib.util
spec = importlib.util.spec_from_file_location("tz", os.path.join(HERE, "br", "tostino.py"))
src = open(os.path.join(HERE, "br", "tostino.py")).read()
LINES = eval(src.split("LINES = ", 1)[1].split("\nstage", 1)[0])
tm = json.load(open(f"{work}/timing.json")); starts, ends, DUR = tm["starts"], tm["ends"], tm["dur"]
meta = json.load(open(f"{work}/frames_meta.json")); BAM = meta["bam"]
N = DUR * FPS

# ---------- audio ----------
mix = np.zeros(SR * DUR, np.float32)
for i in range(len(LINES)):
    with wave.open(f"{work}/vo/t{i}.wav") as w:
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    j = int(starts[i] * SR); mix[j: j + len(v)] += v * 1.1
bpm = 104; beat = 60 / bpm
tk = np.arange(int(0.35 * SR)) / SR
kick = np.sin(2 * np.pi * (55 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 9) * 0.32
rng = np.random.default_rng(3)
th = np.arange(int(0.05 * SR)) / SR
hat = rng.normal(0, 1, len(th)) * np.exp(-th * 90) * 0.05
tc = np.arange(int(0.2 * SR)) / SR
clap = rng.normal(0, 1, len(tc)) * np.exp(-tc * 28) * 0.13
bassn = [55, 55, 65.4, 49]
k = 0; t = 0.0
while t < DUR - 0.5:
    j = int(t * SR)
    def add(s, j=j):
        mix[j: j + len(s)] += s[: max(0, len(mix) - j)]
    if k % 2 == 0: add(kick)
    else: add(clap)
    add(hat); jh = int((t + beat / 2) * SR); mix[jh: jh + len(hat)] += hat[: max(0, len(mix) - jh)]
    tb = np.arange(int(beat * SR * 0.9)) / SR
    f = bassn[(k // 4) % 4]
    add(np.sign(np.sin(2 * np.pi * f * tb)) * np.exp(-tb * 4) * 0.05)
    t += beat; k += 1
tb = np.arange(int(0.7 * SR)) / SR
boom = (np.sin(2 * np.pi * 48 * tb) * np.exp(-tb * 5) + rng.normal(0, 1, len(tb)) * np.exp(-tb * 30) * 0.5) * 0.4
for b in BAM:
    j = int(b * SR); mix[j: j + len(boom)] += boom[: max(0, len(mix) - j)]
with wave.open(f"{work}/mix.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())

# ---------- visuals ----------
TF = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf", 100)
CF = {z: ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", z) for z in (78, 68, 60, 52)}
EF = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-BoldItalic.otf", 44)
SM = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 30)
NC = bool(os.environ.get("NOCAP"))
CW, CH = (1000, 1250) if NC else (940, 1175)
CY0 = 380 if NC else 300
CX0 = (W - CW) // 2
mask = Image.new("L", (CW, CH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=48, fill=255)

def sunburst(t):
    big = Image.new("RGB", (1600, 1600), (255, 196, 30))
    d = ImageDraw.Draw(big)
    a0 = t * 18
    for k in range(18):
        a = math.radians(a0 + k * 20)
        d.polygon([(800, 800), (800 + 1200 * math.cos(a), 800 + 1200 * math.sin(a)),
                   (800 + 1200 * math.cos(a + math.radians(10)), 800 + 1200 * math.sin(a + math.radians(10)))], fill=(255, 140, 20))
    return big.crop((260, 0, 260 + W, 1600)).resize((W, H))
SB = [sunburst(i / 10) for i in range(0, 200)]

def wrap(words, f, maxw):
    out, cur = [], []
    for w in words:
        if f.getlength(" ".join(cur + [w])) <= maxw or not cur: cur.append(w)
        else: out.append(cur); cur = [w]
    if cur: out.append(cur)
    return out

def frame(fi):
    t = fi / FPS
    li = 0
    for i, s in enumerate(starts):
        if t >= s - 0.12: li = i
    img = SB[int(t * 10) % len(SB)].convert("RGBA")
    bi = min(meta["n"] - 1, int(t * 15))
    card = Image.open(f"{work}/bricks/f{bi:05d}.png").convert("RGB").resize((CW, CH), Image.LANCZOS).convert("RGBA")
    card.putalpha(mask)
    local = t - starts[li]
    z = 1 + 0.06 * max(0, 1 - local / 0.25) if local >= 0 else 1
    for b in BAM:
        if 0 <= t - b < 0.2: z = max(z, 1.07 - 0.35 * (t - b))
    if z != 1:
        card = card.resize((int(CW * z), int(CH * z)), Image.BILINEAR)
    ox, oy = 0, 0
    for b in BAM:
        if 0 <= t - b < 0.35:
            a = 26 * (1 - (t - b) / 0.35); ox, oy = int(a * math.sin(t * 95)), int(a * math.cos(t * 77))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((CX0, CY0, CX0 + CW, CY0 + CH), radius=48, fill=(80, 30, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    img.alpha_composite(card, (int(540 - card.width / 2) + ox, int(CY0 - 10 + CH / 2 - card.height / 2) + oy))
    d = ImageDraw.Draw(img)
    ttl = "TOSTINO TURBINO"
    wob = 6 * math.sin(t * 6)
    d.text((W / 2 - TF.getlength(ttl) / 2, (200 if NC else 115) + wob), ttl, font=TF, fill=(255, 255, 255), stroke_width=12, stroke_fill=(20, 10, 0))
    if not os.environ.get("NOCAP") and t <= ends[li] + 0.4:
        it, en = LINES[li]
        words = it.split()
        f = CF[78]
        for zz in (78, 68, 60, 52):
            f = CF[zz]
            if len(wrap(words, f, W - 100)) <= 2: break
        rows = wrap(words, f, W - 100)
        p = (t - starts[li]) / max(0.01, ends[li] - starts[li])
        wts = np.array([len(w) + 2 for w in words], float); cum = np.cumsum(wts) / wts.sum()
        y = 1515 + (1 if len(rows) == 1 else 0) * f.size * 0.4
        idx = 0
        for r in rows:
            x = (W - f.getlength(" ".join(r))) / 2
            for w in r:
                said = p >= (cum[idx - 1] if idx else 0)
                col = (255, 236, 60) if said else (255, 255, 255)
                d.text((x, y), w, font=f, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
                x += f.getlength(w + " "); idx += 1
            y += f.size * 1.15
        d.text((W / 2 - EF.getlength(en) / 2, y + 14), en, font=EF, fill=(255, 255, 255), stroke_width=6, stroke_fill=(40, 20, 0))
    if 0 <= t - starts[0] < 0.18:
        fl = Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - (t - starts[0]) / 0.18)))); img.alpha_composite(fl)
    lab = "an original brain rot character"
    d = ImageDraw.Draw(img)
    d.text((W / 2 - SM.getlength(lab) / 2, 1866), lab, font=SM, fill=(90, 40, 0))
    return img.convert("RGB")

out = os.path.join(HERE, "tostino-turbino.mp4")
if len(sys.argv) > 1:
    for ts in sys.argv[1].split(","):
        frame(int(float(ts) * FPS)).save(f"{work}/prev_{ts}.png")
    sys.exit()
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", f"{work}/mix.wav", "-t", str(DUR), "-af", "loudnorm=I=-14:TP=-1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
                        "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
for fi in range(N):
    enc.stdin.write(frame(fi).tobytes())
enc.stdin.close(); enc.wait(); print("wrote", out, DUR)
