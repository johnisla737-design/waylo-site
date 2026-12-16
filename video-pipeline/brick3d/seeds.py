"""Build one photo-set seed per scene: scene + extended baseplate + brick backdrop walls.
Usage: seeds.py <episode.json> <out.jsonl>"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import voxel
PAL = {(92, 196, 96): (0, 133, 43), (78, 176, 84): (0, 133, 43), (246, 186, 50): (250, 200, 10), (250, 210, 70): (250, 200, 10),
       (247, 147, 26): (242, 112, 20), (230, 72, 72): (201, 26, 9), (220, 50, 50): (201, 26, 9), (40, 170, 90): (0, 133, 43),
       (238, 238, 244): (244, 244, 244), (70, 140, 240): (0, 85, 191), (44, 44, 62): (27, 42, 52), (150, 150, 168): (160, 165, 169),
       (90, 220, 230): (85, 165, 175), (160, 110, 230): (129, 0, 123), (240, 120, 170): (228, 120, 172), (220, 222, 236): (220, 220, 220),
       (210, 212, 224): (205, 205, 205), (190, 196, 212): (160, 165, 169), (244, 140, 60): (242, 112, 20)}

EP = json.load(open(sys.argv[1]))
out = open(sys.argv[2], "w")
BLUE, YEL, TAN = (0, 85, 191), (250, 200, 10), (228, 205, 158)
for i, l in enumerate(EP["lines"]):
    sc = voxel.Scene(l["scene"])
    v = {}
    for k, c in sc.static.items(): v[k] = PAL.get(tuple(c), tuple(c))
    for k, c in sc.dyn(1.0).items(): v[k] = PAL.get(tuple(c), tuple(c))
    xs = [k[0] for k in v]; ys = [k[1] for k in v]; zs = [k[2] for k in v]
    x0, x1, y0, y1 = min(xs) - 3, max(xs) + 3, min(ys) - 3, max(ys) + 3
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            v.setdefault((x, y, 0), (0, 133, 43))
    top = max(zs) + 4
    for z in range(1, top):
        col = YEL if z in (top - 3, top - 2) else (BLUE if z >= top - 1 or z < top - 3 else TAN)
        for x in range(x0, x1 + 1):
            v.setdefault((x, y0, z), col)
        for y in range(y0, y1 + 1):
            v.setdefault((x0, y, z), col)
    cam = {"cx": (min(xs) + max(xs)) / 2, "cz": (min(ys) + max(ys)) / 2,
           "span": max(max(xs) - min(xs), max(ys) - min(ys)) / 2, "height": 0.4 + max(zs) * 1.2, "orbit": 0}
    out.write(json.dumps({"i": i, "vox": [[x, y, z, *c, 0] for (x, y, z), c in v.items()], "cam": cam}) + "\n")
out.close(); print("ok", len(EP["lines"]))
