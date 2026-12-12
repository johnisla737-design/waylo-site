"""Whiteboard layout: board drawn stroke by stroke, host picture-in-picture top-right, captions at bottom.
Usage (env EPISODE=config.json, DUR=secs): compose_whiteboard.py <host.mp4> <voice.wav> <timing.json> <out.mp4> [preview_times]"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wb_scenes, themes

HOST, VOICE, TIMING, OUT = sys.argv[1:5]
W, H, FPS = 1080, 1920, 30
DUR = float(os.environ.get("DUR", 30))
N = int(FPS * DUR)
EP = json.load(open(os.environ["EPISODE"]))
tm = json.load(open(TIMING)); starts, ends = tm["starts"], tm["ends"]

TH = themes.get(EP.get("theme", "whiteboard"))
BOARD = TH["board"]
INK = TH["ink"]
DIM = TH["dim"]
BLUE = TH["cols"]["accent"]
COLS = TH["cols"]
HAND = f"{HERE}/fonts_dl/PatrickHand-Regular.ttf"
MARK = f"{HERE}/fonts_dl/PermanentMarker-Regular.ttf"
_fc = {}
def font(kind, size):
    k = (kind, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(MARK if kind == "marker" else HAND, size)
    return _fc[k]
_tfc = {}
def tfont(kind, size):
    k = (kind, size)
    if k not in _tfc:
        _tfc[k] = themes.load_font(TH["marker"] if kind == "marker" else TH["hand"], size, TH.get("marker_var") if kind == "marker" else None)
    return _tfc[k]
def fit_font(kind, size, s):
    """theme font sized so the text keeps the original layout width"""
    if TH["name"] == "whiteboard": return font(kind, size)
    ow = font(kind, size).getlength(s)
    nw = tfont(kind, size).getlength(s) or 1
    z = max(int(size * 0.55), min(int(size * 1.3), int(size * ow / nw)))
    return tfont(kind, z)
CAP = themes.load_font(TH["cap"], 58, TH.get("cap_var"))
CAPS = {z: themes.load_font(TH["cap"], z, TH.get("cap_var")) for z in (58, 50, 44)}
CHIP = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 30)
SMALL = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", 28)

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

# ---- board background (subtle texture + frame) ----
rng = np.random.default_rng(3)
noise = (rng.normal(0, 2.2, (H, W, 1)).repeat(3, 2))
BG = TH["bg"](TH)
for k, (x, y) in enumerate([(120, 1500), (260, 1520), (880, 1490)]):
    pass

# ---- stroke prep: jitter + lengths ----
def jitter(pts, seed):
    r = np.random.default_rng(seed)
    out = []
    for i, (x, y) in enumerate(pts):
        out.append((x + r.normal(0, 1.4), y + r.normal(0, 1.4)))
    return out

def plen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))

def prep(scene):
    items = []
    for j, it in enumerate(scene):
        if it[0] == "line":
            pts = jitter(it[1], j * 7 + 1)
            # densify for smooth partial drawing
            dense = [pts[0]]
            for a, b in zip(pts, pts[1:]):
                n = max(1, int(math.dist(a, b) / 12))
                for k in range(1, n + 1):
                    dense.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
            items.append({"k": "line", "pts": dense, "c": themes.remap(TH, it[2]), "w": max(3, int(it[3] * TH.get("stroke_scale", 1.0))), "L": plen(dense)})
        else:
            _, (x, y), s, size, c, fk = it
            f = fit_font(fk, size, s)
            c = themes.remap(TH, c)
            w = f.getlength(s)
            bbox = f.getbbox(s)
            oh = font(fk, size).getbbox(s)[3]
            yo = max(0, (oh - bbox[3]) // 2)
            im = Image.new("RGBA", (int(w) + 20, max(bbox[3], oh) + 20), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((4, 4 + yo), s, font=f, fill=c + (255,))
            items.append({"k": "text", "img": im, "x": x, "y": y, "L": w * 0.9, "w": w, "h": bbox[3]})
    return items

def shift(scene, dy=60):
    out = []
    for it in scene:
        if it[0] == "line":
            out.append(("line", [(x, y + dy) for x, y in it[1]], it[2], it[3]))
        else:
            out.append((it[0], (it[1][0], it[1][1] + dy)) + tuple(it[2:]))
    return out

SCN = [prep(shift(wb_scenes.SCENES[l["board"]]())) for l in EP["lines"]]

SHIFT = 220 if os.environ.get("NOCAP") else 0
def draw_scene(img, items, prog, alpha):
    total = sum(i["L"] for i in items)
    budget = total * prog
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tip = None
    for it in items:
        if budget <= 0: break
        frac = min(1.0, budget / it["L"]) if it["L"] > 0 else 1.0
        budget -= it["L"]
        if it["k"] == "line":
            pts = it["pts"]
            m = max(2, int(len(pts) * frac))
            seg = pts[:m]
            d.line(seg, fill=it["c"] + (255,), width=it["w"], joint="curve")
            r = it["w"] / 2
            for (x, y) in (seg[0], seg[-1]):
                d.ellipse((x - r, y - r, x + r, y + r), fill=it["c"] + (255,))
            if frac < 1: tip = seg[-1]
        else:
            im = it["img"]
            if frac < 1:
                cw = int(im.width * frac)
                im = im.crop((0, 0, max(1, cw), im.height))
                tip = (it["x"] + cw, it["y"] + it["h"] * 0.7)
            layer.alpha_composite(im, (int(it["x"]), int(it["y"])))
    if TH.get("fx"):
        layer = TH["fx"](layer)
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    if SHIFT:
        img.alpha_composite(layer.crop((0, 0, W, H - SHIFT)), (0, SHIFT))
        if tip: tip = (tip[0], tip[1] + SHIFT)
    else:
        img.alpha_composite(layer)
    return tip

MARKER = TH["tool"]()

def backout(x):
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

BADGE_SM = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 40)
BADGES = {}
for _n in range(1, 10):
    _b = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    _d = ImageDraw.Draw(_b)
    _d.ellipse((14, 18, 226, 230), fill=(0, 0, 0, 50))
    _d.ellipse((8, 8, 220, 220), fill=BLUE + (255,), outline=INK + (255,), width=8)
    _f = ImageFont.truetype(MARK, 120)
    _s = f"#{_n}"
    _d.text((114 - _f.getlength(_s) / 2, 32), _s, font=_f, fill=(255, 255, 255, 255))
    BADGES[_n] = _b

PHOTOS = {}
for _L in EP["lines"]:
    _p = _L.get("photo")
    if _p and _p not in PHOTOS:
        _im = Image.open(os.path.join(HERE, _p)).convert("RGB")
        if TH.get("photo_gray"): _im = _im.convert("L").convert("RGB")
        _w, _h = 380, 480
        _r = max(_w / _im.width, _h / _im.height)
        _im = _im.resize((int(_im.width * _r), int(_im.height * _r)), Image.LANCZOS)
        _im = _im.crop(((_im.width - _w) // 2, 0, (_im.width - _w) // 2 + _w, _h))
        _card = Image.new("RGBA", (_w + 60, _h + 150), (255, 255, 255, 255))
        _card.paste(_im, (30, 30))
        _cd = ImageDraw.Draw(_card)
        _cap = _L.get("photo_caption", "")
        _cf = font("hand", 48)
        _cd.text(((_w + 60 - _cf.getlength(_cap)) / 2, _h + 50), _cap, font=_cf, fill=INK)
        _sh = Image.new("RGBA", (_card.width + 60, _card.height + 60), (0, 0, 0, 0))
        ImageDraw.Draw(_sh).rectangle((36, 42, _card.width + 36, _card.height + 42), fill=(0, 0, 0, 80))
        _sh = _sh.filter(ImageFilter.GaussianBlur(12))
        _sh.alpha_composite(_card, (24, 24))
        PHOTOS[_p] = _sh.rotate(-3, resample=Image.BICUBIC, expand=True)

def line_at(t):
    idx = 0
    for i, s in enumerate(starts):
        if t >= s - 0.25: idx = i
    return idx

# ---- host picture-in-picture ----
PIPMODE = EP.get("pip", "right")
if PIPMODE == "left" and TH.get("name") == "newspaper":
    _bd = ImageDraw.Draw(BG)
    BG.paste(BG.crop((40, 600, 1040, 656)), (40, 462))
    _mf = themes.load_font(os.path.join(HERE, "fonts_dl", "OldStandard-Italic.ttf"), 30)
    _hs = "The Weekly Brief  ·  Special Edition"
    _bd.text((1036 - _mf.getlength(_hs), 470), _hs, font=_mf, fill=(70, 64, 58))
PX0, PY0, PW, PH = 676, 46, 370, 452
CROP = "880:1075:100:100"
if PIPMODE == "left": PX0 = W - PX0 - PW
if PIPMODE == "circle": PX0, PY0, PW, PH, CROP = 630, 46, 410, 410, "960:960:60:130"
dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", HOST, "-vf",
                        f"fps={FPS},crop={CROP},scale={PW}:{PH}:flags=lanczos",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
fsz = PW * PH * 3
last = None
def host_frame():
    global last
    b = dec.stdout.read(fsz)
    if len(b) == fsz: last = Image.frombytes("RGB", (PW, PH), b)
    return last
PMASK = Image.new("L", (PW, PH), 0)
PRAD = PW // 2 if PIPMODE == "circle" else 40
ImageDraw.Draw(PMASK).rounded_rectangle((0, 0, PW - 1, PH - 1), radius=PRAD, fill=255)
SHADOW = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(SHADOW).rounded_rectangle((PX0 + 8, PY0 + 14, PX0 + PW + 8, PY0 + PH + 14), radius=PRAD + 4, fill=(0, 0, 0, 70))
SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(14))

def wrap(words, f, maxw):
    lines, cur = [], []
    for w in words:
        if f.getlength(" ".join(cur + [w])) <= maxw or not cur: cur.append(w)
        else: lines.append(cur); cur = [w]
    if cur: lines.append(cur)
    return lines

def frame(fi, hf):
    t = fi / FPS
    li = line_at(t)
    L = EP["lines"][li]
    s, e = starts[li], ends[li]
    nxt = starts[li + 1] - 0.25 if li + 1 < len(starts) else DUR + 5
    local = t - s
    col = COLS[L.get("color", "accent")]
    img = BG.copy()
    # board drawing: draws during ~85% of the line, erases at the end
    prog = ease(max(0.0, local + 0.15) / max(1.2, (e - s) * 0.85)) if local > -0.15 else 0
    fade = 1 - ease((t - (nxt - 0.3)) / 0.3)
    tip = draw_scene(img, SCN[li], prog, fade)
    if tip and fade > 0.9:
        img.alpha_composite(MARKER, (int(tip[0] - 20), int(tip[1] - 200)))
    # punch-in zoom at each new step
    if li > 0 and 0 <= local < 0.3:
        z = 1 + 0.045 * (1 - ease(local / 0.3))
        cw_, ch_ = int(W / z), int(H / z)
        img = img.crop(((W - cw_) // 2, (H - ch_) // 2, (W - cw_) // 2 + cw_, (H - ch_) // 2 + ch_)).resize((W, H), Image.BILINEAR)
    # photo card (polaroid) pops in
    ph = L.get("photo")
    if ph:
        sc = backout(min(1.0, max(0.0, (local + 0.25) / 0.45)))
        card = PHOTOS[ph]
        if sc > 0.01:
            cimg = card.resize((max(1, int(card.width * sc)), max(1, int(card.height * sc))), Image.BILINEAR)
            img.alpha_composite(cimg, (int(540 - cimg.width / 2), int(1085 + SHIFT - cimg.height / 2)))
    # number badge + progress dots
    n = L.get("num")
    if n:
        sc = backout(min(1.0, max(0.0, (local + 0.2) / 0.4)))
        if sc > 0.01:
            bimg = BADGES[n].resize((max(1, int(BADGES[n].width * sc)), max(1, int(BADGES[n].height * sc))), Image.BILINEAR)
            img.alpha_composite(bimg, (int(190 - bimg.width / 2), int(330 - bimg.height / 2)))
        dd = ImageDraw.Draw(img)
        total = EP.get("total", 5)
        for k in range(total):
            x = 330 + k * 56
            on = k < n
            dd.ellipse((x - 18, 352 - 18, x + 18, 352 + 18), fill=(BLUE if on else (214, 216, 222)) + (255,))
        dd.text((316, 270), f"{n} of {total}", font=BADGE_SM, fill=INK + (255,))
    # host PIP
    if L.get("shake"):
        st = local - L.get("shake_at", 0.6)
        if 0 <= st < 0.5:
            amp = 22 * (1 - st / 0.5)
            ox, oy = int(amp * math.sin(st * 90)), int(amp * math.cos(st * 70))
            sh = Image.new("RGBA", (W, H), BOARD + (255,)); sh.alpha_composite(img, (ox, oy)); img = sh
    img.alpha_composite(SHADOW)
    pip = hf.convert("RGBA"); pip.putalpha(PMASK)
    img.alpha_composite(pip, (PX0, PY0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((PX0 - 4, PY0 - 4, PX0 + PW + 4, PY0 + PH + 4), radius=PRAD + 4, outline=TH["pip"] + (255,), width=6)
    # chip (top-left)
    chip = L["chip"]
    cw = CHIP.getlength(chip) + 48
    cx0 = W - 60 - cw if PIPMODE == "left" else 60
    d.rounded_rectangle((cx0, 70, cx0 + cw, 130), radius=30, fill=col + (255,))
    d.text((cx0 + 24, 82), chip, font=CHIP, fill=TH["chip_text"])
    ser = EP.get("series", "")
    d.text((cx0 + cw - SMALL.getlength(ser) - 4 if PIPMODE == "left" else 64, 150), ser, font=SMALL, fill=DIM + (255,))
    if not os.environ.get("NOCAP"):
        # caption panel
        pf, po, pr = TH["panel"]
        if TH.get("sticky"):
            sh_ = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sh_).rectangle((52, 1456, W - 28, 1806), fill=(0, 0, 0, 60))
            img.alpha_composite(sh_.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(img)
        d.rounded_rectangle((40, 1440, W - 40, 1790), radius=pr, fill=pf + (255,), outline=po + (255,), width=3)
        words = L["show"].split()
        wts = np.array([len(w) + 1.5 for w in words], float)
        cum = np.cumsum(wts) / wts.sum()
        p = (t - s) / max(e - s, 0.01)
        CF, lh = CAP, 70
        for _sz, _lh in ((58, 70), (50, 60), (44, 53)):
            CF = CAPS[_sz]; lh = _lh
            lines = wrap(words, CF, W - 160)
            if len(lines) * lh <= 320: break
        y = 1440 + (350 - lh * len(lines)) / 2
        idx = -1
        for ln in lines:
            x = (W - CF.getlength(" ".join(ln))) / 2
            for w in ln:
                idx += 1
                c = INK if p >= cum[idx] else (col if idx == 0 or p >= cum[idx - 1] else DIM)
                d.text((x, y), w, font=CF, fill=c + (255,))
                x += CF.getlength(w + " ")
            y += lh
    if li == len(starts) - 1:
        txt = EP.get("footer") or ("Sources: " + EP["sources"])
        d.text((W / 2 - SMALL.getlength(txt) / 2, 1812 if not os.environ.get("NOCAP") else 1800), txt, font=SMALL, fill=DIM + (255,))
    m = 96
    d.rectangle((m, H - 50, W - m, H - 44), fill=TH["bar"][0] + (255,))
    d.rectangle((m, H - 50, m + int((W - 2 * m) * t / DUR), H - 44), fill=TH["bar"][1] + (255,))
    return img.convert("RGB")

if len(sys.argv) > 5:
    want = sorted(int(float(x) * FPS) for x in sys.argv[5].split(","))
    for fi in range(N):
        hf = host_frame()
        if fi in want: frame(fi, hf).save(f"wb_{fi / FPS:.1f}.png")
        if fi >= want[-1]: break
    dec.kill(); sys.exit()

import wave as _wave
def _sfx_mix(voice_path, out_path):
    with _wave.open(voice_path) as w:
        sr = w.getframerate()
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    mix = np.zeros(int(sr * DUR) + sr, np.float32); mix[:len(v)] += v
    r = np.random.default_rng(5)
    def add(sig, t0, gain):
        i = int(t0 * sr)
        if i < 0: return
        mix[i:i + len(sig)] += sig[: max(0, len(mix) - i)] * gain
    tp = np.arange(int(0.09 * sr)) / sr
    pop = np.sin(2 * np.pi * (900 * tp - 3300 * tp ** 2)) * np.exp(-tp * 38)
    tw = np.arange(int(0.32 * sr)) / sr
    nz = r.normal(0, 1, len(tw)); nz = np.convolve(nz, np.ones(9) / 9, "same") - np.convolve(nz, np.ones(60) / 60, "same")
    whoosh = nz * np.sin(np.pi * tw / tw[-1]) ** 2
    th = np.arange(int(0.45 * sr)) / sr
    thud = np.sin(2 * np.pi * 62 * th) * np.exp(-th * 9) + r.normal(0, 1, len(th)) * np.exp(-th * 60) * 0.5
    for i, s0 in enumerate(starts):
        if i > 0:
            add(whoosh, s0 - 0.3, 0.22)
            add(pop, s0 + 0.02, 0.32)
        Li = EP["lines"][i]
        if Li.get("shake"):
            add(thud, s0 + Li.get("shake_at", 0.6), 0.55)
    mix = mix[: int(sr * DUR)]
    with _wave.open(out_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    return out_path

if EP.get("sfx"):
    VOICE = _sfx_mix(VOICE, os.path.join(os.path.dirname(os.path.abspath(VOICE)), "voice_sfx.wav"))

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-i", VOICE, "-t", str(DUR), "-af", "alimiter=limit=0.95", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                        "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for fi in range(N):
    enc.stdin.write(frame(fi, host_frame()).tobytes())
enc.stdin.close(); enc.wait(); dec.kill()
print("done", enc.returncode)
