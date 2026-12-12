"""One command per episode: make_episode.py <episode.json>
episode.json: {name, sweater, voice?, speed?, sleepy_lines?, woozy_line?, breathe_line?, sources,
               lines: [{say, show, chip, pills, color(accent|warn|red)}]}"""
import json, math, os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
cfg_path = os.path.abspath(sys.argv[1])
cfg = json.load(open(cfg_path))
work = os.path.join(HERE, "ep_" + cfg["name"])
os.makedirs(work, exist_ok=True)
SR, LEAD, GAP = 48000, 0.5, 0.6

def run(cmd, env=None):
    subprocess.run(cmd, check=True, env={**os.environ, **(env or {})})

json.dump([l["say"] for l in cfg["lines"]], open(f"{work}/lines.json", "w"))
run([sys.executable, f"{HERE}/tts_local.py", f"{work}/lines.json", f"{work}/vo", cfg.get("voice", "am_puck"), str(cfg.get("speed", 1.0))])

def rd(p):
    with wave.open(p) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

clips = [rd(f"{work}/vo/t{i}.wav") for i in range(len(cfg["lines"]))]
end = LEAD + sum(len(c) for c in clips) / SR + GAP * (len(clips) - 1)
DUR = math.ceil(end + 1.4)
audio = np.zeros(int(SR * DUR), np.float32)
starts, ends, t = [], [], LEAD
for c in clips:
    s = int(t * SR); audio[s:s + len(c)] += c
    starts.append(t); ends.append(t + len(c) / SR); t += len(c) / SR + GAP
with wave.open(f"{work}/voice_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump({"starts": starts, "ends": ends}, open(f"{work}/timing.json", "w"))
run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{work}/voice_raw.wav", "-af", "loudnorm=I=-14:TP=-1.5",
     "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", f"{work}/voice.wav"])
print("duration", DUR, "speech ends", round(ends[-1], 2), flush=True)

env = {"DUR": str(DUR), "SWEATER_STYLE": cfg["sweater"],
       "SLEEPY_LINES": ",".join(str(x) for x in cfg.get("sleepy_lines", [])),
       "WOOZY_LINE": str(cfg.get("woozy_line", -1)), "EPISODE": cfg_path,
       "SERIOUS_LINES": ",".join(str(x) for x in cfg.get("serious_lines", []))}
run([sys.executable, f"{HERE}/render_2d.py", f"{work}/voice.wav", f"{work}/timing.json", f"{work}/a2d.mp4"], env)
out = os.path.join(HERE, cfg["name"] + ".mp4")
comp = {"whiteboard": "compose_whiteboard.py", "voxel": "compose_voxel.py", "brick": "compose_brick.py"}.get(cfg.get("layout"), "compose_episode.py")
run([sys.executable, f"{HERE}/{comp}", f"{work}/a2d.mp4", f"{work}/voice.wav", f"{work}/timing.json", out], env)
print("wrote", out)
