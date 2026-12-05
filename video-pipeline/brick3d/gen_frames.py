"""Build the per-frame brick states for an episode and write unique states as jsonl for render.js.
Usage: gen_frames.py <episode.json> <timing.json> <dur> <out.jsonl> <map.json>"""
import json, sys, os, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import voxel

EPF, TIM, DUR, OUT, MAP = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4], sys.argv[5]
EP = json.load(open(EPF)); tm = json.load(open(TIM)); starts, ends = tm["starts"], tm["ends"]
FPS = 15
PAL = {(92, 196, 96): (0, 133, 43), (78, 176, 84): (0, 133, 43), (246, 186, 50): (250, 200, 10), (250, 210, 70): (250, 200, 10),
       (247, 147, 26): (242, 112, 20), (230, 72, 72): (201, 26, 9), (220, 50, 50): (201, 26, 9), (40, 170, 90): (0, 133, 43),
       (238, 238, 244): (244, 244, 244), (70, 140, 240): (0, 85, 191), (44, 44, 62): (27, 42, 52), (150, 150, 168): (160, 165, 169),
       (90, 220, 230): (85, 165, 175), (160, 110, 230): (129, 0, 123), (240, 120, 170): (228, 120, 172), (220, 222, 236): (220, 220, 220),
       (210, 212, 224): (205, 205, 205), (190, 196, 212): (160, 165, 169), (244, 140, 60): (242, 112, 20)}

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def line_at(t):
    idx = 0
    for i, s in enumerate(starts):
        if t >= s - 0.25: idx = i
    return idx

scenes = [voxel.Scene(l["scene"]) for l in EP["lines"]]
cams = []
for sc in scenes:
    v = dict(sc.static); v.update(sc.dyn(1.0))
    xs = [k[0] for k in v]; ys = [k[1] for k in v]; zs = [k[2] for k in v]
    cams.append({"cx": (max(xs) + min(xs)) / 2, "cz": (max(ys) + min(ys)) / 2,
                 "span": max(max(xs) - min(xs), max(ys) - min(ys)) / 2, "height": 0.4 + max(zs) * 1.2, "orbit": 0})

uniq, fmap, out = {}, [], open(OUT, "w")
N = int(DUR * FPS)
for fi in range(N):
    t = fi / FPS
    li = line_at(t); s, e = starts[li], ends[li]; local = t - s
    prog = ease(max(0.0, local + 0.2) / max(1.0, (e - s) * 0.55))
    sc = scenes[li]
    built = prog * sc.n * 1.15
    vox = []
    for k, c in sc.static.items():
        r = sc.build.get(k)
        if r is None:
            r = 0
        f = built - r
        if f <= 0: continue
        drop = round((1 - ease(min(1.0, f / 6))) * 2.5, 2)
        c2 = PAL.get(tuple(c), tuple(c))
        vox.append([k[0], k[1], k[2], *c2, drop])
    if prog >= 0.85:
        for k, c in sc.dyn(t).items():
            c2 = PAL.get(tuple(c), tuple(c))
            vox.append([k[0], k[1], k[2], *c2, 0])
    cam = dict(cams[li]); cam["orbit"] = round(0.18 * (local / max(1.0, e - s + 0.5)) - 0.09, 3)
    key = hashlib.md5(json.dumps([vox, cam], sort_keys=True).encode()).hexdigest()
    if key not in uniq:
        uniq[key] = len(uniq)
        out.write(json.dumps({"i": uniq[key], "vox": vox, "cam": cam}) + "\n")
    fmap.append(uniq[key])
out.close()
json.dump({"fps": FPS, "map": fmap}, open(MAP, "w"))
print("frames", N, "unique", len(uniq))
