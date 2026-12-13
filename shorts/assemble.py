"""Assemble rendered frames + narration + sound effects + word-by-word subtitles into the final MP4."""
import argparse, json, math, os, subprocess, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--voice", action="store_true", help="mix in the narration")
ap.add_argument("--subs", action="store_true", help="burn in word-by-word captions")
ap.add_argument("--silent", action="store_true", help="no audio track at all")
args = ap.parse_args()

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
OUT = os.path.join(HERE, "output"); os.makedirs(OUT, exist_ok=True)
SR = 44100
T = json.load(open(os.path.join(B, "timings.json")))
F = json.load(open(os.path.join(B, "frames.json")))
dur = F["frames"] / F["fps"]


# ---------------------------------------------------------------- subtitles (ASS, one word at a time)
def ts(t):
    h, t = divmod(t, 3600); m, s = divmod(t, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


LEAD, TRAIL = 0.08, 0.12            # Piper leaves a little silence around each line
events = []
for ln in T["lines"]:
    words = ln["text"].split()
    wts = [len(w.strip(",.!?")) + 2 for w in words]
    span = ln["dur"] - LEAD - TRAIL
    t = ln["start"] + LEAD
    for w, k in zip(words, wts):
        d = span * k / sum(wts)
        events.append((t, t + d, w))
        t += d
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Word,Inter Black,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,2,40,40,560,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for a, b, w in events:
    ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},Word,,0,0,0,,{{\\fscx80\\fscy80\\t(0,70,\\fscx100\\fscy100)}}{w}")
open(os.path.join(B, "subs.ass"), "w").write("\n".join(ass))


# ---------------------------------------------------------------- sound effects (synthesised)
mix = np.zeros(int((dur + 0.5) * SR))
rng = np.random.default_rng(1)


def add(sig, at, gain):
    i = int(at * SR); sig = sig[: len(mix) - i]
    mix[i:i + len(sig)] += sig * gain


def whoosh(d=0.35):
    n = int(d * SR); x = rng.standard_normal(n)
    # crude band-pass sweep: moving-average low-pass with shrinking window, minus heavier low-pass
    env = np.sin(np.linspace(0, math.pi, n)) ** 2
    lp = np.convolve(x, np.ones(6) / 6, "same") - np.convolve(x, np.ones(60) / 60, "same")
    return lp * env


def ding(f=2100, d=0.9):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * math.pi * f * t) + .5 * np.sin(2 * math.pi * f * 1.5 * t) + .3 * np.sin(2 * math.pi * f * 2.01 * t)) * np.exp(-t * 6)


def boom(d=0.8):
    t = np.arange(int(d * SR)) / SR
    return np.sin(2 * math.pi * (70 - 30 * t) * t) * np.exp(-t * 5)


starts = [l["start"] for l in T["lines"]]
for s in starts[1:]:
    add(whoosh(), s - 0.15, 0.35)
shot = {l["shot"]: l["start"] for l in T["lines"]}
add(boom(), shot["thief_grab"], 0.6)
add(ding(), shot["thief_grab"] + 0.1, 0.12)
add(ding(2500), shot["guard_reveal"] + 1.9, 0.14)
add(boom(), T["total"] - 0.1, 0.5)
# soft suspense bed: low pulsing tones, quieter in the day part
t = np.arange(len(mix)) / SR
bed = (np.sin(2 * math.pi * 55 * t) + .6 * np.sin(2 * math.pi * 82.4 * t)) * (0.5 + 0.5 * np.sin(2 * math.pi * 1.6 * t)) ** 2
bed *= np.where(t > shot["thief_lasers"], 0.05, 0.02)
mix += bed
mix = np.clip(mix, -1, 1)
with wave.open(os.path.join(B, "sfx.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- mux
final = os.path.join(OUT, "test_short" + ("_silent" if args.silent else "") + ".mp4")
subs = os.path.join(B, "subs.ass").replace(":", r"\:")
vf = "[0:v]scale=1080:1920:flags=lanczos" + (f",subtitles='{subs}'" if args.subs else "") + "[v]"
inputs = ["-framerate", str(F["fps"]), "-i", os.path.join(B, "frames", "%04d.png")]
if args.silent:
    fc, maps = vf, ["-map", "[v]", "-an"]
else:
    inputs += ["-i", os.path.join(B, "sfx.wav")]
    if args.voice:
        inputs += ["-i", os.path.join(B, "narration.wav")]
        fc = vf + ";[2:a]aresample=44100,volume=1.6[n];[n][1:a]amix=inputs=2:normalize=0:duration=longest[a]"
    else:
        fc = vf + ";[1:a]anull[a]"
    maps = ["-map", "[v]", "-map", "[a]", "-c:a", "aac", "-b:a", "160k"]
cmd = ["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc, *maps, "-t", f"{dur:.3f}",
       "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", final]
subprocess.run(cmd, check=True)
print("wrote", final)
