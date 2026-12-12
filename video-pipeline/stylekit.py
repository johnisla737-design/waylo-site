"""Shared plumbing for the one-off animation styles.
Voice (cached TTS), timing, host render (cached), single-track audio, frame encode/preview.
Audio rule: while the host is talking, the voice is the ONLY sound. One optional end sound
is placed after the last line has finished."""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SR = 1080, 1920, 30, 48000
LEAD, GAP = 0.5, 0.45
FD = os.path.join(HERE, "fonts_dl")
TAU = 2 * math.pi
_fc = {}
def font(name, size):
    k = (name, size)
    if k not in _fc:
        p = name if name.startswith("/") else os.path.join(FD, name)
        if name.startswith("Inter"): p = f"/usr/share/fonts/opentype/inter/{name}"
        f = ImageFont.truetype(p, size)
        if "[" in name:
            try: f.set_variation_by_axes([700])
            except Exception: pass
        _fc[k] = f
    return _fc[k]

def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def back(x):
    x = min(1, max(0, x)); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def text_c(d, xy, s, f, fill, anchor="mm", **kw): d.text(xy, s, font=f, fill=fill, anchor=anchor, **kw)

class Ctx:
    def __init__(self, cfg_path, tail=2.2):
        self.cfg = cfg = json.load(open(cfg_path)); self.cfg_path = os.path.abspath(cfg_path)
        self.work = work = os.path.join(HERE, "ep_" + cfg["name"]); os.makedirs(work, exist_ok=True)
        lines = cfg["lines"]; voice, speed = cfg.get("voice", "am_puck"), cfg.get("speed", 1.08)
        key = json.dumps([lines, voice, speed])
        if not (os.path.exists(f"{work}/key.json") and open(f"{work}/key.json").read() == key):
            json.dump(lines, open(f"{work}/lines.json", "w"))
            subprocess.run([sys.executable, f"{HERE}/tts_local.py", f"{work}/lines.json", f"{work}/vo", voice, str(speed)],
                           check=True, stdout=subprocess.DEVNULL)
            open(f"{work}/key.json", "w").write(key)
        clips = [self._rd(f"{work}/vo/t{i}.wav") for i in range(len(lines))]
        self.starts, self.ends, t = [], [], LEAD
        for c in clips:
            self.starts.append(t); self.ends.append(t + len(c) / SR); t += len(c) / SR + GAP
        self.DUR = math.ceil(self.ends[-1] + tail)
        self.N = self.DUR * FPS
        v = np.zeros(SR * self.DUR, np.float32)
        for c, s in zip(clips, self.starts): v[int(s * SR): int(s * SR) + len(c)] += c
        self.voice = v
        self._wr(f"{work}/voice.wav", v)
        json.dump({"starts": self.starts, "ends": self.ends}, open(f"{work}/timing.json", "w"))
        hkey = json.dumps([key, cfg["host"], self.DUR])
        if not (os.path.exists(f"{work}/a2d.mp4") and os.path.exists(f"{work}/a2d.key") and open(f"{work}/a2d.key").read() == hkey):
            subprocess.run([sys.executable, f"{HERE}/render_2d.py", f"{work}/voice.wav", f"{work}/timing.json", f"{work}/a2d.mp4"],
                           check=True, stdout=subprocess.DEVNULL,
                           env={**os.environ, "DUR": str(self.DUR), "SWEATER_STYLE": cfg["host"], "EPISODE": self.cfg_path})
            open(f"{work}/a2d.key", "w").write(hkey)
        self._dec = None; self._last = bytes(1080 * 1400 * 3)

    @staticmethod
    def _rd(p):
        with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    @staticmethod
    def _wr(p, a):
        with wave.open(p, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())

    def line_at(self, t):
        """(index of the line being spoken or last spoken, progress 0..1 within it, seconds since it started)"""
        i = 0
        for k, s in enumerate(self.starts):
            if t >= s - 0.15: i = k
        s, e = self.starts[i], self.ends[i]
        return i, min(1, max(0, (t - s) / max(0.01, e - s))), t - s

    def host(self, fi, preview=False):
        if preview:
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{fi / FPS:.3f}", "-i", f"{self.work}/a2d.mp4", "-frames:v", "1",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        else:
            if self._dec is None:
                self._dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", f"{self.work}/a2d.mp4", "-f", "rawvideo",
                                              "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
            raw = self._dec.stdout.read(1080 * 1400 * 3)
        if len(raw) < 1080 * 1400 * 3: raw = self._last
        self._last = raw
        return Image.frombytes("RGB", (1080, 1400), raw)

    def run(self, frame_fn, end_sound=None, end_at=None):
        """frame_fn(fi, t, host_img) -> PIL RGB 1080x1920. end_sound: np array placed after speech."""
        cfg = self.cfg
        mix = self.voice.copy()
        if end_sound is not None:
            t0 = max(end_at or 0, self.ends[-1] + 0.2)
            j = int(t0 * SR); mix[j: j + len(end_sound)] += end_sound[: max(0, len(mix) - j)]
        # hard guarantee: nothing but voice while a line is being spoken
        for s, e in zip(self.starts, self.ends):
            a, b = int((s - 0.05) * SR), int((e + 0.1) * SR)
            mix[max(0, a): b] = self.voice[max(0, a): b]
        self._wr(f"{self.work}/mix.wav", mix)
        prev = sys.argv[2] if len(sys.argv) > 2 else None
        if prev:
            for ts in prev.split(","):
                fi = min(self.N - 1, int(float(ts) * FPS))
                frame_fn(fi, fi / FPS, self.host(fi, True)).save(f"{self.work}/sp_{ts}.png")
            return
        out = os.path.join(HERE, cfg["name"] + ".mp4")
        enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                                "-i", "-", "-i", f"{self.work}/mix.wav", "-t", str(self.DUR), "-af", "loudnorm=I=-14:TP=-1.5",
                                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k",
                                "-ar", "48000", "-ac", "2", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for fi in range(self.N):
            enc.stdin.write(frame_fn(fi, fi / FPS, self.host(fi)).tobytes())
        enc.stdin.close(); enc.wait()
        if self._dec: self._dec.kill()
        print("wrote", out, self.DUR, flush=True)

# ---- small synth helpers for the single end sound ----
def tone(f, dur, decay=6, kind="sine"):
    tt = np.arange(int(dur * SR)) / SR
    if kind == "square": s = np.sign(np.sin(TAU * f * tt)) * 0.4
    elif kind == "bell": s = np.sin(TAU * f * tt) + 0.4 * np.sin(TAU * 2.76 * f * tt) * np.exp(-tt * 6)
    else: s = np.sin(TAU * f * tt)
    return (s * np.exp(-tt * decay)).astype(np.float32)
def chord(freqs, step, dur, kind="sine", gain=0.18, decay=4):
    out = np.zeros(int((step * len(freqs) + dur) * SR), np.float32)
    for k, f in enumerate(freqs):
        s = tone(f, dur, decay, kind); j = int(k * step * SR); out[j: j + len(s)] += s * gain
    return out

def round_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m
def circle_mask(d):
    m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255); return m
def glow(layer, r=14, k=1.0):
    g = layer.filter(ImageFilter.GaussianBlur(r))
    if k != 1.0:
        a = np.asarray(g).astype(np.float32); a[..., 3] = np.clip(a[..., 3] * k, 0, 255); g = Image.fromarray(a.astype(np.uint8))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0)); out.alpha_composite(g); out.alpha_composite(layer); return out
