"""Draws a 2D podcast-host version of the character, mouth synced to a voice track.
Usage: render_2d.py <voice.wav> <timing.json> <out.mp4> [preview_times]"""
import json, math, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

VOICE, TIMING, OUT = sys.argv[1:4]
W, H, FPS, DUR = 1080, 1400, 30, float(__import__("os").environ.get("DUR", 30))
N = int(FPS * DUR)
S = 2  # supersample

SKIN = (226, 160, 118)
SKIN_D = (196, 128, 92)
SKIN_L = (240, 184, 146)
HAIR = (92, 54, 30)
HAIR_D = (64, 36, 20)
HAIR_L = (128, 80, 46)
CAP = (30, 32, 36)
CAP_L = (52, 55, 62)
LINE = (52, 30, 22)
import os as _os
STYLE = _os.environ.get("SWEATER_STYLE", "cream")
if STYLE == "green_gnome":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (72, 132, 82), (54, 106, 64), (98, 158, 106), (20, 50, 28, 255)
elif STYLE == "orange_frog":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (226, 128, 52), (196, 104, 38), (240, 156, 86), (90, 40, 10, 255)
elif STYLE == "purple_cookie":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (124, 78, 168), (100, 60, 140), (150, 104, 192), (40, 20, 60, 255)
elif STYLE == "teal_turtle":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (38, 146, 148), (28, 118, 122), (70, 176, 174), (8, 40, 44, 255)
elif STYLE == "red_bolt":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (196, 48, 52), (162, 34, 40), (222, 86, 88), (60, 10, 12, 255)
elif STYLE == "charcoal_crystal":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (62, 66, 76), (46, 50, 58), (88, 94, 106), (10, 12, 16, 255)
elif STYLE == "gray_globe":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (168, 172, 178), (144, 148, 156), (196, 200, 206), (50, 54, 60, 255)
elif STYLE == "mint_bag":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (112, 196, 164), (86, 168, 138), (146, 216, 190), (20, 60, 46, 255)
elif STYLE == "mustard_robot":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (226, 182, 58), (196, 152, 40), (242, 206, 102), (90, 62, 8, 255)
elif STYLE == "burgundy_bulb":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (134, 38, 60), (108, 28, 46), (164, 64, 86), (40, 8, 16, 255)
elif STYLE == "black_coin":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (38, 40, 46), (26, 28, 32), (62, 66, 74), (0, 0, 0, 255)
elif STYLE == "royal_baseball":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (46, 92, 188), (34, 72, 156), (78, 122, 212), (10, 24, 60, 255)
elif STYLE == "tan_piggy":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (198, 164, 116), (172, 138, 92), (220, 192, 148), (70, 50, 20, 255)
elif STYLE == "pink_palm":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (234, 138, 160), (208, 110, 134), (246, 172, 188), (80, 26, 40, 255)
elif STYLE == "white_controller":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (236, 236, 232), (210, 210, 206), (248, 248, 246), (90, 90, 96, 255)
elif STYLE == "lime_headphones":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (132, 196, 60), (108, 168, 44), (164, 216, 96), (30, 60, 10, 255)
elif STYLE == "lavender_clock":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (170, 150, 214), (144, 124, 190), (196, 180, 232), (40, 30, 70, 255)
elif STYLE == "space_rocket":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (26, 30, 60), (18, 20, 42), (46, 52, 96), (0, 0, 10, 255)
elif STYLE == "xmas_tree":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (178, 30, 44), (146, 20, 34), (206, 66, 76), (50, 6, 10, 255)
elif STYLE == "olive_phone":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (120, 124, 64), (98, 102, 48), (150, 154, 92), (36, 38, 10, 255)
elif STYLE == "skyblue_bats":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (118, 178, 228), (92, 150, 204), (150, 200, 240), (20, 50, 80, 255)
elif STYLE == "slate_folder":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (86, 102, 122), (66, 80, 98), (112, 128, 148), (16, 22, 32, 255)
elif STYLE == "midnight_film":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (30, 32, 42), (20, 22, 30), (52, 56, 70), (0, 0, 4, 255)
elif STYLE == "kelly_hotdog":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (40, 150, 84), (28, 122, 66), (72, 176, 110), (6, 40, 18, 255)
elif STYLE == "violet_pixel":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (96, 62, 170), (76, 46, 142), (124, 90, 200), (20, 10, 50, 255)
elif STYLE == "coral_chat":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (236, 112, 96), (208, 88, 74), (246, 146, 130), (70, 20, 14, 255)
elif STYLE == "cobalt_play":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (48, 80, 196), (34, 62, 164), (80, 110, 220), (8, 16, 60, 255)
elif STYLE == "peach_camera":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (242, 176, 140), (216, 148, 112), (250, 202, 172), (90, 50, 30, 255)
elif STYLE == "forest_code":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (36, 84, 60), (26, 66, 46), (56, 110, 82), (4, 20, 10, 255)
elif STYLE == "plum_scissors":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (126, 58, 110), (102, 42, 88), (154, 86, 138), (36, 8, 30, 255)
elif STYLE == "aqua_hola":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (70, 190, 196), (52, 162, 170), (104, 214, 218), (10, 50, 54, 255)
elif STYLE == "hotpink_brain":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (236, 84, 160), (210, 62, 138), (250, 120, 186), (70, 10, 40, 255)
elif STYLE == "forest_paw":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (44, 104, 64), (32, 84, 50), (64, 128, 84), (10, 30, 16, 255)
elif STYLE == "sky_umbrella":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (120, 184, 232), (96, 160, 212), (150, 206, 244), (24, 50, 80, 255)
elif STYLE == "purple_pill":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (118, 70, 170), (96, 54, 146), (142, 96, 192), (30, 14, 50, 255)
elif STYLE == "mint_shield":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (120, 206, 176), (96, 182, 152), (150, 224, 198), (20, 60, 46, 255)
elif STYLE == "maroon_soda":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (128, 36, 48), (104, 26, 38), (156, 58, 70), (40, 8, 12, 255)
elif STYLE == "black_chip":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (34, 36, 40), (24, 26, 30), (54, 56, 62), (0, 0, 0, 255)
elif STYLE == "teal_ballot":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (30, 120, 124), (22, 98, 102), (52, 146, 150), (6, 36, 38, 255)
elif STYLE == "olive_star":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (92, 98, 60), (74, 80, 46), (116, 122, 80), (24, 26, 12, 255)
elif STYLE == "sunset_thermo":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (236, 134, 60), (210, 112, 44), (250, 160, 90), (70, 34, 10, 255)
elif STYLE == "steel_dome":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (84, 112, 150), (66, 92, 128), (110, 138, 176), (18, 28, 44, 255)
elif STYLE == "graphite_crash":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (70, 74, 84), (54, 58, 66), (96, 100, 112), (10, 12, 16, 255)
elif STYLE == "navy_moon":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (40, 58, 110), (30, 44, 88), (58, 80, 138), (10, 16, 40, 255)
elif STYLE == "indigo_saturn":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (62, 48, 140), (48, 36, 116), (86, 70, 166), (16, 10, 44, 255)
elif STYLE == "brown_owl":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (146, 98, 60), (124, 80, 46), (170, 122, 82), (44, 26, 12, 255)
elif STYLE == "crimson_heart":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (176, 30, 52), (150, 20, 42), (204, 56, 76), (50, 6, 14, 255)
elif STYLE == "khaki_pyramid":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (196, 172, 120), (172, 148, 98), (216, 196, 148), (70, 56, 30, 255)
elif STYLE == "deepsea_whale":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (20, 96, 130), (14, 78, 108), (40, 120, 156), (4, 26, 40, 255)
elif STYLE == "black_glove":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (40, 40, 46), (28, 28, 34), (62, 62, 70), (0, 0, 0, 255)
elif STYLE == "celtic_ball":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (0, 122, 72), (0, 100, 58), (30, 148, 96), (0, 36, 20, 255)
elif STYLE == "purple_soccer":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (98, 60, 168), (80, 46, 144), (122, 86, 192), (24, 12, 50, 255)
elif STYLE == "dusk_sunmoon":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (232, 120, 84), (208, 98, 66), (246, 148, 114), (70, 26, 12, 255)
elif STYLE == "green_dollar":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (28, 84, 56), (20, 66, 42), (46, 108, 76), (4, 24, 14, 255)
elif STYLE == "sage_leaf":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (150, 174, 130), (128, 152, 108), (174, 196, 156), (40, 54, 30, 255)
elif STYLE == "red_popcorn":
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (196, 36, 40), (170, 26, 30), (222, 64, 66), (56, 6, 8, 255)
else:
    SWEATER, SWEATER_D, SWEATER_L, SHADE = (234, 223, 200), (208, 194, 166), (246, 239, 224), (150, 130, 105, 255)
TEE = (250, 250, 248)

# ---------- audio envelope ----------
with wave.open(VOICE) as w:
    SR = w.getframerate()
    audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
spf = SR // FPS
rms = np.array([np.sqrt(np.mean(audio[i * spf:(i + 1) * spf] ** 2) + 1e-12) for i in range(N)])
voiced = rms[rms > 0.005]
rms = np.clip(rms / np.percentile(voiced, 90), 0, 1) ** 0.8 if voiced.size else np.zeros_like(rms)
env, cur = np.zeros(N), 0.0
for i in range(N):
    cur = rms[i] if rms[i] > cur else cur * 0.55 + rms[i] * 0.45
    env[i] = cur if cur > 0.06 else 0.0
slow = np.convolve(env, np.ones(9) / 9, mode="same")
tm = json.load(open(TIMING))
starts, ends = tm["starts"], tm["ends"]

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

# ---------- background (1x, static, slightly blurred for depth) ----------
def make_bg():
    bg = Image.new("RGB", (W, H))
    arr = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    arr[:] = (np.array([26, 34, 42]) * (1 - yy) + np.array([16, 20, 26]) * yy)[:, :, None].transpose(0, 2, 1) if False else 0
    for c, (a, b) in enumerate([(26, 16), (34, 20), (42, 26)]):
        arr[:, :, c] = a * (1 - yy) + b * yy
    bg = Image.fromarray(arr.astype(np.uint8))
    d = ImageDraw.Draw(bg)
    # foam panels
    for side in (0, 1):
        x0 = 30 if side == 0 else 700
        for r in range(6):
            for c in range(3):
                x, y = x0 + c * 118, 80 + r * 118
                d.rectangle((x, y, x + 108, y + 108), fill=(32, 41, 50))
                for k in range(4):
                    yy0 = y + 8 + k * 26
                    if (r + c) % 2:
                        d.rectangle((x + 6, yy0, x + 102, yy0 + 14), fill=(38, 49, 60))
                    else:
                        xx0 = x + 8 + k * 26
                        d.rectangle((xx0, y + 6, xx0 + 14, y + 102), fill=(38, 49, 60))
    # shelf left with books
    d.rectangle((40, 820, 380, 836), fill=(70, 50, 36))
    xs = 56
    for i, (bw, bh, col) in enumerate([(30, 120, (170, 60, 50)), (24, 100, (60, 110, 140)), (36, 130, (220, 170, 80)),
                                        (26, 110, (90, 140, 90)), (32, 124, (140, 90, 150)), (22, 96, (200, 200, 190))]):
        d.rectangle((xs, 820 - bh, xs + bw, 820), fill=col); xs += bw + 6
    # plant right
    d.rectangle((830, 760, 920, 840), fill=(180, 110, 80))
    for k in range(9):
        a = -math.pi / 2 + (k - 4) * 0.32
        cx, cy = 875 + 90 * math.cos(a), 740 + 110 * math.sin(a)
        d.ellipse((cx - 34, cy - 16, cx + 34, cy + 16), fill=(60, 130, 80))
    d.rectangle((700, 840, 1060, 856), fill=(70, 50, 36))
    # ON AIR sign
    d.rounded_rectangle((760, 120, 1010, 210), radius=18, fill=(120, 24, 30), outline=(255, 90, 90), width=5)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 52)
    d.text((885 - f.getlength("ON AIR") / 2, 134), "ON AIR", font=f, fill=(255, 210, 200))
    bg = bg.filter(ImageFilter.GaussianBlur(4))
    # light glows
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse((-300, -200, 500, 600), fill=(255, 150, 60, 70))
    g.ellipse((700, 300, 1400, 1000), fill=(40, 200, 190, 45))
    g.ellipse((780, 60, 990, 270), fill=(255, 60, 60, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    bg = bg.convert("RGBA"); bg.alpha_composite(glow)
    return bg

# ---------- body (2x, static) ----------
HX, HY = 540, 500  # head center (1x)

def draw_gnome(d, gx, gy):
    OUT = (28, 36, 30)
    RED, RED_D = (204, 52, 52), (160, 34, 40)
    BEARD, BEARD_D = (246, 244, 236), (205, 205, 196)
    # body + boots
    d.polygon([(gx - 95, gy + 360), (gx + 95, gy + 360), (gx + 120, gy + 490), (gx - 120, gy + 490)], fill=(62, 96, 170), outline=OUT, width=8)
    for s_ in (-1, 1):
        d.ellipse((gx + s_ * 62 - 55, gy + 470, gx + s_ * 62 + 55, gy + 530), fill=(90, 56, 34), outline=OUT, width=8)
    # mittens
    for s_ in (-1, 1):
        d.ellipse((gx + s_ * 125 - 34, gy + 380, gx + s_ * 125 + 34, gy + 440), fill=(230, 180, 60), outline=OUT, width=8)
    # beard
    d.polygon([(gx - 125, gy + 240), (gx + 125, gy + 240), (gx + 110, gy + 340), (gx + 50, gy + 430),
               (gx, gy + 470), (gx - 50, gy + 430), (gx - 110, gy + 340)], fill=BEARD, outline=OUT, width=8)
    for k in (-60, -20, 20, 60):
        d.line([(gx + k, gy + 300), (gx + k * 0.6, gy + 420)], fill=BEARD_D, width=7)
    # hat
    d.polygon([(gx - 120, gy + 245), (gx - 70, gy + 120), (gx - 10, gy + 10), (gx + 40, gy - 60),
               (gx + 70, gy + 40), (gx + 105, gy + 150), (gx + 120, gy + 245)], fill=RED, outline=OUT, width=8)
    d.polygon([(gx + 40, gy - 60), (gx + 70, gy + 40), (gx + 105, gy + 150), (gx + 120, gy + 245), (gx + 60, gy + 245),
               (gx + 50, gy + 120)], fill=RED_D)
    d.line([(gx + 40, gy - 60), (gx + 70, gy + 40), (gx + 105, gy + 150), (gx + 120, gy + 245)], fill=OUT, width=8)
    d.rounded_rectangle((gx - 135, gy + 220, gx + 135, gy + 262), radius=20, fill=RED_D, outline=OUT, width=8)
    # nose + cheeks
    d.ellipse((gx - 40, gy + 240, gx + 40, gy + 312), fill=(240, 150, 130), outline=OUT, width=8)
    d.ellipse((gx - 20, gy + 252, gx - 2, gy + 270), fill=(255, 200, 185))
    # little sparkle stitches
    for (x, y) in [(gx - 210, gy + 60), (gx + 200, gy + 120), (gx - 190, gy + 330), (gx + 210, gy + 380)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(230, 220, 120), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(230, 220, 120), width=8)


def star(d, x, y, r, col):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col)

def draw_moon(img, gx, gy):
    OUT = (16, 20, 40)
    YEL, YEL_D = (250, 214, 92), (226, 180, 60)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx_, cy_, r = gx - 10, gy + 260, 200
    d.ellipse((cx_ - r - 8, cy_ - r - 8, cx_ + r + 8, cy_ + r + 8), fill=OUT)
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=YEL)
    # cut out the crescent
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse((cx_ - r + 130, cy_ - r - 70, cx_ + r + 130, cy_ + r - 70), fill=255)
    layer.paste((0, 0, 0, 0), (0, 0), m)
    d = ImageDraw.Draw(layer)
    # shading + sleepy face on the crescent
    d.arc((cx_ - r + 30, cy_ - r + 30, cx_ + r - 30, cy_ + r - 30), 110, 200, fill=YEL_D, width=16)
    ex, ey = cx_ - 95, cy_ + 20
    d.arc((ex - 40, ey - 26, ex + 40, ey + 26), 20, 160, fill=OUT, width=10)
    d.arc((cx_ - 110, cy_ + 70, cx_ - 30, cy_ + 120), 20, 150, fill=OUT, width=10)
    d.ellipse((cx_ - 160, cy_ + 50, cx_ - 120, cy_ + 80), fill=(250, 160, 140))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    for (x, y, rr) in [(gx + 260, gy + 170, 46), (gx + 230, gy + 330, 30), (gx + 120, gy + 420, 36), (gx - 230, gy + 40, 28)]:
        star(d, x, y, rr + 8, OUT)
        star(d, x, y, rr, (255, 240, 170))
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 70)
    for k, (dx, dy, sz) in enumerate([(70, 40, 70), (130, -40, 56), (180, -110, 44)]):
        ff = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", sz)
        d.text((gx + dx, gy + dy), "z", font=ff, fill=(170, 200, 255), stroke_width=6, stroke_fill=OUT)

def draw_frog(d, gx, gy):
    OUT = (30, 40, 26)
    G, G_D, G_L = (112, 192, 88), (84, 156, 66), (150, 214, 120)
    for s_ in (-1, 1):
        fx = gx + s_ * 120
        for k in (-28, 0, 28):
            d.ellipse((fx + k - 22, gy + 420, fx + k + 22, gy + 466), fill=G_D, outline=OUT, width=7)
    d.ellipse((gx - 210, gy + 150, gx + 210, gy + 440), fill=G, outline=OUT, width=9)
    d.ellipse((gx - 150, gy + 300, gx + 150, gy + 430), fill=G_L)
    for s_ in (-1, 1):
        ex, ey = gx + s_ * 115, gy + 160
        d.ellipse((ex - 82, ey - 82, ex + 82, ey + 82), fill=G, outline=OUT, width=9)
        d.ellipse((ex - 56, ey - 56, ex + 56, ey + 56), fill=(255, 255, 255), outline=OUT, width=6)
        d.ellipse((ex - 24 + s_ * 6, ey - 18, ex + 24 + s_ * 6, ey + 30), fill=(20, 20, 20))
        d.ellipse((ex - 12, ey - 14, ex + 2, ey), fill=(255, 255, 255))
    d.chord((gx - 120, gy + 250, gx + 120, gy + 370), 15, 165, fill=(150, 40, 60), outline=OUT, width=8)
    d.ellipse((gx - 50, gy + 325, gx + 50, gy + 366), fill=(240, 120, 140))
    for s_ in (-1, 1):
        d.ellipse((gx + s_ * 165 - 34, gy + 280, gx + s_ * 165 + 34, gy + 316), fill=(240, 150, 150))
        d.ellipse((gx + s_ * 26 - 7, gy + 236, gx + s_ * 26 + 7, gy + 250), fill=OUT)
    for (x, y) in [(gx - 250, gy + 60), (gx + 250, gy + 80), (gx - 260, gy + 380), (gx + 260, gy + 360)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 236, 160), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 236, 160), width=8)

def draw_cookie(img, gx, gy):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    OUT = (52, 30, 20)
    DOUGH, DOUGH_D = (222, 168, 96), (196, 140, 72)
    CHIP_ = (92, 54, 30)
    cx_, cy_, r = gx, gy + 290, 200
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=DOUGH, outline=OUT, width=10)
    d.arc((cx_ - r + 26, cy_ - r + 26, cx_ + r - 26, cy_ + r - 26), 200, 320, fill=DOUGH_D, width=14)
    # bite (top right)
    # chips
    for (x, y, w_, h_) in [(-120, -90, 34, 26), (-40, -140, 28, 22), (40, -60, 30, 24), (-150, 40, 30, 26),
                           (110, 70, 32, 26), (-70, 150, 30, 24), (60, 150, 28, 22), (150, -10, 24, 20)]:
        d.ellipse((cx_ + x - w_, cy_ + y - h_, cx_ + x + w_, cy_ + y + h_), fill=CHIP_)
    # face
    for s_ in (-1, 1):
        ex, ey = cx_ + s_ * 62, cy_ - 10
        d.ellipse((ex - 22, ey - 30, ex + 22, ey + 30), fill=(30, 20, 14))
        d.ellipse((ex - 12, ey - 22, ex + 2, ey - 8), fill=(255, 255, 255))
        d.ellipse((cx_ + s_ * 118 - 30, cy_ + 34, cx_ + s_ * 118 + 30, cy_ + 64), fill=(240, 140, 130))
    d.arc((cx_ - 60, cy_ + 10, cx_ + 60, cy_ + 90), 20, 160, fill=OUT, width=10)
    bites = [(cx_ + 150, cy_ - 150, 58), (cx_ + 190, cy_ - 80, 48), (cx_ + 90, cy_ - 196, 46)]
    bm = Image.new("L", img.size, 0); bd = ImageDraw.Draw(bm)
    for (bx, by, br) in bites:
        bd.ellipse((bx - br, by - br, bx + br, by + br), fill=255)
    ring = Image.new("L", img.size, 0); rd_ = ImageDraw.Draw(ring)
    for (bx, by, br) in bites:
        rd_.ellipse((bx - br - 10, by - br - 10, bx + br + 10, by + br + 10), fill=255)
    cookie_a = layer.getchannel("A")
    ring = Image.fromarray(np.minimum(np.array(ring), np.array(cookie_a)))
    layer.paste(OUT + (255,), (0, 0), ring)
    layer.paste((0, 0, 0, 0), (0, 0), bm)
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    # crumbs + sparkle stitches
    for (x, y) in [(cx_ + 250, cy_ - 40), (cx_ + 270, cy_ + 10), (cx_ + 236, cy_ + 40)]:
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=DOUGH, outline=OUT, width=4)
    for (x, y) in [(gx - 260, gy + 90), (gx - 250, gy + 420), (gx + 250, gy + 440)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 236, 160), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 236, 160), width=8)

def draw_turtle(d, gx, gy):
    OUT = (26, 40, 24)
    SKIN_T = (156, 206, 120)
    SHELL, SHELL_L, SHELL_D = (112, 150, 62), (150, 188, 90), (86, 118, 46)
    # legs + tail (behind shell)
    for (lx, ly) in [(gx - 140, gy + 390), (gx - 50, gy + 410), (gx + 60, gy + 410), (gx + 140, gy + 390)]:
        d.rounded_rectangle((lx - 32, ly - 30, lx + 32, ly + 50), radius=28, fill=SKIN_T, outline=OUT, width=8)
    d.polygon([(gx - 205, gy + 330), (gx - 260, gy + 360), (gx - 200, gy + 365)], fill=SKIN_T, outline=OUT)
    # head + neck
    d.rounded_rectangle((gx + 150, gy + 270, gx + 240, gy + 340), radius=30, fill=SKIN_T, outline=OUT, width=8)
    hx, hy = gx + 265, gy + 270
    d.ellipse((hx - 72, hy - 66, hx + 72, hy + 66), fill=SKIN_T, outline=OUT, width=9)
    d.ellipse((hx - 4, hy - 30, hx + 30, hy + 4), fill=(255, 255, 255), outline=OUT, width=5)
    d.ellipse((hx + 6, hy - 22, hx + 24, hy - 4), fill=(20, 20, 20))
    d.arc((hx - 10, hy + 2, hx + 50, hy + 40), 10, 150, fill=OUT, width=7)
    d.ellipse((hx + 20, hy + 12, hx + 50, hy + 30), fill=(240, 150, 150))
    # shell dome + rim
    d.chord((gx - 210, gy + 150, gx + 210, gy + 520), 180, 360, fill=SHELL, outline=OUT, width=10)
    for (px, py, rx, ry) in [(gx, gy + 230, 62, 52), (gx - 110, gy + 280, 52, 42), (gx + 110, gy + 280, 52, 42)]:
        d.ellipse((px - rx, py - ry, px + rx, py + ry), fill=SHELL_L, outline=SHELL_D, width=7)
    d.rounded_rectangle((gx - 225, gy + 322, gx + 225, gy + 372), radius=25, fill=SHELL_D, outline=OUT, width=9)
    # sparkle stitches
    for (x, y) in [(gx - 250, gy + 110), (gx + 210, gy + 120), (gx - 230, gy + 470)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 236, 160), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 236, 160), width=8)

def draw_bolt(d, gx, gy):
    OUT = (40, 16, 10)
    pts = [(gx + 50, gy + 60), (gx - 110, gy + 300), (gx - 10, gy + 300), (gx - 60, gy + 520),
           (gx + 130, gy + 240), (gx + 30, gy + 240), (gx + 110, gy + 60)]
    d.polygon(pts, fill=(255, 214, 64), outline=OUT, width=12)
    d.line([(gx + 60, gy + 90), (gx - 60, gy + 280)], fill=(255, 244, 170), width=16)
    d.line([(gx + 20, gy + 320), (gx - 20, gy + 440)], fill=(255, 244, 170), width=12)
    for (x, y, r) in [(gx - 230, gy + 120, 22), (gx + 230, gy + 160, 26), (gx - 220, gy + 440, 20), (gx + 220, gy + 450, 22)]:
        d.line([(x - r, y), (x + r, y)], fill=(255, 236, 160), width=8)
        d.line([(x, y - r), (x, y + r)], fill=(255, 236, 160), width=8)

def draw_crystal(img, gx, gy):
    OUT = (20, 18, 30)
    d = ImageDraw.Draw(img)
    # gold stand
    d.polygon([(gx - 130, gy + 470), (gx + 130, gy + 470), (gx + 90, gy + 390), (gx - 90, gy + 390)],
              fill=(214, 168, 64), outline=OUT, width=10)
    d.rounded_rectangle((gx - 160, gy + 462, gx + 160, gy + 510), radius=20, fill=(186, 140, 46), outline=OUT, width=10)
    # glass sphere with soft glow
    cx_, cy_, r = gx, gy + 250, 170
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((cx_ - r - 40, cy_ - r - 40, cx_ + r + 40, cy_ + r + 40), fill=(150, 120, 255, 90))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(img)
    d.ellipse((cx_ - r - 9, cy_ - r - 9, cx_ + r + 9, cy_ + r + 9), fill=OUT)
    for k in range(20):
        f = k / 19
        rr = r * (1 - f * 0.55)
        col = (int(120 + 90 * f), int(110 + 110 * f), int(220 + 30 * f))
        ox, oy = -40 * f, -50 * f
        d.ellipse((cx_ + ox - rr, cy_ + oy - rr, cx_ + ox + rr, cy_ + oy + rr), fill=col)
    d.ellipse((cx_ - 110, cy_ - 120, cx_ - 50, cy_ - 70), fill=(255, 255, 255))
    for (x, y, rr) in [(cx_ + 40, cy_ + 10, 30), (cx_ - 30, cy_ + 70, 20), (cx_ + 80, cy_ - 60, 16)]:
        star(d, x, y, rr + 6, OUT)
        star(d, x, y, rr, (255, 240, 170))
    for (x, y) in [(gx - 250, gy + 100), (gx + 240, gy + 130), (gx + 250, gy + 440)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 236, 160), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 236, 160), width=8)

def draw_globe(img, gx, gy):
    OUT = (24, 30, 44)
    cx_, cy_, r = gx, gy + 270, 190
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=(60, 140, 220))
    G = (96, 190, 110)
    for poly in [
        [(-120, -120), (-40, -150), (10, -110), (-20, -60), (-80, -40), (-130, -70)],
        [(-60, -10), (0, 0), (20, 60), (-10, 140), (-50, 110), (-70, 40)],
        [(60, -140), (150, -90), (160, -20), (100, 0), (70, -60)],
        [(80, 40), (150, 60), (130, 120), (70, 110)],
    ]:
        d.polygon([(cx_ + x, cy_ + y) for x, y in poly], fill=G)
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=255)
    layer.putalpha(Image.fromarray(np.minimum(np.array(layer.getchannel("A")), np.array(m))))
    d = ImageDraw.Draw(layer)
    for k in (-1, 0, 1):
        d.arc((cx_ - r * (0.35 + 0.3 * abs(k)) if k else cx_ - 8, cy_ - r, cx_ + r * (0.35 + 0.3 * abs(k)) if k else cx_ + 8, cy_ + r), 0, 360, fill=(255, 255, 255, 70), width=5)
    for yy in (-0.5, 0, 0.5):
        h = r * math.sqrt(1 - yy * yy)
        d.line([(cx_ - h, cy_ + r * yy), (cx_ + h, cy_ + r * yy)], fill=(255, 255, 255, 70), width=5)
    d.ellipse((cx_ - 120, cy_ - 140, cx_ - 60, cy_ - 100), fill=(255, 255, 255, 90))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    d.ellipse((cx_ - r - 5, cy_ - r - 5, cx_ + r + 5, cy_ + r + 5), outline=OUT, width=10)
    for (x, y) in [(gx - 250, gy + 100), (gx + 250, gy + 120), (gx - 240, gy + 450), (gx + 250, gy + 440)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 236, 160), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 236, 160), width=8)

def draw_bag(d, gx, gy):
    OUT = (40, 24, 34)
    PINK, PINK_D = (238, 108, 150), (206, 82, 124)
    # handles
    d.arc((gx - 100, gy + 100, gx - 10, gy + 280), 180, 360, fill=OUT, width=22)
    d.arc((gx + 10, gy + 100, gx + 100, gy + 280), 180, 360, fill=OUT, width=22)
    d.arc((gx - 100, gy + 100, gx - 10, gy + 280), 180, 360, fill=(250, 220, 120), width=10)
    d.arc((gx + 10, gy + 100, gx + 100, gy + 280), 180, 360, fill=(250, 220, 120), width=10)
    # bag body
    d.polygon([(gx - 170, gy + 190), (gx + 170, gy + 190), (gx + 200, gy + 500), (gx - 200, gy + 500)], fill=PINK, outline=OUT)
    d.line([(gx - 170, gy + 190), (gx + 170, gy + 190), (gx + 200, gy + 500), (gx - 200, gy + 500), (gx - 170, gy + 190)], fill=OUT, width=10)
    d.polygon([(gx + 90, gy + 190), (gx + 170, gy + 190), (gx + 200, gy + 500), (gx + 110, gy + 500)], fill=PINK_D)
    # price tag
    d.rounded_rectangle((gx - 90, gy + 270, gx + 70, gy + 400), radius=22, fill=(255, 250, 236), outline=OUT, width=8)
    d.ellipse((gx - 70, gy + 290, gx - 46, gy + 314), fill=OUT)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 74)
    d.text((gx - 30, gy + 290), "$", font=f, fill=(60, 150, 100))
    for (x, y) in [(gx - 260, gy + 120), (gx + 260, gy + 140), (gx - 260, gy + 450), (gx + 270, gy + 440)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 250, 200), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 250, 200), width=8)

def draw_robot(d, gx, gy):
    OUT = (30, 32, 40)
    METAL, METAL_D = (176, 186, 200), (140, 150, 166)
    # antenna
    d.line([(gx, gy + 150), (gx, gy + 70)], fill=OUT, width=14)
    d.ellipse((gx - 30, gy + 30, gx + 30, gy + 90), fill=(236, 80, 80), outline=OUT, width=8)
    # ears / bolts
    for s_ in (-1, 1):
        d.rounded_rectangle((gx + s_ * 200 - 30, gy + 250, gx + s_ * 200 + 30, gy + 350), radius=14, fill=METAL_D, outline=OUT, width=8)
    # head
    d.rounded_rectangle((gx - 190, gy + 150, gx + 190, gy + 470), radius=60, fill=METAL, outline=OUT, width=10)
    d.rounded_rectangle((gx - 150, gy + 200, gx + 150, gy + 420), radius=40, fill=(34, 44, 60), outline=OUT, width=8)
    # screen face
    for s_ in (-1, 1):
        ex, ey = gx + s_ * 65, gy + 280
        d.rounded_rectangle((ex - 32, ey - 36, ex + 32, ey + 36), radius=18, fill=(90, 230, 240))
        d.rounded_rectangle((ex - 14, ey - 22, ex + 2, ey - 6), radius=6, fill=(220, 255, 255))
    d.arc((gx - 70, gy + 300, gx + 70, gy + 390), 20, 160, fill=(90, 230, 240), width=12)
    d.ellipse((gx - 130, gy + 330, gx - 96, gy + 356), fill=(240, 130, 150))
    d.ellipse((gx + 96, gy + 330, gx + 130, gy + 356), fill=(240, 130, 150))
    for (x, y) in [(gx - 270, gy + 110), (gx + 270, gy + 130), (gx - 260, gy + 470), (gx + 270, gy + 460)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 250, 220), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 250, 220), width=8)

def draw_bulb(d, gx, gy):
    OUT = (40, 20, 20)
    YEL, YEL_L = (255, 214, 72), (255, 240, 170)
    cx_, cy_, r = gx, gy + 250, 150
    # rays
    for k in range(9):
        a = math.pi * (1.05 + k * 0.1125)
        d.line([(cx_ + (r + 40) * math.cos(a), cy_ + (r + 40) * math.sin(a)),
                (cx_ + (r + 95) * math.cos(a), cy_ + (r + 95) * math.sin(a))], fill=YEL, width=14)
    # glass + neck
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=YEL, outline=OUT, width=10)
    d.polygon([(cx_ - 80, cy_ + 110), (cx_ + 80, cy_ + 110), (cx_ + 60, cy_ + 190), (cx_ - 60, cy_ + 190)], fill=YEL, outline=OUT)
    d.ellipse((cx_ - 95, cy_ - 95, cx_ - 40, cy_ - 40), fill=YEL_L)
    # filament
    d.line([(cx_ - 45, cy_ + 60), (cx_ - 25, cy_ - 10), (cx_, cy_ + 40), (cx_ + 25, cy_ - 10), (cx_ + 45, cy_ + 60)], fill=(220, 120, 30), width=9)
    # screw base
    for k in range(3):
        y = cy_ + 190 + k * 34
        d.rounded_rectangle((cx_ - 62, y, cx_ + 62, y + 30), radius=12, fill=(180, 186, 196), outline=OUT, width=7)
    d.rounded_rectangle((cx_ - 34, cy_ + 292, cx_ + 34, cy_ + 322), radius=12, fill=(90, 94, 104), outline=OUT, width=7)

def draw_coin(d, gx, gy):
    OUT = (60, 40, 6)
    G, G_D, G_L = (240, 190, 60), (206, 150, 34), (255, 228, 140)
    cx_, cy_, r = gx, gy + 270, 175
    d.ellipse((cx_ - r + 14, cy_ - r + 18, cx_ + r + 14, cy_ + r + 18), fill=G_D, outline=OUT, width=10)
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=G, outline=OUT, width=10)
    d.ellipse((cx_ - r + 30, cy_ - r + 30, cx_ + r - 30, cy_ + r - 30), outline=G_D, width=10)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 220)
    d.text((cx_ - f.getlength("$") / 2, cy_ - 140), "$", font=f, fill=G_D)
    d.text((cx_ - f.getlength("$") / 2 - 6, cy_ - 146), "$", font=f, fill=(255, 246, 200))
    d.arc((cx_ - r + 50, cy_ - r + 50, cx_ + r - 50, cy_ + r - 50), 200, 250, fill=G_L, width=14)
    for (x, y) in [(gx - 270, gy + 120), (gx + 270, gy + 140), (gx - 260, gy + 440), (gx + 280, gy + 430)]:
        d.line([(x - 24, y), (x + 24, y)], fill=(255, 220, 120), width=8)
        d.line([(x, y - 24), (x, y + 24)], fill=(255, 220, 120), width=8)

def draw_baseball(d, gx, gy):
    OUT = (30, 30, 40)
    cx_, cy_, r = gx, gy + 270, 175
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=(248, 246, 238), outline=OUT, width=10)
    d.ellipse((cx_ - r + 20, cy_ - r + 20, cx_ + r - 20, cy_ + r - 20), outline=(226, 222, 210), width=8)
    RED = (214, 52, 52)
    for s_ in (-1, 1):
        box = (cx_ + s_ * 120 - 150, cy_ - 160, cx_ + s_ * 120 + 150, cy_ + 160)
        a0, a1 = (300, 60) if s_ < 0 else (120, 240)
        d.arc(box, a0, a1, fill=RED, width=8)
        for k in range(9):
            ang = math.radians((a0 + ((a1 - a0) % 360) * (k + 0.5) / 9))
            px = cx_ + s_ * 120 + 150 * math.cos(ang); py = cy_ + 160 * math.sin(ang)
            nx, ny = math.cos(ang), math.sin(ang)
            tx, ty = -ny, nx
            d.line([(px - 16 * nx + 10 * tx, py - 16 * ny + 10 * ty), (px + 16 * nx + 10 * tx, py + 16 * ny + 10 * ty)], fill=RED, width=5)
    for (x, y) in [(gx - 270, gy + 120), (gx + 270, gy + 140), (gx - 260, gy + 440), (gx + 280, gy + 430)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 240, 200), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 240, 200), width=8)

def draw_piggy(d, gx, gy):
    OUT = (70, 30, 40)
    P, P_D = (246, 160, 180), (220, 128, 150)
    cx_, cy_ = gx, gy + 290
    for x in (-110, -40, 50, 120):
        d.rounded_rectangle((cx_ + x - 26, cy_ + 90, cx_ + x + 26, cy_ + 170), radius=12, fill=P_D, outline=OUT, width=8)
    d.polygon([(cx_ - 80, cy_ - 120), (cx_ - 40, cy_ - 200), (cx_ - 10, cy_ - 110)], fill=P_D, outline=OUT)
    d.ellipse((cx_ - 200, cy_ - 150, cx_ + 200, cy_ + 140), fill=P, outline=OUT, width=10)
    d.line([(cx_ - 50, cy_ - 132), (cx_ + 50, cy_ - 132)], fill=OUT, width=12)
    d.ellipse((cx_ + 150, cy_ - 40, cx_ + 250, cy_ + 50), fill=P_D, outline=OUT, width=9)
    d.ellipse((cx_ + 178, cy_ - 10, cx_ + 196, cy_ + 16), fill=OUT)
    d.ellipse((cx_ + 206, cy_ - 10, cx_ + 224, cy_ + 16), fill=OUT)
    d.ellipse((cx_ + 80, cy_ - 70, cx_ + 108, cy_ - 42), fill=OUT)
    d.ellipse((cx_ + 60, cy_ + 10, cx_ + 110, cy_ + 40), fill=(250, 120, 140))
    d.arc((cx_ - 260, cy_ - 40, cx_ - 190, cy_ + 30), 100, 350, fill=OUT, width=9)
    # coin dropping in
    d.ellipse((cx_ - 40, cy_ - 270, cx_ + 40, cy_ - 190), fill=(240, 196, 60), outline=OUT, width=8)
    for (x, y) in [(gx - 280, gy + 120), (gx + 280, gy + 140), (gx - 270, gy + 440), (gx + 290, gy + 430)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 250, 220), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 250, 220), width=8)

def draw_palm(d, gx, gy):
    OUT = (40, 30, 30)
    # sunset sun
    d.ellipse((gx - 40, gy + 120, gx + 260, gy + 420), fill=(255, 196, 80))
    for k in range(3):
        y = gy + 300 + k * 36
        d.rectangle((gx - 40, y, gx + 260, y + 12), fill=SWEATER)
    # trunk
    pts = [(gx - 60 + 6 * math.sin(i / 3), gy + 520 - i * 26) for i in range(14)]
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=(150, 98, 54), width=34)
        d.line([(pts[i][0] - 16, pts[i][1]), (pts[i][0] + 16, pts[i][1])], fill=(120, 74, 38), width=5)
    tx, ty = pts[-1]
    # fronds
    for ang in (-160, -125, -90, -55, -20, 20):
        a = math.radians(ang)
        ex, ey = tx + 190 * math.cos(a), ty + 190 * math.sin(a) + 40
        mx, my = tx + 100 * math.cos(a), ty + 100 * math.sin(a) - 30
        d.line([(tx, ty), (mx, my), (ex, ey)], fill=(46, 150, 80), width=30, joint="curve")
    d.ellipse((tx - 30, ty - 20, tx + 10, ty + 20), fill=(120, 74, 38))
    d.ellipse((tx - 5, ty - 10, tx + 35, ty + 30), fill=(120, 74, 38))
    for (x, y) in [(gx - 280, gy + 120), (gx + 290, gy + 140), (gx - 270, gy + 460)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 240, 220), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 240, 220), width=8)

def draw_controller(d, gx, gy):
    OUT = (20, 20, 26)
    BODY = (44, 46, 56)
    cx_, cy_ = gx, gy + 280
    d.rounded_rectangle((cx_ - 230, cy_ - 110, cx_ + 230, cy_ + 60), radius=80, fill=BODY, outline=OUT, width=10)
    d.ellipse((cx_ - 260, cy_ - 60, cx_ - 90, cy_ + 170), fill=BODY, outline=OUT, width=10)
    d.ellipse((cx_ + 90, cy_ - 60, cx_ + 260, cy_ + 170), fill=BODY, outline=OUT, width=10)
    d.rounded_rectangle((cx_ - 215, cy_ - 95, cx_ + 215, cy_ + 45), radius=70, fill=BODY)
    # d-pad
    d.rectangle((cx_ - 175, cy_ - 30, cx_ - 95, cy_ - 2), fill=(200, 200, 210))
    d.rectangle((cx_ - 149, cy_ - 56, cx_ - 121, cy_ + 24), fill=(200, 200, 210))
    # buttons
    for (bx, by, col) in [(cx_ + 135, cy_ - 50, (90, 220, 140)), (cx_ + 175, cy_ - 15, (236, 90, 90)),
                          (cx_ + 95, cy_ - 15, (90, 160, 240)), (cx_ + 135, cy_ + 20, (240, 200, 80))]:
        d.ellipse((bx - 20, by - 20, bx + 20, by + 20), fill=col)
    # sticks
    for sx in (cx_ - 60, cx_ + 50):
        d.ellipse((sx - 32, cy_ + 10, sx + 32, cy_ + 74), fill=(26, 26, 32), outline=(120, 120, 130), width=6)
    # neon glow lines
    d.line([(cx_ - 120, cy_ - 140), (cx_ + 120, cy_ - 140)], fill=(236, 70, 170), width=10)
    d.line([(cx_ - 90, cy_ - 165), (cx_ + 90, cy_ - 165)], fill=(40, 200, 220), width=8)

def _sparkles(d, gx, gy, col=(255, 245, 210)):
    for (x, y) in [(gx - 280, gy + 120), (gx + 290, gy + 140), (gx - 270, gy + 460), (gx + 290, gy + 450)]:
        d.line([(x - 22, y), (x + 22, y)], fill=col, width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=col, width=8)

def draw_headphones(d, gx, gy):
    OUT = (20, 24, 20)
    cx_, cy_ = gx, gy + 300
    d.arc((cx_ - 190, cy_ - 230, cx_ + 190, cy_ + 150), 190, 350, fill=OUT, width=40)
    d.arc((cx_ - 190, cy_ - 230, cx_ + 190, cy_ + 150), 190, 350, fill=(60, 64, 70), width=22)
    for s_ in (-1, 1):
        x = cx_ + s_ * 175
        d.rounded_rectangle((x - 60, cy_ - 40, x + 60, cy_ + 130), radius=40, fill=(40, 42, 48), outline=OUT, width=10)
        d.rounded_rectangle((x - 30 + s_ * 40, cy_ - 10, x + 30 + s_ * 40, cy_ + 100), radius=22, fill=(30, 200, 96))
    for k, (x, y) in enumerate([(cx_ - 40, cy_ - 20), (cx_ + 30, cy_ + 40)]):
        d.ellipse((x - 24, y + 40, x + 14, y + 72), fill=(255, 255, 255))
        d.line([(x + 12, y + 56), (x + 12, y - 30)], fill=(255, 255, 255), width=10)
        d.line([(x + 12, y - 30), (x + 44, y - 10)], fill=(255, 255, 255), width=10)
    _sparkles(d, gx, gy)

def draw_clock(d, gx, gy):
    OUT = (40, 30, 50)
    cx_, cy_, r = gx, gy + 290, 165
    for s_ in (-1, 1):
        d.ellipse((cx_ + s_ * 120 - 60, cy_ - r - 50, cx_ + s_ * 120 + 60, cy_ - r + 40), fill=(236, 90, 110), outline=OUT, width=9)
        d.line([(cx_ + s_ * 110, cy_ + r - 20), (cx_ + s_ * 150, cy_ + r + 40)], fill=OUT, width=14)
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=(250, 248, 240), outline=OUT, width=12)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(cx_ + (r - 30) * math.sin(a), cy_ - (r - 30) * math.cos(a)), (cx_ + (r - 12) * math.sin(a), cy_ - (r - 12) * math.cos(a))], fill=OUT, width=7)
    d.line([(cx_, cy_), (cx_, cy_ - 110)], fill=OUT, width=12)
    d.line([(cx_, cy_), (cx_ + 80, cy_ + 30)], fill=(220, 70, 90), width=10)
    d.ellipse((cx_ - 14, cy_ - 14, cx_ + 14, cy_ + 14), fill=OUT)
    _sparkles(d, gx, gy)

def draw_rocket(d, gx, gy):
    OUT = (10, 10, 20)
    for (x, y, r) in [(gx - 230, gy + 90, 6), (gx + 200, gy + 60, 5), (gx + 250, gy + 330, 7), (gx - 260, gy + 380, 5), (gx - 120, gy + 20, 4), (gx + 120, gy + 470, 5)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 230))
    cx_, cy_ = gx, gy + 280
    d.polygon([(cx_ - 70, cy_ + 120), (cx_ - 150, cy_ + 200), (cx_ - 70, cy_ + 40)], fill=(230, 70, 70), outline=OUT)
    d.polygon([(cx_ + 70, cy_ + 120), (cx_ + 150, cy_ + 200), (cx_ + 70, cy_ + 40)], fill=(230, 70, 70), outline=OUT)
    d.polygon([(cx_, cy_ - 230), (cx_ + 80, cy_ - 100), (cx_ + 80, cy_ + 150), (cx_ - 80, cy_ + 150), (cx_ - 80, cy_ - 100)], fill=(236, 238, 244), outline=OUT)
    d.polygon([(cx_, cy_ - 230), (cx_ + 60, cy_ - 130), (cx_ - 60, cy_ - 130)], fill=(230, 70, 70))
    d.ellipse((cx_ - 42, cy_ - 70, cx_ + 42, cy_ + 14), fill=(90, 170, 240), outline=OUT, width=9)
    d.polygon([(cx_ - 50, cy_ + 150), (cx_ + 50, cy_ + 150), (cx_, cy_ + 280)], fill=(255, 170, 50))
    d.polygon([(cx_ - 25, cy_ + 150), (cx_ + 25, cy_ + 150), (cx_, cy_ + 220)], fill=(255, 230, 120))

def draw_xtree(d, gx, gy):
    OUT = (20, 40, 20)
    cx_ = gx
    G = (40, 140, 70)
    for k, (y0, w) in enumerate([(gy + 110, 120), (gy + 210, 170), (gy + 310, 220)]):
        d.polygon([(cx_, y0 - 20), (cx_ + w, y0 + 130), (cx_ - w, y0 + 130)], fill=G, outline=OUT)
    d.rectangle((cx_ - 35, gy + 440, cx_ + 35, gy + 510), fill=(130, 80, 40))
    star_pts = []
    for k in range(10):
        r = 52 if k % 2 == 0 else 22
        a = -math.pi / 2 + k * math.pi / 5
        star_pts.append((cx_ + r * math.cos(a), gy + 70 + r * math.sin(a)))
    d.polygon(star_pts, fill=(255, 214, 60), outline=OUT)
    for (x, y, c) in [(cx_ - 50, gy + 200, (255, 214, 60)), (cx_ + 60, gy + 260, (90, 170, 255)), (cx_ - 90, gy + 340, (255, 255, 255)),
                      (cx_ + 30, gy + 370, (255, 214, 60)), (cx_ + 130, gy + 410, (90, 170, 255)), (cx_ - 140, gy + 420, (255, 140, 200))]:
        d.ellipse((x - 18, y - 18, x + 18, y + 18), fill=c, outline=OUT, width=4)
    for (x, y) in [(gx - 280, gy + 150), (gx + 280, gy + 120), (gx - 270, gy + 430), (gx + 290, gy + 420)]:
        for k in range(3):
            a = k * math.pi / 3
            d.line([(x - 26 * math.cos(a), y - 26 * math.sin(a)), (x + 26 * math.cos(a), y + 26 * math.sin(a))], fill=(255, 255, 255), width=7)

def draw_phone(d, gx, gy):
    OUT = (20, 20, 24)
    cx_, cy_ = gx, gy + 290
    d.rounded_rectangle((cx_ - 120, cy_ - 220, cx_ + 120, cy_ + 220), radius=40, fill=(30, 32, 40), outline=OUT, width=10)
    d.rounded_rectangle((cx_ - 98, cy_ - 180, cx_ + 98, cy_ + 180), radius=20, fill=(240, 90, 130))
    d.rounded_rectangle((cx_ - 98, cy_ - 30, cx_ + 98, cy_ + 180), radius=20, fill=(90, 200, 220))
    d.polygon([(cx_ - 26, cy_ - 140), (cx_ - 26, cy_ - 70), (cx_ + 32, cy_ - 105)], fill=(255, 255, 255))
    for k in range(3):
        y = cy_ + 30 + k * 40
        d.line([(cx_ - 70, y), (cx_ + 70 - k * 30, y)], fill=(255, 255, 255), width=10)
    d.line([(cx_ + 140, cy_ - 60), (cx_ + 140, cy_ + 60)], fill=(255, 255, 220), width=10)
    d.polygon([(cx_ + 120, cy_ - 50), (cx_ + 160, cy_ - 50), (cx_ + 140, cy_ - 90)], fill=(255, 255, 220))
    _sparkles(d, gx, gy)

def draw_bats(d, gx, gy):
    OUT = (40, 26, 16)
    WOOD, WOOD_D = (214, 160, 96), (180, 126, 70)
    cx_, cy_ = gx, gy + 290
    for sgn in (-1, 1):
        a = math.radians(45 * sgn)
        ux, uy = math.sin(a), -math.cos(a)
        px, py = -uy, ux
        L0, L1 = -230, 210
        pts = []
        for t, w in [(L0, 14), (L0 + 40, 14), (L0 + 60, 11), (0, 20), (L1 - 40, 34), (L1, 30)]:
            pts.append((cx_ + ux * t + px * w, cy_ + uy * t + py * w))
        for t, w in reversed([(L0, 14), (L0 + 40, 14), (L0 + 60, 11), (0, 20), (L1 - 40, 34), (L1, 30)]):
            pts.append((cx_ + ux * t - px * w, cy_ + uy * t - py * w))
        d.polygon(pts, fill=WOOD, outline=OUT)
        d.line(pts + [pts[0]], fill=OUT, width=8)
        kx, ky = cx_ + ux * (L0 - 6), cy_ + uy * (L0 - 6)
        d.ellipse((kx - 24, ky - 24, kx + 24, ky + 24), fill=WOOD_D, outline=OUT, width=7)
    r = 70
    by = cy_ + 150
    d.ellipse((cx_ - r, by - r, cx_ + r, by + r), fill=(250, 248, 240), outline=OUT, width=8)
    d.arc((cx_ - r - 40, by - r, cx_ + r - 70, by + r), 300, 60, fill=(214, 52, 52), width=6)
    d.arc((cx_ - r + 70, by - r, cx_ + r + 40, by + r), 120, 240, fill=(214, 52, 52), width=6)
    for (x, y) in [(gx - 280, gy + 130), (gx + 290, gy + 140), (gx - 270, gy + 460), (gx + 290, gy + 450)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 255, 230), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 255, 230), width=8)

def draw_folder(d, gx, gy):
    OUT = (40, 32, 20)
    TAN, TAN_D = (226, 190, 120), (198, 160, 92)
    x0, y0, x1, y1 = gx - 200, gy + 160, gx + 200, gy + 440
    d.polygon([(x0, y0 - 40), (x0 + 140, y0 - 40), (x0 + 170, y0), (x1, y0), (x1, y1), (x0, y1)], fill=TAN_D, outline=OUT)
    d.rectangle((x0 + 20, y0 - 10, x1 - 20, y1 - 40), fill=(250, 250, 244))
    for k in range(4):
        d.line([(x0 + 50, y0 + 20 + k * 34), (x1 - 60 - (k % 2) * 60, y0 + 20 + k * 34)], fill=(150, 150, 160), width=7)
    d.polygon([(x0, y0 + 60), (x1, y0 + 60), (x1 - 10, y1), (x0 + 10, y1)], fill=TAN, outline=OUT)
    d.line([(x0, y0 + 60), (x1, y0 + 60), (x1 - 10, y1), (x0 + 10, y1), (x0, y0 + 60)], fill=OUT, width=9)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 64)
    d.rounded_rectangle((gx - 110, y0 + 130, gx + 110, y0 + 210), radius=10, outline=(190, 40, 40), width=8)
    d.text((gx - f.getlength("FILES") / 2, y0 + 136), "FILES", font=f, fill=(190, 40, 40))

def draw_reel(d, gx, gy):
    OUT = (10, 10, 14)
    SIL, SIL_D = (196, 200, 210), (150, 156, 170)
    cx_, cy_, r = gx, gy + 280, 175
    d.ellipse((cx_ - r, cy_ - r, cx_ + r, cy_ + r), fill=SIL, outline=OUT, width=10)
    d.ellipse((cx_ - r + 26, cy_ - r + 26, cx_ + r - 26, cy_ + r - 26), outline=SIL_D, width=8)
    for k in range(6):
        a = k * math.pi / 3
        hx, hy = cx_ + 100 * math.cos(a), cy_ + 100 * math.sin(a)
        d.ellipse((hx - 36, hy - 36, hx + 36, hy + 36), fill=(30, 32, 42), outline=OUT, width=6)
    d.ellipse((cx_ - 26, cy_ - 26, cx_ + 26, cy_ + 26), fill=(30, 32, 42), outline=OUT, width=6)
    # film strip
    d.polygon([(cx_ + 150, cy_ + 90), (cx_ + 300, cy_ + 230), (cx_ + 260, cy_ + 275), (cx_ + 110, cy_ + 135)], fill=(20, 20, 26), outline=(200, 170, 80))
    for k in range(4):
        x = cx_ + 150 + k * 36; y = cy_ + 120 + k * 34
        d.rectangle((x - 8, y - 8, x + 8, y + 8), fill=(240, 210, 120))
    for (x, y) in [(gx - 270, gy + 120), (gx + 260, gy + 110), (gx - 260, gy + 450)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(250, 220, 140), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(250, 220, 140), width=8)

def draw_hotdog(d, gx, gy):
    OUT = (50, 26, 12)
    BUN, BUN_D = (236, 184, 110), (206, 150, 80)
    SAU = (196, 78, 52)
    cx_, cy_ = gx, gy + 300
    d.rounded_rectangle((cx_ - 230, cy_ - 30, cx_ + 230, cy_ + 90), radius=60, fill=BUN_D, outline=OUT, width=10)
    d.rounded_rectangle((cx_ - 260, cy_ - 70, cx_ + 260, cy_ + 10), radius=40, fill=SAU, outline=OUT, width=10)
    d.rounded_rectangle((cx_ - 230, cy_ - 10, cx_ + 230, cy_ + 70), radius=50, fill=BUN, outline=OUT, width=10)
    pts = [(cx_ - 210 + i * 14, cy_ - 36 + (12 if (i // 2) % 2 else -12)) for i in range(31)]
    d.line(pts, fill=(250, 210, 50), width=12, joint="curve")
    for (x, y) in [(gx - 270, gy + 140), (gx + 280, gy + 130), (gx - 260, gy + 450), (gx + 280, gy + 440)]:
        d.line([(x - 22, y), (x + 22, y)], fill=(255, 250, 220), width=8)
        d.line([(x, y - 22), (x, y + 22)], fill=(255, 250, 220), width=8)

def draw_slime(d, gx, gy):
    grid = ["....GGGG....",
            "..GGGGGGGG..",
            ".GGGGGGGGGG.",
            "GGWWGGGGWWGG",
            "GGWKGGGGWKGG",
            "GGGGGGGGGGGG",
            "GGGGPGGPGGGG",
            "GGGGGPPGGGGG",
            ".GGGGGGGGGG.",
            "GG.GG..GG.GG"]
    cols = {"G": (110, 230, 130), "W": (255, 255, 255), "K": (20, 20, 30), "P": (40, 120, 60)}
    px = 34
    x0, y0 = gx - 6 * px, gy + 110
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in cols:
                d.rectangle((x0 + c * px, y0 + r * px, x0 + (c + 1) * px - 1, y0 + (r + 1) * px - 1), fill=cols[ch])
    for (x, y) in [(gx - 280, gy + 120), (gx + 280, gy + 130), (gx - 270, gy + 460), (gx + 290, gy + 450)]:
        d.rectangle((x - 12, y - 12, x + 12, y + 12), fill=(250, 220, 120))

def draw_chatbubble(d, gx, gy):
    OUT = (40, 20, 20)
    d.rounded_rectangle((gx - 200, gy + 140, gx + 200, gy + 400), radius=60, fill=(255, 255, 255), outline=OUT, width=10)
    d.polygon([(gx - 110, gy + 395), (gx - 160, gy + 480), (gx - 40, gy + 398)], fill=(255, 255, 255), outline=OUT)
    d.line([(gx - 110, gy + 395), (gx - 160, gy + 480), (gx - 40, gy + 398)], fill=OUT, width=10)
    for k in (-1, 0, 1):
        d.ellipse((gx + k * 100 - 30, gy + 240, gx + k * 100 + 30, gy + 300), fill=(60, 160, 240))
    _sparkles(d, gx, gy)

def draw_playbtn(d, gx, gy):
    OUT = (30, 10, 10)
    d.ellipse((gx - 160, gy + 140, gx + 160, gy + 460), fill=(250, 210, 70), outline=OUT, width=10)
    d.polygon([(gx - 50, gy + 220), (gx - 50, gy + 380), (gx + 85, gy + 300)], fill=(30, 40, 90))
    _sparkles(d, gx, gy)

def draw_camera(d, gx, gy):
    OUT = (30, 24, 24)
    d.rounded_rectangle((gx - 70, gy + 140, gx + 40, gy + 200), radius=14, fill=(60, 60, 70), outline=OUT, width=8)
    d.rounded_rectangle((gx - 220, gy + 180, gx + 220, gy + 450), radius=40, fill=(60, 60, 70), outline=OUT, width=10)
    d.ellipse((gx - 110, gy + 210, gx + 110, gy + 430), fill=(30, 30, 36), outline=(190, 190, 200), width=12)
    d.ellipse((gx - 60, gy + 260, gx + 60, gy + 380), fill=(70, 120, 200))
    d.ellipse((gx - 40, gy + 275, gx - 10, gy + 305), fill=(220, 240, 255))
    d.ellipse((gx + 150, gy + 210, gx + 190, gy + 250), fill=(250, 210, 80))
    _sparkles(d, gx, gy)

def draw_codetag(d, gx, gy):
    G = (130, 240, 150)
    cy_ = gy + 300
    d.line([(gx - 120, cy_ - 110), (gx - 230, cy_), (gx - 120, cy_ + 110)], fill=G, width=36, joint="curve")
    d.line([(gx + 120, cy_ - 110), (gx + 230, cy_), (gx + 120, cy_ + 110)], fill=G, width=36, joint="curve")
    d.line([(gx + 50, cy_ - 140), (gx - 50, cy_ + 140)], fill=(250, 220, 110), width=34)
    _sparkles(d, gx, gy)

def draw_scissors(d, gx, gy):
    OUT = (30, 10, 24)
    cx_, cy_ = gx, gy + 300
    for s_ in (-1, 1):
        d.line([(cx_ + s_ * 30, cy_ + 20), (cx_ - s_ * 170, cy_ - 190)], fill=(210, 214, 226), width=34)
        d.ellipse((cx_ + s_ * 110 - 70, cy_ + 60, cx_ + s_ * 110 + 70, cy_ + 200), outline=(250, 200, 80), width=26)
    d.ellipse((cx_ - 18, cy_ - 2, cx_ + 18, cy_ + 34), fill=OUT)
    _sparkles(d, gx, gy)

def draw_hihola(d, gx, gy):
    OUT = (20, 40, 44)
    f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Black.otf", 74)
    d.rounded_rectangle((gx - 250, gy + 130, gx - 20, gy + 290), radius=40, fill=(255, 255, 255), outline=OUT, width=9)
    d.polygon([(gx - 200, gy + 286), (gx - 230, gy + 350), (gx - 140, gy + 288)], fill=(255, 255, 255))
    d.text((gx - 135 - f.getlength("HI") / 2, gy + 160), "HI", font=f, fill=(40, 60, 120))
    d.rounded_rectangle((gx - 10, gy + 290, gx + 270, gy + 450), radius=40, fill=(250, 210, 80), outline=OUT, width=9)
    d.polygon([(gx + 210, gy + 446), (gx + 240, gy + 510), (gx + 150, gy + 448)], fill=(250, 210, 80))
    d.text((gx + 130 - f.getlength("HOLA") / 2, gy + 320), "HOLA", font=f, fill=(120, 40, 40))

def draw_crashchart(d, gx, gy):
    R = (240, 70, 70)
    pts = [(gx - 230, gy + 170), (gx - 140, gy + 230), (gx - 80, gy + 200), (gx, gy + 300), (gx + 60, gy + 270), (gx + 180, gy + 400)]
    d.line(pts, fill=R, width=34, joint="curve")
    d.polygon([(gx + 230, gy + 450), (gx + 120, gy + 430), (gx + 210, gy + 340)], fill=R)
    d.line([(gx - 250, gy + 470), (gx + 250, gy + 470)], fill=(200, 204, 214), width=12)
    d.line([(gx - 250, gy + 120), (gx - 250, gy + 470)], fill=(200, 204, 214), width=12)
    _sparkles(d, gx, gy)

def draw_soda(d, gx, gy):
    d.rounded_rectangle((gx - 90, gy + 130, gx + 90, gy + 450), radius=30, fill=(214, 40, 40))
    d.rectangle((gx - 90, gy + 160, gx + 90, gy + 180), fill=(200, 204, 214))
    d.rectangle((gx - 90, gy + 410, gx + 90, gy + 428), fill=(200, 204, 214))
    d.line([(gx - 70, gy + 300), (gx - 20, gy + 270), (gx + 30, gy + 320), (gx + 70, gy + 290)], fill=(250, 250, 250), width=14)
    d.line([(gx + 40, gy + 140), (gx + 110, gy + 20)], fill=(250, 250, 250), width=16)
    _sparkles(d, gx, gy)

def draw_chip(d, gx, gy):
    G = (118, 200, 60)
    d.rounded_rectangle((gx - 140, gy + 160, gx + 140, gy + 440), radius=20, fill=(40, 44, 50), outline=G, width=12)
    d.rectangle((gx - 70, gy + 230, gx + 70, gy + 370), outline=G, width=10)
    for k in range(5):
        o = -100 + k * 50
        d.line([(gx + o, gy + 110), (gx + o, gy + 160)], fill=G, width=12)
        d.line([(gx + o, gy + 440), (gx + o, gy + 490)], fill=G, width=12)
        d.line([(gx - 190, gy + 200 + k * 50), (gx - 140, gy + 200 + k * 50)], fill=G, width=12)
        d.line([(gx + 140, gy + 200 + k * 50), (gx + 190, gy + 200 + k * 50)], fill=G, width=12)

def draw_ballot(d, gx, gy):
    W_ = (240, 240, 236)
    d.rectangle((gx - 160, gy + 250, gx + 160, gy + 460), fill=W_)
    d.rectangle((gx - 70, gy + 270, gx + 70, gy + 290), fill=(40, 40, 50))
    d.polygon([(gx - 60, gy + 280), (gx + 60, gy + 280), (gx + 70, gy + 120), (gx - 50, gy + 110)], fill=W_)
    d.line([(gx - 30, gy + 190), (gx - 5, gy + 220), (gx + 45, gy + 150)], fill=(36, 98, 210), width=14)
    _sparkles(d, gx, gy)

def draw_star(d, gx, gy):
    cy = gy + 300; pts = []
    for k in range(10):
        r = 170 if k % 2 == 0 else 70
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((gx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=(238, 236, 220))

def draw_thermo(d, gx, gy):
    d.rounded_rectangle((gx - 40, gy + 90, gx + 40, gy + 380), radius=40, fill=(250, 250, 250))
    d.ellipse((gx - 80, gy + 340, gx + 80, gy + 500), fill=(220, 40, 40))
    d.rounded_rectangle((gx - 18, gy + 150, gx + 18, gy + 400), radius=18, fill=(220, 40, 40))
    for k in range(4):
        d.line([(gx + 50, gy + 140 + k * 55), (gx + 85, gy + 140 + k * 55)], fill=(250, 250, 250), width=10)
    for a in range(8):
        ang = a * math.pi / 4
        d.line([(gx - 200 + 60 * math.cos(ang), gy + 180 + 60 * math.sin(ang)), (gx - 200 + 95 * math.cos(ang), gy + 180 + 95 * math.sin(ang))], fill=(255, 220, 80), width=14)
    d.ellipse((gx - 245, gy + 135, gx - 155, gy + 225), fill=(255, 220, 80))

def draw_dome(d, gx, gy):
    W_ = (244, 244, 240)
    d.rectangle((gx - 230, gy + 400, gx + 230, gy + 470), fill=W_)
    for k in range(6):
        x = gx - 190 + k * 76
        d.rectangle((x, gy + 300, x + 26, gy + 400), fill=W_)
    d.rectangle((gx - 220, gy + 280, gx + 220, gy + 305), fill=W_)
    d.pieslice((gx - 130, gy + 150, gx + 130, gy + 410), 180, 360, fill=W_)
    d.rectangle((gx - 12, gy + 90, gx + 12, gy + 160), fill=W_)
    d.ellipse((gx - 22, gy + 70, gx + 22, gy + 110), fill=W_)

def draw_paw(d, gx, gy):
    C = (236, 230, 210)
    d.ellipse((gx - 110, gy + 250, gx + 110, gy + 430), fill=C)
    for ox, oy in ((-150, 170), (-60, 110), (60, 110), (150, 170)):
        d.ellipse((gx + ox - 50, gy + oy - 60, gx + ox + 50, gy + oy + 60), fill=C)

def draw_umbrella(d, gx, gy):
    d.pieslice((gx - 220, gy + 120, gx + 220, gy + 520), 180, 360, fill=(240, 90, 90))
    for k in (-1, 1):
        d.pieslice((gx - 75 + k * 0, gy + 120, gx + 75, gy + 520), 180, 360, fill=(255, 220, 90))
    d.line([(gx, gy + 320), (gx, gy + 520)], fill=(60, 60, 70), width=16)
    d.arc((gx, gy + 470, gx + 80, gy + 550), 0, 180, fill=(60, 60, 70), width=16)
    for x, y in ((-200, 560), (-120, 600), (150, 580), (210, 520)):
        d.ellipse((gx + x - 10, gy + y - 18, gx + x + 10, gy + y + 18), fill=(220, 240, 255))

def draw_pill(d, gx, gy):
    cap = Image.new("RGBA", (520, 520), (0, 0, 0, 0)); cd = ImageDraw.Draw(cap)
    cd.rounded_rectangle((60, 190, 460, 330), radius=70, fill=(250, 250, 250))
    cd.rounded_rectangle((60, 190, 260, 330), radius=70, fill=(255, 214, 90))
    cd.rectangle((200, 190, 260, 330), fill=(255, 214, 90))
    cap = cap.rotate(30, resample=Image.BICUBIC)
    return cap

def draw_shield(d, gx, gy):
    d.polygon([(gx, gy + 110), (gx + 180, gy + 170), (gx + 160, gy + 360), (gx, gy + 480), (gx - 160, gy + 360), (gx - 180, gy + 170)], fill=(250, 250, 250))
    d.line([(gx - 80, gy + 300), (gx - 20, gy + 360), (gx + 90, gy + 230)], fill=(40, 150, 100), width=30)

def draw_brain(d, gx, gy):
    P = (255, 196, 214); D = (214, 120, 150)
    for ox, oy, r in ((-90, 250, 110), (0, 210, 120), (90, 250, 110), (-50, 340, 110), (60, 340, 110)):
        d.ellipse((gx + ox - r, gy + oy - r, gx + ox + r, gy + oy + r), fill=P)
    for k in range(4):
        d.arc((gx - 150 + k * 70, gy + 180, gx - 70 + k * 70, gy + 300), 200, 340, fill=D, width=12)
        d.arc((gx - 120 + k * 60, gy + 300, gx - 40 + k * 60, gy + 400), 20, 160, fill=D, width=12)
    for x, y in ((-200, 140), (210, 170), (180, 440)):
        d.line([(gx + x - 22, gy + y), (gx + x + 22, gy + y)], fill=(255, 230, 90), width=10)
        d.line([(gx + x, gy + y - 22), (gx + x, gy + y + 22)], fill=(255, 230, 90), width=10)

def draw_saturn(d, gx, gy):
    d.ellipse((gx - 140, gy + 150, gx + 140, gy + 430), fill=(250, 196, 90))
    d.arc((gx - 120, gy + 190, gx + 100, gy + 400), 200, 260, fill=(255, 226, 150), width=18)
    d.arc((gx - 260, gy + 250, gx + 260, gy + 340), 0, 180, fill=(250, 240, 220), width=26)
    d.arc((gx - 260, gy + 250, gx + 260, gy + 340), 200, 340, fill=(250, 240, 220), width=26)
    for x, y in ((-230, 130), (220, 150), (200, 450), (-210, 440)):
        d.line([(gx + x - 22, gy + y), (gx + x + 22, gy + y)], fill=(255, 255, 255), width=10)
        d.line([(gx + x, gy + y - 22), (gx + x, gy + y + 22)], fill=(255, 255, 255), width=10)

def draw_owl(d, gx, gy):
    B = (236, 210, 160); E = (255, 255, 255)
    d.ellipse((gx - 170, gy + 150, gx + 170, gy + 480), fill=B)
    d.polygon([(gx - 150, gy + 190), (gx - 130, gy + 90), (gx - 70, gy + 170)], fill=B)
    d.polygon([(gx + 150, gy + 190), (gx + 130, gy + 90), (gx + 70, gy + 170)], fill=B)
    for ox in (-75, 75):
        d.ellipse((gx + ox - 66, gy + 190, gx + ox + 66, gy + 322), fill=E)
        d.ellipse((gx + ox - 30, gy + 226, gx + ox + 30, gy + 286), fill=(40, 30, 20))
    d.polygon([(gx - 26, gy + 320), (gx + 26, gy + 320), (gx, gy + 370)], fill=(240, 150, 40))
    for k in range(3):
        d.arc((gx - 90 + k * 60, gy + 390, gx - 30 + k * 60, gy + 440), 20, 160, fill=(190, 150, 100), width=10)

def draw_bigheart(d, gx, gy):
    C = (250, 250, 250)
    d.ellipse((gx - 190, gy + 140, gx + 10, gy + 340), fill=C)
    d.ellipse((gx - 10, gy + 140, gx + 190, gy + 340), fill=C)
    d.polygon([(gx - 180, gy + 280), (gx + 180, gy + 280), (gx, gy + 480)], fill=C)
    d.line([(gx - 150, gy + 300), (gx - 60, gy + 300), (gx - 30, gy + 230), (gx + 10, gy + 370), (gx + 50, gy + 280), (gx + 150, gy + 280)],
           fill=(176, 30, 52), width=18, joint="curve")

def draw_pyramid(d, gx, gy):
    d.polygon([(gx, gy + 110), (gx + 250, gy + 460), (gx - 250, gy + 460)], fill=(244, 222, 160))
    d.polygon([(gx, gy + 110), (gx + 250, gy + 460), (gx + 40, gy + 460)], fill=(214, 186, 120))
    for k in range(1, 5):
        y = gy + 110 + k * 70; hw = 250 * (y - gy - 110) / 350
        d.line([(gx - hw, y), (gx + hw, y)], fill=(180, 150, 90), width=6)
    d.ellipse((gx + 140, gy + 80, gx + 220, gy + 160), fill=(255, 210, 80))

def draw_whale(d, gx, gy):
    C = (150, 210, 240)
    d.ellipse((gx - 200, gy + 230, gx + 140, gy + 430), fill=C)
    d.polygon([(gx + 110, gy + 330), (gx + 250, gy + 230), (gx + 230, gy + 330), (gx + 260, gy + 420)], fill=C)
    d.chord((gx - 190, gy + 300, gx + 130, gy + 440), 0, 180, fill=(235, 245, 250))
    d.ellipse((gx - 120, gy + 290, gx - 90, gy + 320), fill=(20, 40, 60))
    for ox in (-40, 0, 40):
        d.line([(gx - 70, gy + 220), (gx - 70 + ox, gy + 140)], fill=(200, 235, 255), width=14)

def draw_glove(d, gx, gy):
    R = (214, 40, 46); D = (160, 24, 30)
    d.rounded_rectangle((gx - 150, gy + 140, gx + 130, gy + 400), radius=110, fill=R)
    d.ellipse((gx - 230, gy + 230, gx - 90, gy + 370), fill=R)
    d.rounded_rectangle((gx - 120, gy + 380, gx + 110, gy + 480), radius=20, fill=(250, 250, 250))
    d.line([(gx - 120, gy + 420), (gx + 110, gy + 420)], fill=(200, 200, 200), width=8)
    d.arc((gx - 120, gy + 170, gx + 90, gy + 360), 200, 300, fill=(240, 110, 110), width=16)
    d.arc((gx - 200, gy + 250, gx - 60, gy + 380), 120, 240, fill=D, width=10)

def draw_basketball(d, gx, gy):
    O = (238, 120, 34); L = (40, 24, 10)
    d.ellipse((gx - 190, gy + 110, gx + 190, gy + 490), fill=O)
    d.line([(gx - 190, gy + 300), (gx + 190, gy + 300)], fill=L, width=12)
    d.line([(gx, gy + 110), (gx, gy + 490)], fill=L, width=12)
    d.arc((gx - 300, gy + 140, gx - 60, gy + 460), -50, 50, fill=L, width=12)
    d.arc((gx + 60, gy + 140, gx + 300, gy + 460), 130, 230, fill=L, width=12)

def draw_soccer(d, gx, gy):
    d.ellipse((gx - 190, gy + 110, gx + 190, gy + 490), fill=(250, 250, 250))
    def pent(cx, cy, r):
        return [(cx + r * math.cos(-math.pi / 2 + k * 2 * math.pi / 5), cy + r * math.sin(-math.pi / 2 + k * 2 * math.pi / 5)) for k in range(5)]
    d.polygon(pent(gx, gy + 300, 62), fill=(30, 30, 36))
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        cx, cy = gx + 150 * math.cos(a), gy + 300 + 150 * math.sin(a)
        d.polygon(pent(cx, cy, 48), fill=(30, 30, 36))
        d.line([(gx + 62 * math.cos(a), gy + 300 + 62 * math.sin(a)), (gx + 102 * math.cos(a), gy + 300 + 102 * math.sin(a))], fill=(60, 60, 66), width=8)

def draw_sunmoon(d, gx, gy):
    d.pieslice((gx - 180, gy + 120, gx + 180, gy + 480), 90, 270, fill=(255, 214, 70))
    d.pieslice((gx - 180, gy + 120, gx + 180, gy + 480), 270, 90, fill=(40, 50, 110))
    d.ellipse((gx + 10, gy + 180, gx + 150, gy + 420), fill=(232, 120, 84))
    d.pieslice((gx - 180, gy + 120, gx + 180, gy + 480), 270, 90, fill=None, outline=(40, 50, 110), width=1)
    for k in range(8):
        a = math.pi / 2 + k * math.pi / 7
        d.line([(gx + 200 * math.cos(a), gy + 300 + 200 * math.sin(a)), (gx + 250 * math.cos(a), gy + 300 + 250 * math.sin(a))], fill=(255, 214, 70), width=14)
    d.ellipse((gx + 60, gy + 220, gx + 90, gy + 250), fill=(255, 255, 255))

def draw_dollar(d, gx, gy):
    G = (240, 200, 70)
    d.ellipse((gx - 190, gy + 110, gx + 190, gy + 490), fill=G)
    d.ellipse((gx - 160, gy + 140, gx + 160, gy + 460), outline=(200, 160, 40), width=10)
    d.arc((gx - 90, gy + 180, gx + 90, gy + 310), 60, 300, fill=(28, 84, 56), width=26)
    d.arc((gx - 90, gy + 290, gx + 90, gy + 420), 240, 480, fill=(28, 84, 56), width=26)
    d.line([(gx, gy + 150), (gx, gy + 450)], fill=(28, 84, 56), width=20)

def draw_leaf(d, gx, gy):
    C = (60, 120, 50)
    d.polygon([(gx, gy + 110), (gx + 170, gy + 260), (gx + 120, gy + 420), (gx, gy + 460), (gx - 120, gy + 420), (gx - 170, gy + 260)], fill=C)
    d.line([(gx, gy + 150), (gx, gy + 500)], fill=(230, 240, 210), width=12)
    for k in range(4):
        y = gy + 220 + k * 60
        d.line([(gx, y + 40), (gx - 90 + k * 12, y)], fill=(230, 240, 210), width=8)
        d.line([(gx, y + 40), (gx + 90 - k * 12, y)], fill=(230, 240, 210), width=8)

def draw_popcorn(d, gx, gy):
    for k, (ox, oy) in enumerate(((-120, 170), (-40, 130), (50, 140), (130, 180), (-80, 210), (20, 200), (100, 230))):
        d.ellipse((gx + ox - 60, gy + oy - 55, gx + ox + 60, gy + oy + 55), fill=(255, 240, 190))
    d.polygon([(gx - 190, gy + 230), (gx + 190, gy + 230), (gx + 150, gy + 490), (gx - 150, gy + 490)], fill=(250, 250, 250))
    for k in range(4):
        x0 = gx - 190 + k * 95 + 24
        d.polygon([(x0, gy + 230), (x0 + 45, gy + 230), (x0 + 38 - k * 4, gy + 490), (x0 + 6 - k * 2, gy + 490)], fill=(214, 40, 46))

def make_body():
    BW, BH = W * S, H * S
    img = Image.new("RGBA", (BW, BH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = HX * S
    # neck
    d.rounded_rectangle((cx - 150, 1300, cx + 150, 1700), radius=70, fill=SKIN)
    d.ellipse((cx - 160, 1290, cx + 160, 1480), fill=SKIN_D)  # chin shadow
    # sweater mask
    m = Image.new("L", (BW, BH), 0)
    md = ImageDraw.Draw(m)
    md.ellipse((-260, 1590, BW + 260, 4300), fill=255)
    sw = Image.new("RGBA", (BW, BH), SWEATER + (255,))
    sd = ImageDraw.Draw(sw)
    for k in range(-8, 9):
        x = cx + k * 150
        pts = [(x + 22 * math.sin(y / 45), y) for y in range(1500, BH, 20)]
        sd.line(pts, fill=SWEATER_D, width=16)
        pts = [(x + 75 + 18 * math.sin(y / 45 + 1.5), y) for y in range(1500, BH, 20)]
        sd.line(pts, fill=SWEATER_L, width=10)
    # side shading
    shade = Image.new("L", (BW, BH), 0)
    sa = np.zeros((BH, BW), np.float32)
    xs = np.abs(np.arange(BW) - cx) / (BW / 2)
    sa[:] = np.clip((xs - 0.45) * 220, 0, 110)[None, :]
    shade = Image.fromarray(sa.astype(np.uint8))
    sw.paste(SHADE, (0, 0), shade)
    if STYLE == "green_gnome":
        draw_gnome(ImageDraw.Draw(sw), cx - 40, 1830)
    elif STYLE == "navy_moon":
        draw_moon(sw, cx - 40, 1830)
    elif STYLE == "black_glove":
        draw_glove(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "celtic_ball":
        draw_basketball(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "purple_soccer":
        draw_soccer(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "dusk_sunmoon":
        draw_sunmoon(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "green_dollar":
        draw_dollar(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "sage_leaf":
        draw_leaf(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "red_popcorn":
        draw_popcorn(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "indigo_saturn":
        draw_saturn(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "brown_owl":
        draw_owl(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "crimson_heart":
        draw_bigheart(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "khaki_pyramid":
        draw_pyramid(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "deepsea_whale":
        draw_whale(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "hotpink_brain":
        draw_brain(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "forest_paw":
        draw_paw(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "sky_umbrella":
        draw_umbrella(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "purple_pill":
        _cap = draw_pill(None, 0, 0); sw.alpha_composite(_cap, (int(cx - 40 - 260), 1700 + 40))
    elif STYLE == "mint_shield":
        draw_shield(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "maroon_soda":
        draw_soda(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "black_chip":
        draw_chip(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "teal_ballot":
        draw_ballot(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "olive_star":
        draw_star(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "sunset_thermo":
        draw_thermo(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "steel_dome":
        draw_dome(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "graphite_crash":
        draw_crashchart(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "forest_code":
        draw_codetag(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "plum_scissors":
        draw_scissors(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "aqua_hola":
        draw_hihola(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "coral_chat":
        draw_chatbubble(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "cobalt_play":
        draw_playbtn(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "peach_camera":
        draw_camera(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "violet_pixel":
        draw_slime(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "kelly_hotdog":
        draw_hotdog(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "midnight_film":
        draw_reel(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "slate_folder":
        draw_folder(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "skyblue_bats":
        draw_bats(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "lime_headphones":
        draw_headphones(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "lavender_clock":
        draw_clock(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "space_rocket":
        draw_rocket(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "xmas_tree":
        draw_xtree(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "olive_phone":
        draw_phone(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "white_controller":
        draw_controller(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "pink_palm":
        draw_palm(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "tan_piggy":
        draw_piggy(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "royal_baseball":
        draw_baseball(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "black_coin":
        draw_coin(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "burgundy_bulb":
        draw_bulb(ImageDraw.Draw(sw), cx - 40, 1700)
    elif STYLE == "mustard_robot":
        draw_robot(ImageDraw.Draw(sw), cx - 40, 1830)
    elif STYLE == "mint_bag":
        draw_bag(ImageDraw.Draw(sw), cx - 40, 1830)
    elif STYLE == "gray_globe":
        draw_globe(sw, cx - 40, 1830)
    elif STYLE == "charcoal_crystal":
        draw_crystal(sw, cx - 40, 1830)
    elif STYLE == "red_bolt":
        draw_bolt(ImageDraw.Draw(sw), cx - 40, 1830)
    elif STYLE == "teal_turtle":
        draw_turtle(ImageDraw.Draw(sw), cx - 60, 1830)
    elif STYLE == "purple_cookie":
        draw_cookie(sw, cx - 40, 1830)
    elif STYLE == "orange_frog":
        draw_frog(ImageDraw.Draw(sw), cx - 40, 1830)
    img.paste(sw, (0, 0), m)
    d = ImageDraw.Draw(img)
    # collar: tee + ribbed sweater collar
    d.ellipse((cx - 250, 1590, cx + 250, 1790), fill=SWEATER_D)
    for k in range(-12, 13):
        a = math.pi * (0.5 + k / 26)
        d.line([(cx + 250 * math.cos(a) * 0.95, 1690 + 100 * math.sin(a) * 0.95),
                (cx + 200 * math.cos(a), 1690 + 70 * math.sin(a))], fill=SWEATER, width=6)
    d.ellipse((cx - 200, 1610, cx + 200, 1760), fill=TEE)
    d.ellipse((cx - 160, 1600, cx + 160, 1720), fill=SKIN_D)
    d.rounded_rectangle((cx - 150, 1500, cx + 150, 1690), radius=50, fill=SKIN)
    return img.resize((W, H), Image.LANCZOS)

def make_mic():
    BW, BH = W * S, H * S
    img = Image.new("RGBA", (BW, BH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line([(BW + 40, 500), (1980, 1150), (1760, 1640)], fill=(20, 20, 24), width=44, joint="curve")
    d.line([(BW + 40, 500), (1980, 1150), (1760, 1640)], fill=(60, 60, 68), width=14, joint="curve")
    mic = Image.new("RGBA", (360, 640), (0, 0, 0, 0))
    md = ImageDraw.Draw(mic)
    md.rounded_rectangle((60, 40, 300, 600), radius=120, fill=(34, 34, 40), outline=(80, 80, 90), width=8)
    for y in range(90, 330, 22):
        md.line([(90, y), (270, y)], fill=(70, 70, 80), width=6)
    md.rectangle((60, 340, 300, 380), fill=(60, 60, 70))
    md.ellipse((20, 300, 340, 420), outline=(25, 25, 28), width=16)
    mic = mic.resize((468, 832), Image.LANCZOS).rotate(32, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(mic, (1640 - mic.width // 2, 1780 - mic.height // 2))
    return img.resize((W, H), Image.LANCZOS)

# ---------- head (2x canvas, drawn per frame) ----------
HW, HH = 1000, 1240
WOOZY = int(__import__('os').environ.get('WOOZY_LINE', '-1'))
SLEEPY = [int(x) for x in __import__('os').environ.get('SLEEPY_LINES', '').split(',') if x.strip()]
SERIOUS = [int(x) for x in __import__('os').environ.get('SERIOUS_LINES', '').split(',') if x.strip()]
HSC = 1.14
CX, CY = 500, 660

def head(t, fi, li, local, talking):
    img = Image.new("RGBA", (HW, HH), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    o = env[fi] if talking else 0.0
    # back hair
    d.ellipse((CX - 390, CY - 470, CX + 390, CY + 120), fill=HAIR_D)
    for k, (dx, dy, r) in enumerate([(-370, -180, 80), (370, -180, 80), (-385, -60, 70), (385, -60, 70), (-350, 40, 60), (350, 40, 60)]):
        d.ellipse((CX + dx - r, CY + dy - r, CX + dx + r, CY + dy + r), fill=HAIR)
    # ears
    for s in (-1, 1):
        ex = CX + s * 330
        d.ellipse((ex - 58, CY - 60, ex + 58, CY + 110), fill=SKIN)
        d.ellipse((ex - 30, CY - 30, ex + 30, CY + 80), fill=SKIN_D)
    # face
    d.ellipse((CX - 330, CY - 420, CX + 330, CY + 400), fill=SKIN)
    d.ellipse((CX - 300, CY + 40, CX + 300, CY + 430), fill=SKIN)
    # cheek warmth
    blush = Image.new("RGBA", (HW, HH), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    for s in (-1, 1):
        bd.ellipse((CX + s * 200 - 80, CY + 80, CX + s * 200 + 80, CY + 170), fill=(230, 110, 100, 70))
    img.alpha_composite(blush.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    # fringe under cap
    for dx, ln in [(-230, 120), (-140, 150), (-40, 130), (70, 160), (170, 140), (250, 110)]:
        x = CX + dx
        d.polygon([(x - 55, CY - 330), (x + 55, CY - 330), (x + 10 + dx * 0.15, CY - 330 + ln)], fill=HAIR)
        d.line([(x - 10, CY - 320), (x + 6 + dx * 0.12, CY - 340 + ln)], fill=HAIR_L, width=8)
    # side tufts out of cap
    for s in (-1, 1):
        for k in range(3):
            x, y = CX + s * (330 + k * 12), CY - 290 + k * 70
            d.ellipse((x - 55, y - 40, x + 55, y + 40), fill=HAIR)
    # cap dome (backward)
    d.chord((CX - 375, CY - 620, CX + 375, CY - 40), 180, 360, fill=CAP)
    d.arc((CX - 375, CY - 620, CX + 375, CY - 40), 180, 360, fill=CAP_L, width=10)
    for a in (-0.5, 0, 0.5):
        d.arc((CX - 375 * abs(a) - 30, CY - 610, CX + 375 * abs(a) + 30, CY - 50), 200 if a < 0 else (270 - 1 if a == 0 else 290), 250 if a < 0 else (270 + 1 if a == 0 else 340), fill=CAP_L, width=6)
    d.line([(CX, CY - 615), (CX, CY - 330)], fill=CAP_L, width=6)
    d.ellipse((CX - 22, CY - 640, CX + 22, CY - 600), fill=CAP_L)
    # strap opening (backward cap) showing hair
    d.chord((CX - 85, CY - 430, CX + 85, CY - 250), 180, 360, fill=HAIR)
    d.rectangle((CX - 95, CY - 345, CX + 95, CY - 325), fill=(20, 21, 24))
    d.rectangle((CX - 20, CY - 350, CX + 20, CY - 320), fill=(150, 150, 160))
    d.line([(CX - 375, CY - 330), (CX + 375, CY - 330)], fill=(18, 19, 22), width=14)

    # eyes
    blink = (t % 3.7) < 0.11 or abs(t - 11.3) < 0.06
    glance = 0.0
    if 7.0 < t < 7.8 or 19.4 < t < 20.1: glance = -22
    for s in (-1, 1):
        ex, ey = CX + s * 140, CY - 70
        d.ellipse((ex - 72, ey - 80, ex + 72, ey + 74), fill=(255, 255, 255))
        ix, iy = ex + glance + s * 3, ey + 6
        d.ellipse((ix - 50, iy - 50, ix + 50, iy + 50), fill=(120, 72, 36))
        d.ellipse((ix - 36, iy - 36, ix + 36, iy + 36), fill=(150, 96, 50))
        d.ellipse((ix - 24, iy - 24, ix + 24, iy + 24), fill=(20, 12, 8))
        d.ellipse((ix - 30, iy - 34, ix - 8, iy - 12), fill=(255, 255, 255))
        d.ellipse((ix + 12, iy + 14, ix + 22, iy + 24), fill=(255, 255, 255))
        lid = 1.0 if blink else (0.5 if li == WOOZY else (0.55 if li in SLEEPY else 0.27))
        top = ey - 80
        bot = top + 154 * lid
        d.chord((ex - 80, top - (bot - top) - 6, ex + 80, bot), 0, 180, fill=SKIN)
        d.arc((ex - 76, ey - 84, ex + 76, ey + 74), 195, 345, fill=LINE, width=12) if not blink else \
            d.line([(ex - 74, bot), (ex + 74, bot)], fill=LINE, width=12)
    # brows
    q = 0.0
    if 1 <= li <= 5:
        q = ease(local / 0.25) * (1 - ease((local - 1.1) / 0.4))  # raised during the myth question
    raise_ = 18 + 30 * q + 14 * slow[fi]
    for s in (-1, 1):
        bx, by = CX + s * 140, CY - 190 - raise_
        tilt = -s * 10 * q
        d.polygon([(bx - s * 95, by + 22 + tilt), (bx - s * 30, by - 10), (bx + s * 85, by + 6 - tilt),
                   (bx + s * 90, by + 30 - tilt), (bx - s * 30, by + 22), (bx - s * 95, by + 44 + tilt)], fill=HAIR_D)
    # nose
    d.arc((CX - 60, CY + 40, CX + 60, CY + 150), 20, 160, fill=SKIN_D, width=12)
    d.ellipse((CX - 26, CY + 60, CX + 26, CY + 120), fill=SKIN_L)
    # mustache (sparse)
    must = Image.new("RGBA", (HW, HH), (0, 0, 0, 0))
    mdd = ImageDraw.Draw(must)
    mdd.chord((CX - 95, CY + 178, CX + 95, CY + 222), 180, 360, fill=HAIR + (110,))
    img.alpha_composite(must)
    d = ImageDraw.Draw(img)
    # mouth
    mx, my = CX, CY + 245
    if o > 0.05:
        w_, h_ = 70 + 26 * o, 14 + 70 * o
        d.ellipse((mx - w_, my - h_ * 0.35, mx + w_, my + h_), fill=(90, 26, 30))
        d.chord((mx - w_ + 10, my - h_ * 0.35, mx + w_ - 10, my + h_ * 0.5), 180, 360, fill=(250, 248, 240))
        if o > 0.3:
            d.ellipse((mx - w_ * 0.55, my + h_ * 0.4, mx + w_ * 0.55, my + h_ * 1.0), fill=(220, 110, 110))
        d.ellipse((mx - w_, my - h_ * 0.35, mx + w_, my + h_), outline=LINE, width=8)
    else:
        if li in SERIOUS:
            d.line([(mx - 60, my + 12), (mx + 60, my + 12)], fill=LINE, width=12)
        else:
            d.arc((mx - 90, my - 60, mx + 90, my + 40), 25, 155, fill=LINE, width=12)
    if li == WOOZY:
        sy = CY - 260 + (local * 70) % 120
        sx = CX + 285
        d.polygon([(sx, sy - 46), (sx - 26, sy + 8), (sx + 26, sy + 8)], fill=(150, 210, 255))
        d.ellipse((sx - 26, sy - 16, sx + 26, sy + 34), fill=(150, 210, 255))
    # goatee
    d.polygon([(CX - 60, CY + 330), (CX + 60, CY + 330), (CX + 40, CY + 410), (CX, CY + 432), (CX - 40, CY + 410)], fill=HAIR)
    d.line([(CX, CY + 340), (CX, CY + 420)], fill=HAIR_L, width=6)
    return img.resize((int(HW / S * HSC), int(HH / S * HSC)), Image.LANCZOS)

BG = make_bg()
BODY = make_body()
MIC = make_mic()

def line_info(t):
    li = 0
    for i, s in enumerate(starts):
        if t >= s - 0.3: li = i
    return li, t - starts[li], starts[li] <= t <= ends[li] + 0.05

def frame(fi):
    t = fi / FPS
    li, local, talking = line_info(t)
    img = BG.copy()
    breathe = math.sin(t * 1.3) * 3
    img.alpha_composite(BODY, (0, int(breathe)))
    hd = head(t, fi, li, local, talking)
    tilt = math.sin(t * 0.55) * 2.5 + (slow[fi] - 0.3) * 2.0 * math.sin(t * 2.1)
    if li == WOOZY:
        tilt += ease(local / 0.5) * (1 - ease((t - ends[li] - 0.2) / 0.5)) * math.sin(t * 2.3) * 5
    hd = hd.rotate(tilt, resample=Image.BICUBIC, center=(hd.width / 2, hd.height * 0.85))
    dy = math.sin(t * 1.7) * 4 - env[fi] * 6 + breathe
    dx = math.sin(t * 0.4) * 6
    wz = 0.0
    if li == WOOZY:
        wz = ease(local / 0.5) * (1 - ease((t - ends[li] - 0.2) / 0.5))
        dx += wz * math.sin(t * 3.1) * 16
    img.alpha_composite(hd, (int(HX - hd.width / 2 + dx), int(HY - CY / S * HSC + dy)))
    img.alpha_composite(MIC)
    if wz > 0:
        tint = Image.new("RGBA", (W, H), (70, 210, 90, int(255 * 0.2 * wz * (0.8 + 0.2 * math.sin(t * 3)))))
        img.alpha_composite(tint)
    return img.convert("RGB")

if len(sys.argv) > 4:
    for ts in sys.argv[4].split(","):
        frame(int(float(ts) * FPS)).save(f"p2d_{ts}.png")
    sys.exit()

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", OUT],
                       stdin=subprocess.PIPE)
for i in range(N):
    enc.stdin.write(frame(i).tobytes())
enc.stdin.close(); enc.wait()
print("done", enc.returncode)
