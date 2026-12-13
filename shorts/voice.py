"""Narration: synthesize each line with Piper TTS and write timings.json."""
import json, os, sys, wave, subprocess
from piper import PiperVoice
from piper.config import SynthesisConfig

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
VOICE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "assets", "voice", "en_US-ryan-high.onnx")
script = json.load(open(os.path.join(HERE, "script.json")))
voice = PiperVoice.load(VOICE)
cfg = SynthesisConfig(length_scale=0.92)
GAP = 0.18                      # silence between lines (s)
t, lines = 0.0, []
parts = []
for i, ln in enumerate(script["lines"]):
    fn = os.path.join(B, f"line{i}.wav")
    with wave.open(fn, "wb") as w:
        voice.synthesize_wav(ln["text"], w, syn_config=cfg)
    with wave.open(fn) as w:
        dur = w.getnframes() / w.getframerate()
    lines.append({**ln, "start": round(t, 3), "dur": round(dur, 3)})
    parts.append(fn)
    t += dur + GAP
# concat with gaps
lst = os.path.join(B, "concat.txt")
sil = os.path.join(B, "gap.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono", "-t", str(GAP), sil], check=True)
with open(lst, "w") as f:
    for p in parts: f.write(f"file '{p}'\nfile '{sil}'\n")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, os.path.join(B, "narration.wav")], check=True)
json.dump({"total": round(t, 3), "lines": lines}, open(os.path.join(B, "timings.json"), "w"), indent=1)
print(json.dumps(lines, indent=1), "total", t)
