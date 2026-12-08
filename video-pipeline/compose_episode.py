"""Usage: compose_avatar.py <avatar.mp4> <voice.wav> <timing.json> <out.mp4> [preview_times]"""
import json, math, subprocess, sys
import numpy as np
import os as _os2
sys.path.insert(0, _os2.path.dirname(_os2.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont

AV, VOICE, TIMING, OUT = sys.argv[1:5]
W, H, FPS, DUR = 1080, 1920, 30, float(__import__("os").environ.get("DUR", 30))
N = int(FPS * DUR)

BG = (12, 18, 15)
FG = (244, 247, 240)
DIM = (120, 134, 124)
ACCENT = (184, 242, 74)
WARN = (255, 150, 90)

F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)
CHIP = font("Inter-Bold.otf", 32)
PILL = font("Inter-SemiBold.otf", 36)
CAP = font("InterDisplay-Bold.otf", 62)
CAP_S = font("InterDisplay-Bold.otf", 54)
SMALL = font("Inter-Medium.otf", 30)

RED = (255, 96, 96)
import os as _os
EP = json.load(open(_os.environ["EPISODE"]))
_COL = {"accent": ACCENT, "warn": WARN, "red": RED}
LINES = [(l["show"], l["chip"], l.get("pills", []), _COL[l.get("color", "accent")]) for l in EP["lines"]]
BREATHE = EP.get("breathe_line", -1)
tm = json.load(open(TIMING))
starts, ends = tm["starts"], tm["ends"]

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def line_at(t):
    idx = 0
    for i, s in enumerate(starts):
        if t >= s - 0.3: idx = i
    return idx

def wrap_words(words, f, maxw):
    lines, cur = [], []
    for w in words:
        if f.getlength(" ".join(cur + [w])) <= maxw or not cur: cur.append(w)
        else: lines.append(cur); cur = [w]
    if cur: lines.append(cur)
    return lines

# avatar frames
probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height", "-of", "json", AV]))["streams"][0]
VH = 1400
VID_H = VH
print("avatar", probe, "-> scaled height", VH, flush=True)
dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", AV, "-vf", f"fps={FPS},scale=-2:{VH}:flags=lanczos,crop={W}:{VH}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
fsize = W * VH * 3
last = None
def next_frame():
    global last
    b = dec.stdout.read(fsize)
    if len(b) == fsize:
        last = Image.frombytes("RGB", (W, VH), b)
    return last

# bottom fade mask for video
FADE = 220
mask = np.full((VID_H, W), 255, np.uint8)
for y in range(FADE):
    mask[VID_H - FADE + y, :] = int(255 * (1 - (y / FADE) ** 1.4))
MASK = Image.fromarray(mask, "L")

def draw_frame(fi, frame):
    t = fi / FPS
    li = line_at(t)
    cap, chip, pills, col = LINES[li]
    s, e = starts[li], ends[li]
    nxt = starts[li + 1] - 0.3 if li + 1 < len(LINES) else DUR + 1
    local = t - s
    A = (ease((t - (s - 0.3)) / 0.3) if li > 0 else 1.0) * (1 - ease((t - (nxt - 0.25)) / 0.25))

    img = Image.new("RGBA", (W, H), BG + (255,))
    top = frame.crop((0, 0, W, VID_H)).convert("RGBA")
    img.paste(top, (0, 0), MASK)
    ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ui)

    # chip
    cw = CHIP.getlength(chip) + 52
    cy = VID_H - 130
    d.rounded_rectangle((W / 2 - cw / 2, cy, W / 2 + cw / 2, cy + 62), radius=31, fill=col + (int(255 * A),))
    d.text((W / 2 - cw / 2 + 26, cy + 13), chip, font=CHIP, fill=(14, 20, 16, int(255 * A)))

    # caption
    words = cap.split()
    wts = np.array([len(w) + 1.5 for w in words], float)
    cum = np.cumsum(wts) / wts.sum()
    prog = (t - s) / max(e - s, 0.01)
    y = cy + 100
    idx = -1
    CF, LH = (CAP, 76) if len(wrap_words(words, CAP, W - 120)) <= 3 else (CAP_S, 66)
    for ln in wrap_words(words, CF, W - 120):
        x = (W - CF.getlength(" ".join(ln))) / 2
        for w in ln:
            idx += 1
            if prog >= cum[idx]: c = FG
            elif idx == 0 or prog >= cum[idx - 1]: c = col
            else: c = DIM
            d.text((x, y), w, font=CF, fill=c + (int(255 * A),))
            x += CF.getlength(w + " ")
        y += LH

    if li == BREATHE:
        ph = max(0.0, local) % 10.0
        k = (math.sin(ph / 4 * math.pi - math.pi / 2) + 1) / 2 if ph < 4 else (math.cos((ph - 4) / 6 * math.pi) + 1) / 2
        r = 46 + 54 * k
        bx, by = 160, 1000
        ba = A * ease(local / 0.4)
        d.ellipse((bx - 104, by - 104, bx + 104, by + 104), outline=ACCENT + (int(90 * ba),), width=4)
        d.ellipse((bx - r, by - r, bx + r, by + r), fill=ACCENT + (int(70 * ba),), outline=ACCENT + (int(255 * ba),), width=5)
        lab = "breathe in" if ph < 4 else "breathe out"
        d.text((bx - SMALL.getlength(lab) / 2, by + 118), lab, font=SMALL, fill=FG + (int(255 * ba),))

    pk = EP["lines"][li].get("panel")
    if pk:
        import panels
        pa = A * ease((local + 0.15) / 0.45)
        panels.draw(ui, pk, pa, max(0.0, local), (1 - ease((local + 0.15) / 0.45)) * 40)
        d = ImageDraw.Draw(ui)

    # pills (flow layout, centered rows)
    y += 26
    dur = max(e - s, 1.0)
    rows, cur, cw_ = [], [], 0
    for p in pills:
        pw = PILL.getlength(p) + 52
        if cur and cw_ + pw + 16 > W - 100: rows.append(cur); cur, cw_ = [], 0
        cur.append((p, pw)); cw_ += pw + 16
    if cur: rows.append(cur)
    k = 0
    for row in rows:
        total = sum(pw for _, pw in row) + 16 * (len(row) - 1)
        x = (W - total) / 2
        for p, pw in row:
            delay = k * dur / max(len(pills), 1) * 0.8
            pa = ease((local - delay) / 0.35) * A
            dy = (1 - ease((local - delay) / 0.35)) * 24
            d.rounded_rectangle((x, y + dy, x + pw, y + 66 + dy), radius=33, fill=(22, 32, 26, int(240 * pa)),
                                outline=col + (int(255 * pa),), width=3)
            d.text((x + 26, y + 12 + dy), p, font=PILL, fill=FG + (int(255 * pa),))
            x += pw + 16; k += 1
        y += 82

    if li == len(LINES) - 1:
        sa = ease((local - 0.3) / 0.4)
        txt = "Sources: " + EP["sources"]
        d.text((W / 2 - SMALL.getlength(txt) / 2, H - 130), txt, font=SMALL, fill=DIM + (int(255 * sa),))

    m = 96
    d.rectangle((m, H - 66, W - m, H - 60), fill=(255, 255, 255, 40))
    d.rectangle((m, H - 66, m + int((W - 2 * m) * t / DUR), H - 60), fill=ACCENT + (220,))
    img.alpha_composite(ui)
    return img.convert("RGB")

if len(sys.argv) > 5:
    want = sorted(int(float(x) * FPS) for x in sys.argv[5].split(","))
    for fi in range(N):
        fr = next_frame()
        if fi in want: draw_frame(fi, fr).save(f"cprev_{fi / FPS:.1f}.png")
        if fi >= want[-1]: break
    dec.kill(); sys.exit()

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-i", VOICE, "-t", str(DUR), "-af", "loudnorm=I=-14:TP=-1.5",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", OUT],
                       stdin=subprocess.PIPE)
for fi in range(N):
    enc.stdin.write(draw_frame(fi, next_frame()).tobytes())
enc.stdin.close(); enc.wait(); dec.kill()
print("done", enc.returncode)
