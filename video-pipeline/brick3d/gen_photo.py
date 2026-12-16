"""Photo-set version of gen_frames: build animation + backdrop walls + minifigures.
Usage: gen_photo.py <episode.json> <timing.json> <dur> <out.jsonl> <map.json> [only_line]"""
import json, sys, os, hashlib, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import voxel
from gen_frames_pal import PAL
EPF, TIM, DUR, OUT, MAP = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
ONLY = int(sys.argv[6]) if len(sys.argv) > 6 else None
EP = json.load(open(EPF)); tm = json.load(open(TIM)); starts, ends = tm["starts"], tm["ends"]
FPS = 15
BLUE, YEL, TAN, GREEN = (0, 85, 191), (250, 200, 10), (228, 205, 158), (0, 133, 43)
NAVY, BLACK, WHITE, BROWN, RED, DGRAY = 0x1b2a6b, 0x1b2a34, 0xf4f4f4, 0x583927, 0xc91a09, 0x6c6e68
# per scene minifig: pose, torso, legs, hair, side ('r' or 'l'), walks in?
FIG = {"btc_title": ("head", NAVY, BLACK, BROWN), "btc_drop": ("head", NAVY, BLACK, BROWN),
       "quantum": ("point", WHITE, DGRAY, 0xa0a5a9), "dominoes": ("run", NAVY, BLACK, 0x2b2b2b),
       "heart": ("wave", RED, BLACK, BROWN), "stocks": ("shrug", DGRAY, BLACK, 0xa05f35),
       "bonds": ("point", NAVY, DGRAY, 0x2b2b2b), "question": ("shrug", 0x0055bf, BLACK, BROWN)}

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def line_at(t):
    idx = 0
    for i, s in enumerate(starts):
        if t >= s - 0.25: idx = i
    return idx

scenes = [voxel.Scene(l["scene"]) for l in EP["lines"]]
info = []
for sc in scenes:
    v = dict(sc.static); v.update(sc.dyn(1.0))
    xs = [k[0] for k in v]; ys = [k[1] for k in v]; zs = [k[2] for k in v]
    x0, x1, y0, y1 = min(xs) - 7, max(xs) + 10, min(ys) - 3, max(ys) + 10
    top = max(zs) + 7
    set_ = {}
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            set_[(x, y, 0)] = GREEN
    for z in range(1, top):
        col = YEL if z in (top - 3, top - 2) else (BLUE if z >= top - 1 or z < top - 3 else TAN)
        for x in range(x0, x1 + 1): set_[(x, y0, z)] = col
        for y in range(y0, y1 + 1): set_[(x0, y, z)] = col
    cam = {"cx": (min(xs) + max(xs)) / 2 + 1, "cz": (min(ys) + max(ys)) / 2 + 1.5,
           "span": max(max(xs) - min(xs), max(ys) - min(ys)) / 2 + 1, "height": 0.4 + max(zs) * 1.2, "orbit": 0}
    info.append({"set": set_, "cam": cam, "fx": max(xs) + 2.5, "fz": max(ys) + 1.5, "x1": x1, "sc": sc.name if hasattr(sc, "name") else None})

uniq, fmap, out = {}, [], open(OUT, "w")
N = int(DUR * FPS)
for fi in range(N):
    t = fi / FPS
    li = line_at(t)
    if ONLY is not None and li != ONLY: continue
    s, e = starts[li], ends[li]; local = t - s
    prog = ease(max(0.0, local + 0.2) / max(1.0, (e - s) * 0.55))
    sc = scenes[li]; inf = info[li]
    built = prog * sc.n * 1.15
    vox = [[k[0], k[1], k[2], *c, 0] for k, c in inf["set"].items()]
    for k, c in sc.static.items():
        r = sc.build.get(k) or 0
        f = built - r
        if f <= 0: continue
        drop = round((1 - ease(min(1.0, f / 6))) * 2.5, 2)
        vox.append([k[0], k[1], k[2], *PAL.get(tuple(c), tuple(c)), drop])
    if prog >= 0.85 or EP['lines'][li]['scene'] == 'dominoes':
        for k, c in sc.dyn(max(0.0, local - 1.6)).items():
            vox.append([k[0], k[1], k[2], *PAL.get(tuple(c), tuple(c)), 0])
    cam = dict(inf["cam"]); cam["orbit"] = round(0.16 * (local / max(1.0, e - s + 0.5)) - 0.08, 3)
    pose, torso, legs, hair = FIG[EP["lines"][li]["scene"]]
    # walk in from the right for the first 1.4s, then strike the pose
    wk = ease((local + 0.1) / 1.4)
    tx, tz = inf["fx"], inf["fz"]
    sx = inf["x1"] + 3
    if pose == "run":   # runs across, away from toppling towers
        wk = min(1.0, max(0.0, (local - 0.3) / 3.2))
        x = inf["fx"] - 6 + 12 * wk; moving = 0 < wk < 1
        rot = math.pi / 2
    else:
        x = sx + (tx - sx) * wk; moving = wk < 0.98
        rot = -math.pi / 2 * (1 - ease(wk * 1.4 - 0.4)) + math.pi / 4 * ease(wk * 1.4 - 0.4)
    amt = ease((local - 1.3) / 0.5)
    fig = {"x": round(x, 3), "z": tz, "rot": round(rot, 3), "walk": round(local * 9, 2) if moving else 0, "moving": moving,
           "pose": pose, "amt": round(amt, 3), "t": round(local, 2), "torso": torso, "legs": legs, "hair": hair}
    cam["figs"] = [fig]
    key = hashlib.md5(json.dumps([vox, cam], sort_keys=True).encode()).hexdigest()
    if key not in uniq:
        uniq[key] = len(uniq)
        out.write(json.dumps({"i": uniq[key], "vox": vox, "cam": cam}) + "\n")
    fmap.append(uniq[key])
out.close()
json.dump({"fps": FPS, "map": fmap}, open(MAP, "w"))
print("frames", len(fmap), "unique", len(uniq))
