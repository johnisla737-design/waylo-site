"""Visual themes for compose_whiteboard.py. Each theme restyles the board, ink colours, fonts, stroke effect,
caption panel and drawing tool, while keeping the scene layouts from wb_scenes.py."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n: os.path.join(HERE, "fonts_dl", n)
INTER_B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
W, H = 1080, 1920

# scene palette (from wb_scenes.py) -> role
ROLE = {(34, 34, 44): "ink", (36, 98, 210): "blue", (214, 58, 58): "red", (34, 150, 88): "green", (232, 128, 36): "orange"}

def _role(c):
    c = tuple(c)
    if c in ROLE: return ROLE[c]
    r, g, b = c
    if max(c) - min(c) < 40: return "gray"
    return "other"

def load_font(path, size, var=None):
    f = ImageFont.truetype(path, size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f

def noise(seed, sigma, base, scale=1):
    r = np.random.default_rng(seed)
    n = r.normal(0, sigma, (H // scale, W // scale, 1)).repeat(3, 2)
    if scale > 1:
        n = np.kron(n, np.ones((scale, scale, 1)))
    return np.clip(np.array(base, np.float32)[None, None, :] + n, 0, 255).astype(np.uint8)

# ---------------- board builders ----------------
def bg_whiteboard(T):
    im = Image.fromarray(noise(3, 2.2, T["board"])).convert("RGBA")
    ImageDraw.Draw(im).rectangle((0, 0, W - 1, H - 1), outline=(200, 202, 206), width=18)
    return im

def bg_newspaper(T):
    a = noise(5, 5.0, T["board"]).astype(np.float32)
    r = np.random.default_rng(9)
    speck = (r.random((H, W)) > 0.9985)[..., None] * -60
    im = Image.fromarray(np.clip(a + speck, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    ink = (28, 26, 24)
    d.line([(40, 524), (1040, 524)], fill=ink, width=6)
    d.line([(40, 536), (1040, 536)], fill=ink, width=2)
    mf = load_font(F("OldStandard-Italic.ttf"), 30)
    d.text((44, 470), "The Weekly Brief  ·  Special Edition", font=mf, fill=(70, 64, 58))
    for x in (40, 1040):
        d.line([(x, 1400), (x, 1410)], fill=ink, width=2)
    return im

def bg_chalk(T):
    a = noise(7, 6.0, T["board"]).astype(np.float32)
    r = np.random.default_rng(11)
    smudge = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(smudge)
    for _ in range(26):
        x, y, rx, ry = r.integers(0, W), r.integers(0, H), r.integers(80, 260), r.integers(30, 90)
        sd.ellipse((x - rx, y - ry, x + rx, y + ry), fill=int(r.integers(8, 22)))
    sm = np.array(smudge.filter(ImageFilter.GaussianBlur(40)), np.float32)[..., None]
    a = np.clip(a + sm, 0, 255).astype(np.uint8)
    im = Image.fromarray(a).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), outline=(122, 84, 52), width=26)
    d.rectangle((13, 13, W - 14, H - 14), outline=(150, 108, 70), width=6)
    d.rectangle((26, 1868, W - 27, 1893), fill=(104, 72, 44))
    return im

def bg_blueprint(T):
    im = Image.fromarray(noise(13, 3.0, T["board"])).convert("RGBA")
    d = ImageDraw.Draw(im)
    for x in range(0, W, 36):
        d.line([(x, 0), (x, H)], fill=(52, 104, 168) if x % 180 else (74, 128, 192), width=1 if x % 180 else 2)
    for y in range(0, H, 36):
        d.line([(0, y), (W, y)], fill=(52, 104, 168) if y % 180 else (74, 128, 192), width=1 if y % 180 else 2)
    d.rectangle((24, 24, W - 25, H - 25), outline=(220, 236, 255), width=4)
    d.rectangle((34, 34, W - 35, H - 35), outline=(220, 236, 255), width=1)
    mf = load_font(F("ShareTechMono-Regular.ttf"), 24)
    d.text((52, 1880), "DWG NO. 12-08  ·  SCALE 1:1", font=mf, fill=(190, 214, 245))
    return im

def bg_neon(T):
    im = Image.fromarray(noise(17, 2.0, T["board"])).convert("RGBA")
    d = ImageDraw.Draw(im)
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(22, 26, 44), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(22, 26, 44), width=1)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-300, 900, 700, 1700), fill=(0, 160, 255, 34))
    gd.ellipse((500, 300, 1400, 1100), fill=(255, 40, 160, 26))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    return im

def bg_notebook(T):
    im = Image.fromarray(noise(19, 1.8, T["board"])).convert("RGBA")
    d = ImageDraw.Draw(im)
    for y in range(240, 1900, 64):
        d.line([(0, y), (W, y)], fill=(168, 198, 232), width=3)
    d.line([(52, 0), (52, H)], fill=(232, 120, 120), width=4)
    d.line([(60, 0), (60, H)], fill=(232, 120, 120), width=2)
    for y in (420, 980, 1540):
        d.ellipse((12, y - 18, 40, y + 18), fill=(214, 214, 206))
    return im

def bg_kraft(T):
    a = noise(23, 7.0, T["board"]).astype(np.float32)
    r = np.random.default_rng(29)
    fib = Image.new("L", (W, H), 0)
    fd = ImageDraw.Draw(fib)
    for _ in range(1600):
        x, y = r.integers(0, W), r.integers(0, H)
        ang = r.uniform(0, math.pi); ln = r.integers(10, 40)
        fd.line([(x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang))], fill=int(r.integers(10, 30)), width=1)
    a = np.clip(a - np.array(fib, np.float32)[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(a).convert("RGBA")
    d = ImageDraw.Draw(im)
    tape = (232, 222, 190, 200)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.polygon([(-20, 590), (130, 520), (160, 580), (10, 650)], fill=tape)
    ld.polygon([(950, 1290), (1100, 1230), (1120, 1290), (970, 1350)], fill=tape)
    im.alpha_composite(lay)
    return im

# ---------------- stroke effects ----------------
_CHALK = None
def fx_chalk(layer):
    global _CHALK
    if _CHALK is None:
        r = np.random.default_rng(31)
        m = r.random((H, W)).astype(np.float32)
        m = np.clip((m - 0.1) * 1.6, 0.55, 1.0)
        _CHALK = m
    a = np.array(layer.getchannel("A"), np.float32) * _CHALK
    layer.putalpha(Image.fromarray(a.astype(np.uint8)))
    return layer

def fx_neon(layer):
    g = layer.filter(ImageFilter.GaussianBlur(9))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(g); out.alpha_composite(g); out.alpha_composite(layer)
    return out

def fx_ink(layer):  # slight bleed for paper
    return layer.filter(ImageFilter.GaussianBlur(0.6))

# ---------------- drawing tools ----------------
def tool_marker(body, tipc=(40, 40, 48)):
    m = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    dark = tuple(int(v * 0.75) for v in body)
    d.polygon([(20, 200), (38, 150), (60, 172)], fill=tipc)
    d.polygon([(38, 150), (150, 38), (182, 70), (60, 172)], fill=body)
    d.polygon([(150, 38), (175, 13), (207, 45), (182, 70)], fill=dark)
    return m

def tool_chalk():
    m = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    d.polygon([(20, 200), (36, 168), (140, 64), (172, 96), (68, 200 - 0)], fill=(244, 242, 232))
    d.polygon([(140, 64), (156, 48), (188, 80), (172, 96)], fill=(220, 218, 206))
    return m

def tool_pencil(body=(240, 190, 40)):
    m = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    d.polygon([(20, 200), (30, 166), (54, 190)], fill=(60, 50, 40))
    d.polygon([(30, 166), (54, 190), (70, 174), (46, 150)], fill=(232, 200, 160))
    d.polygon([(46, 150), (70, 174), (190, 54), (166, 30)], fill=body)
    d.polygon([(166, 30), (190, 54), (206, 38), (182, 14)], fill=(230, 130, 150))
    return m

def tool_stylus():
    m = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    d.line([(24, 196), (190, 30)], fill=(0, 230, 255), width=18)
    d.line([(24, 196), (190, 30)], fill=(220, 250, 255), width=6)
    d.ellipse((12, 184, 36, 208), fill=(255, 255, 255))
    return m.filter(ImageFilter.GaussianBlur(0.8))

# ---------------- theme table ----------------
THEMES = {
 "whiteboard": dict(board=(250, 250, 246), bg=bg_whiteboard, ink=(34, 34, 44), dim=(160, 162, 170),
     map={}, gray=None, marker=F("PermanentMarker-Regular.ttf"), hand=F("PatrickHand-Regular.ttf"),
     cap=INTER_B, panel=((255, 255, 255), (220, 222, 226), 36), pip=(34, 34, 44), bar=((220, 222, 226), (36, 98, 210)),
     cols={"accent": (36, 98, 210), "warn": (220, 120, 30), "red": (214, 58, 58)}, chip_text=(255, 255, 255),
     fx=None, tool=lambda: tool_marker((36, 98, 210))),
 "newspaper": dict(board=(238, 231, 214), bg=bg_newspaper, ink=(24, 22, 20), dim=(140, 132, 120),
     map={"ink": (24, 22, 20), "blue": (32, 48, 88), "red": (168, 28, 28), "green": (38, 92, 56), "orange": (150, 84, 20)},
     gray=(118, 110, 100), marker=F("AbrilFatface-Regular.ttf"), hand=F("OldStandard-Italic.ttf"),
     cap=F("LibreBaskerville[wght].ttf"), cap_var="Bold", panel=((246, 241, 228), (24, 22, 20), 4), pip=(24, 22, 20),
     bar=((210, 202, 186), (168, 28, 28)), cols={"accent": (32, 48, 88), "warn": (150, 84, 20), "red": (168, 28, 28)},
     chip_text=(246, 241, 228), fx=fx_ink, tool=lambda: tool_pencil((40, 40, 44)), photo_gray=True),
 "chalkboard": dict(board=(34, 60, 48), bg=bg_chalk, ink=(240, 240, 232), dim=(130, 156, 142),
     map={"ink": (242, 242, 234), "blue": (140, 204, 255), "red": (255, 146, 156), "green": (176, 240, 170), "orange": (255, 216, 112)},
     gray=(176, 188, 180), marker=F("CabinSketch-Bold.ttf"), hand=F("Schoolbell-Regular.ttf"),
     cap=F("Kalam-Bold.ttf"), panel=((26, 46, 38), (200, 210, 200), 18), pip=(150, 108, 70),
     bar=((60, 86, 74), (255, 216, 112)), cols={"accent": (140, 204, 255), "warn": (255, 216, 112), "red": (255, 146, 156)},
     chip_text=(26, 46, 38), fx=fx_chalk, tool=tool_chalk),
 "blueprint": dict(board=(24, 78, 146), bg=bg_blueprint, ink=(236, 246, 255), dim=(140, 176, 220),
     map={"ink": (238, 246, 255), "blue": (150, 216, 255), "red": (255, 206, 96), "green": (170, 255, 206), "orange": (255, 206, 96)},
     gray=(170, 198, 232), marker=F("ArchitectsDaughter-Regular.ttf"), hand=F("ArchitectsDaughter-Regular.ttf"),
     cap=F("ChakraPetch-Bold.ttf"), panel=((18, 62, 120), (220, 236, 255), 6), pip=(220, 236, 255),
     bar=((60, 110, 176), (255, 206, 96)), cols={"accent": (150, 216, 255), "warn": (255, 206, 96), "red": (255, 150, 120)},
     chip_text=(18, 50, 100), fx=None, tool=lambda: tool_pencil((236, 246, 255)), stroke_scale=0.7),
 "neon": dict(board=(10, 12, 22), bg=bg_neon, ink=(236, 240, 255), dim=(96, 106, 140),
     map={"ink": (236, 240, 255), "blue": (0, 220, 255), "red": (255, 60, 150), "green": (130, 255, 80), "orange": (255, 196, 60)},
     gray=(130, 140, 176), marker=F("Orbitron[wght].ttf"), marker_var="Black", hand=F("ChakraPetch-Medium.ttf"),
     cap=INTER_B, panel=((14, 18, 32), (0, 220, 255), 24), pip=(0, 220, 255),
     bar=((34, 40, 60), (130, 255, 80)), cols={"accent": (0, 220, 255), "warn": (255, 196, 60), "red": (255, 60, 150)},
     chip_text=(10, 12, 22), fx=fx_neon, tool=tool_stylus, stroke_scale=0.8),
 "notebook": dict(board=(253, 251, 242), bg=bg_notebook, ink=(28, 40, 96), dim=(150, 160, 186),
     map={"ink": (28, 40, 96), "blue": (30, 92, 200), "red": (214, 50, 60), "green": (30, 140, 80), "orange": (226, 120, 30)},
     gray=(130, 138, 160), marker=F("Caveat[wght].ttf"), marker_var="Bold", hand=F("Kalam-Regular.ttf"),
     cap=F("Kalam-Bold.ttf"), panel=((255, 246, 168), (230, 210, 110), 10), pip=(28, 40, 96),
     bar=((220, 226, 236), (214, 50, 60)), cols={"accent": (30, 92, 200), "warn": (226, 120, 30), "red": (214, 50, 60)},
     chip_text=(255, 255, 255), fx=fx_ink, tool=tool_pencil, stroke_scale=0.75, sticky=True),
 "kraft": dict(board=(198, 162, 118), bg=bg_kraft, ink=(30, 26, 22), dim=(120, 96, 70),
     map={"ink": (30, 26, 22), "blue": (36, 56, 96), "red": (140, 26, 20), "green": (52, 78, 40), "orange": (120, 66, 18)},
     gray=(104, 84, 62), marker=F("SpecialElite-Regular.ttf"), hand=F("SpecialElite-Regular.ttf"),
     cap=F("CourierPrime-Bold.ttf"), panel=((242, 234, 214), (90, 70, 50), 8), pip=(30, 26, 22),
     bar=((170, 138, 100), (140, 26, 20)), cols={"accent": (36, 56, 96), "warn": (120, 66, 18), "red": (140, 26, 20)},
     chip_text=(242, 234, 214), fx=fx_ink, tool=lambda: tool_marker((30, 26, 22)), stroke_scale=0.85),
}

def get(name):
    T = dict(THEMES[name]); T["name"] = name
    return T

def remap(T, c):
    if not T["map"]: return tuple(c)
    r = _role(c)
    if r in T["map"]: return T["map"][r]
    if r == "gray": return T["gray"]
    return tuple(c)
