import json, sys, os, glob, subprocess
from PIL import Image, ImageDraw, ImageFilter
E = sys.argv[1]
CW, CH, X0, Y0 = 1000, 731, 40, 30
mask = Image.new("L", (CW, CH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=36, fill=255)
shadow = Image.new("RGBA", (1080, 800), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle((X0 + 6, Y0 + 14, X0 + CW + 6, Y0 + CH + 14), radius=40, fill=(20, 40, 80, 90))
shadow = shadow.filter(ImageFilter.GaussianBlur(12))
def card(src):
    im = Image.open(src).convert("RGB").resize((CW, CH), Image.LANCZOS).convert("RGBA"); im.putalpha(mask)
    f = shadow.copy(); f.alpha_composite(im, (X0, Y0))
    ImageDraw.Draw(f).rounded_rectangle((X0 - 3, Y0 - 3, X0 + CW + 3, Y0 + CH + 3), radius=38, outline=(255, 255, 255, 255), width=7)
    return f
OUT = f"{E}/bricks_photo"; os.makedirs(OUT, exist_ok=True)
raw = sorted(glob.glob(f"{E}/photo_raw/f*.png"))
for p in raw: card(p).save(f"{OUT}/{os.path.basename(p)}")
n = len(raw)
# Wan clip for line 1
tmp = "ai_brick/btc/fr1"; os.makedirs(tmp, exist_ok=True)
if not glob.glob(f"{tmp}/*.png"):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "ai_brick/btc/clip1.mp4", f"{tmp}/%04d.png"], check=True)
wf = sorted(glob.glob(f"{tmp}/*.png")); ids = []
for k, p in enumerate(wf):
    card(p).save(f"{OUT}/f{n + k:05d}.png"); ids.append(n + k)
tm = json.load(open(f"{E}/timing.json")); st = tm["starts"]
M = json.load(open(f"{E}/photo_map.json")); fps = M["fps"]
s0, s1 = st[1] - 0.25, st[2] - 0.25
speed = min(1.0, (len(ids) / 16) / (s1 - s0))
for fi in range(len(M["map"])):
    t = fi / fps
    if s0 <= t < s1:
        M["map"][fi] = ids[min(len(ids) - 1, int((t - s0) * speed * 16))]
json.dump(M, open(f"{E}/bricks_photo_map.json", "w")); print("ok", n, len(ids), round(speed, 2))
