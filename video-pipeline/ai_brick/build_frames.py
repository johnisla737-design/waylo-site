"""Turn per-line Wan clips into rounded photo-card frames + a 15fps map for compose_brick3d.py.
Usage: build_frames.py <clipdir> <timing.json> <dur> <outdir> <map.json>"""
import json, sys, os, subprocess, glob
from PIL import Image, ImageDraw, ImageFilter
CD, TIM, DUR, OUT, MAP = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
tm = json.load(open(TIM)); starts = tm["starts"]; n = len(starts)
os.makedirs(OUT, exist_ok=True)
FPS = 15; CW, CH = 1000, 731; X0, Y0 = 40, 30
mask = Image.new("L", (CW, CH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=36, fill=255)
shadow = Image.new("RGBA", (1080, 800), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle((X0 + 6, Y0 + 14, X0 + CW + 6, Y0 + CH + 14), radius=40, fill=(20, 40, 80, 90))
shadow = shadow.filter(ImageFilter.GaussianBlur(12))
def card(src):
    im = Image.open(src).convert("RGB").resize((CW, CH), Image.LANCZOS).convert("RGBA"); im.putalpha(mask)
    f = shadow.copy(); f.alpha_composite(im, (X0, Y0))
    ImageDraw.Draw(f).rounded_rectangle((X0 - 3, Y0 - 3, X0 + CW + 3, Y0 + CH + 3), radius=38, outline=(255, 255, 255, 255), width=7)
    return f
clips, idx = [], 0
for i in range(n):
    tmp = f"{CD}/fr{i}"; os.makedirs(tmp, exist_ok=True)
    if not glob.glob(f"{tmp}/*.png"):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{CD}/clip{i}.mp4", f"{tmp}/%04d.png"], check=True)
    fr = sorted(glob.glob(f"{tmp}/*.png")); ids = []
    for p in fr:
        card(p).save(f"{OUT}/f{idx:05d}.png"); ids.append(idx); idx += 1
    clips.append(ids)
fmap = []
for fi in range(int(DUR * FPS)):
    t = fi / FPS
    li = 0
    for i, s in enumerate(starts):
        if t >= s - 0.25: li = i
    s0 = starts[li] - 0.25
    s1 = (starts[li + 1] - 0.25) if li + 1 < n else DUR
    ids = clips[li]; clen = len(ids) / 16.0
    speed = min(1.0, clen / max(0.1, s1 - s0))
    k = min(len(ids) - 1, int((t - s0) * speed * 16))
    fmap.append(ids[max(0, k)])
json.dump({"fps": FPS, "map": fmap}, open(MAP, "w")); print("frames", idx, "map", len(fmap))
