"""Tostino Turbino: Italian brain-rot style chant with an original brick-built flying toaster.
Steps: tts (Italian) -> timing -> brick frames jsonl -> render.js -> compose with sunburst, captions, beat."""
import json, math, os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
W, H, SR, BFPS = 1080, 1920, 48000, 15
work = os.path.join(HERE, "ep_tostino"); os.makedirs(work, exist_ok=True)
LINES = [("Tostino Turbino!", "Tostino Turbino!"),
         ("Il tostapane volante che vola sopra Roma!", "The flying toaster that flies over Rome!"),
         ("Spara toast croccanti! Bam! Bam! Bam!", "He shoots crunchy toast! Bam! Bam! Bam!"),
         ("Con gli occhiali da sole e le scarpe da ginnastica!", "With sunglasses and sneakers!"),
         ("Lasciate un like e seguitemi per altro brainrot!", "Hit like and follow for more brain rot!"),
         ("Tostino Turbino non dorme mai!", "Tostino Turbino never sleeps!"),
         ("Tostino... Turbinooo!", "Tostino... Turbinooo!")]
stage = sys.argv[1]
if stage == "tts":
    from kokoro_onnx import Kokoro
    import soundfile as sf
    k = Kokoro(f"{HERE}/kokoro/kokoro-v1.0.onnx", f"{HERE}/kokoro/voices-v1.0.bin")
    os.makedirs(f"{work}/vo", exist_ok=True)
    for i, (it, en) in enumerate(LINES):
        ph = k.tokenizer.phonemize(it, "it")
        s, sr = k.create(ph, voice="im_nicola", speed=0.95, lang="it", is_phonemes=True)
        sf.write(f"{work}/vo/raw{i}.wav", s, sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{work}/vo/raw{i}.wav", "-af",
                        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,aecho=0.8:0.5:60:0.25",
                        "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", f"{work}/vo/t{i}.wav"], check=True)
    starts, ends, t = [], [], 0.6
    for i in range(len(LINES)):
        with wave.open(f"{work}/vo/t{i}.wav") as w: d = w.getnframes() / w.getframerate()
        starts.append(t); ends.append(t + d); t += d + 0.45
    json.dump({"starts": starts, "ends": ends, "dur": math.ceil(ends[-1] + 1.3)}, open(f"{work}/timing.json", "w"))
    print("dur", math.ceil(ends[-1] + 1.3))

if stage == "frames":
    tm = json.load(open(f"{work}/timing.json")); starts, ends, DUR = tm["starts"], tm["ends"], tm["dur"]
    LG, DG, BK, RD, WH, TN, DO, OR, YE, BL, GR = (160, 165, 169), (108, 110, 104), (27, 42, 52), (201, 26, 9), (244, 244, 244), (228, 205, 158), (169, 85, 0), (242, 112, 20), (250, 200, 10), (0, 85, 191), (0, 133, 43)
    def box(v, x0, x1, y0, y1, z0, z1, c):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1): v[(x, y, z)] = c
    body = {}
    box(body, 0, 9, 0, 5, 3, 10, LG)
    box(body, 0, 9, 0, 5, 3, 3, DG); box(body, 0, 9, 0, 5, 10, 10, DG)
    box(body, 2, 3, 1, 4, 10, 10, BK); box(body, 6, 7, 1, 4, 10, 10, BK)
    box(body, 1, 4, 5, 5, 7, 8, BK); box(body, 5, 8, 5, 5, 7, 8, BK); body[(2, 5, 8)] = WH; body[(6, 5, 8)] = WH
    box(body, 3, 6, 5, 5, 5, 5, RD); body[(2, 5, 6)] = RD; body[(7, 5, 6)] = RD
    box(body, 2, 3, 2, 3, 1, 2, BL); box(body, 6, 7, 2, 3, 1, 2, BL)
    box(body, 2, 3, 2, 5, 1, 1, RD); box(body, 6, 7, 2, 5, 1, 1, RD); body[(2, 5, 1)] = WH; body[(3, 5, 1)] = WH; body[(6, 5, 1)] = WH; body[(7, 5, 1)] = WH
    box(body, -2, -1, 2, 3, 4, 7, DG); box(body, 10, 11, 2, 3, 4, 7, DG)
    box(body, -1, -1, 2, 3, 6, 6, BK); box(body, 10, 10, 2, 3, 6, 6, BK)
    toast = [{}, {}]
    for j, x0 in enumerate((2, 6)):
        box(toast[j], x0, x0 + 1, 1, 4, 11, 12, TN); box(toast[j], x0, x0 + 1, 1, 4, 13, 13, DO)
    base = {}
    box(base, -10, 19, -8, 14, 0, 0, GR)
    bam = []
    s2, e2 = starts[2], ends[2]
    for k in range(3): bam.append(s2 + (e2 - s2) * (0.55 + 0.15 * k))
    out = open(f"{work}/frames.jsonl", "w"); fmap = []
    N = DUR * BFPS
    for fi in range(N):
        t = fi / BFPS
        hov = round(2.0 + 0.6 * math.sin(2 * math.pi * 1.1 * t), 2)
        vox = [[x, y, z, *c, 0] for (x, y, z), c in base.items()]
        for (x, y, z), c in body.items(): vox.append([x, y, z, *c, hov])
        for j in range(2):
            lift = 0.0
            for b in bam:
                if 0 <= t - b < 0.6: lift = max(lift, 10 * math.sin(math.pi * (t - b) / 0.6))
            if t > ends[-1] - 1.2: lift = max(lift, 1.5 + 1.5 * math.sin(t * 9 + j))
            for (x, y, z), c in toast[j].items(): vox.append([x, y, z, *c, round(hov + lift, 2)])
        fl = [OR, YE][int(t * 12) % 2]; fl2 = [YE, OR][int(t * 12) % 2]
        for xx in ((-2, -1), (10, 11)):
            for x in xx:
                for y in (2, 3):
                    vox.append([x, y, 3, *fl, hov]); vox.append([x, y, 2, *fl2, hov])
                    if int(t * 12) % 3: vox.append([x, y, 1, *OR, hov])
        sway = 0.22 * math.sin(2 * math.pi * t / 6)
        cam = {"cx": 4.5, "cz": 2.5, "span": 10, "height": 21, "orbit": round(math.pi / 4 + sway, 3), "figs": []}
        out.write(json.dumps({"i": fi, "vox": vox, "cam": cam}) + "\n"); fmap.append(fi)
    out.close(); json.dump({"fps": BFPS, "n": N, "bam": bam}, open(f"{work}/frames_meta.json", "w")); print("frames", N)
