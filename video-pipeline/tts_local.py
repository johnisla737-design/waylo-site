"""Local Kokoro TTS. Usage: tts_local.py <lines.json> <outdir> [voice] [speed]
Writes t{i}.wav (48k mono s16, silence-trimmed) per line and prints durations."""
import json, os, subprocess, sys
import soundfile as sf
from kokoro_onnx import Kokoro

here = os.path.dirname(os.path.abspath(__file__))
lines = json.load(open(sys.argv[1]))
out = sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else "am_puck"
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
os.makedirs(out, exist_ok=True)
k = Kokoro(f"{here}/kokoro/kokoro-v1.0.onnx", f"{here}/kokoro/voices-v1.0.bin")
import re as _re
# spelled-out acronyms that the phonemizer misreads ("A" -> the article "uh")
TEXT_FIX = [(r"\bG T A\b", "GTA"), (r"\bA I\b", "AI"), (r"\bm R N A\b", "mRNA")]
# names the phonemizer gets wrong -> hand-written IPA
IPA_FIX = {"Lucia": "luːsˈiːə", "Leonida": "lˌiːoʊnˈiːdə", "Griselda": "ɡɹɪsˈɛldə", "financier": "fˌɪnənsˈɪɹ", "Epstein": "ˈɛpstiːn", "Micklewhite": "mˈɪkəlwˌaɪt", "Ollama": "oʊlˈɑːmə", "Kokoro": "kˈoʊkɔːɹˌoʊ", "Dify": "dˈɪfi", "Upscayl": "ˈʌpskeɪl", "chaiNNer": "tʃˈeɪnɚ", "Aider": "ˈeɪdɚ", "Kdenlive": "kˌeɪdˈɛnlaɪv", "LibreTranslate": "lˈiːbɹə tɹænzlˈeɪt", "Eisenkot": "ˈaɪzənkˌɔːt", "Knesset": "knˈɛsɛt", "Netanyahu": "nˌɛtənjˈɑːhuː", "Huang": "hwˈɑːŋ", "Nvidia": "ɛnvˈɪdiə", "Nidal": "nɪdˈɑːl", "Hasan": "hɑːsˈɑːn", "Nino": "nˈiːnjoʊ", "Likud": "lɪkˈuːd", "Berkshire": "bˈɜːkʃɚ", "Copernicus": "koʊpˈɜːnɪkəs", "Annenberg": "ˈænənbɜːɡ", "Newhall": "nˈuːhɔːl", "Skibidi": "skˈɪbɪdi", "skibidi": "skˈɪbɪdi", "Fanum": "fˈænəm", "rizz": "ɹˈɪz", "Rizz": "ɹˈɪz", "Wembanyama": "wˌɛmbənjˈɑːmə", "Wemby": "wˈɛmbi", "Mbappé": "ɛmbɑːpˈeɪ", "Thune": "θˈuːn", "IMAX": "ˈaɪmæks", "Gyokeres": "jˈœkɛɹɛʃ", "Warsh": "wˈɔːɹʃ", "Tatum": "tˈeɪɾəm"}

def to_phonemes(text):
    for pat, rep in TEXT_FIX:
        text = _re.sub(pat, rep, text)
    parts = _re.split(r"\b(" + "|".join(IPA_FIX) + r")\b", text)
    out = []
    for part in parts:
        if part in IPA_FIX:
            out.append(IPA_FIX[part])
        elif part.strip():
            out.append(k.tokenizer.phonemize(part, "en-us"))
    return " ".join(x.strip() for x in out if x.strip())

for i, text in enumerate(lines):
    ph = to_phonemes(text)
    print("   ipa:", ph, flush=True)
    samples, sr = k.create(ph, voice=voice, speed=speed, lang="en-us", is_phonemes=True)
    raw = f"{out}/raw{i}.wav"
    sf.write(raw, samples, sr)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", raw, "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                    "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", f"{out}/t{i}.wav"], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{out}/t{i}.wav"]))
    print(i, round(d, 2), text, flush=True)
