"""
Final sound mix (FFmpeg):

  voice  : original narration, cleaned & mastered
           high-pass 70 Hz -> gentle FFT denoise -> low-mud cut / presence EQ
           -> de-esser -> 2-stage compression -> loudness normalise
  hook   : the strongest narration line, reused as a cold open (same audio, untouched words)
  music  : synthesized original score (synth_score.py), side-chain ducked under the voice
  sfx    : synthesized transitions / impacts
  master : -14 LUFS integrated, -1.0 dBTP, 48 kHz stereo

Usage: python mix.py timeline.json narration.mp3 work_dir out.wav
"""
import json
import subprocess
import sys

tl = json.load(open(sys.argv[1]))
src, work, out = sys.argv[2], sys.argv[3], sys.argv[4]
a = tl["audioPlan"]
dur = tl["duration"]
ns = tl["narrationStart"]

def run(args):
    print(" ".join(args[:6]), "...", flush=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)

# 1) clean the voice once
voice_chain = (
    "aresample=48000:resampler=soxr,"
    "highpass=f=70:poles=2,"
    "afftdn=nr=8:nf=-50:tn=1,"
    "equalizer=f=250:t=q:w=1.2:g=-2.0,"
    "equalizer=f=3200:t=q:w=1.0:g=2.0,"
    "equalizer=f=11000:t=h:w=1:g=1.0,"
    "deesser=i=0.35:m=0.5:f=0.5,"
    "acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=2,"
    "acompressor=threshold=-12dB:ratio=4:attack=2:release=60,"
    "loudnorm=I=-16:TP=-2:LRA=7,"
    "aresample=48000"
)
run(["-i", src, "-af", voice_chain, "-ac", "1", f"{work}/voice_clean.wav"])

# 2) voice bus, placed sample-exact with numpy (hook excerpt + full narration)
import wave
import numpy as np

SR = 48000
with wave.open(f"{work}/voice_clean.wav") as w:
    assert w.getframerate() == SR and w.getnchannels() == 1
    v = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
hs, he = a["hookClip"]
hook = v[int(hs * SR):int(he * SR)].copy()
fi, fo = int(0.03 * SR), int(0.15 * SR)
hook[:fi] *= np.linspace(0, 1, fi)
hook[-fo:] *= np.linspace(1, 0, fo)
# a touch of space on the cold-open line
d = int(0.06 * SR)
hook_wet = hook.copy()
hook_wet[d:] += 0.12 * hook[:-d]
bus = np.zeros(int(round(dur * SR)), dtype=np.float32)
h0 = int(round(a["hookAt"] * SR))
bus[h0:h0 + len(hook_wet)] += hook_wet
n0 = int(round(ns * SR))
seg = v[: max(0, len(bus) - n0)]
bus[n0:n0 + len(seg)] += seg
st = np.clip(np.stack([bus, bus], 1), -1, 1)
with wave.open(f"{work}/voice_bus.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())

# 3) duck music under voice, add sfx, master
run([
    "-i", f"{work}/voice_bus.wav", "-i", f"{work}/music.wav", "-i", f"{work}/sfx.wav",
    "-filter_complex",
    "[0]asplit=2[v][sc];"
    "[1]volume=0.48[m];"
    "[m][sc]sidechaincompress=threshold=0.05:ratio=3.5:attack=80:release=700:makeup=1:knee=4[md];"
    "[2]volume=0.55[s];"
    "[v][md][s]amix=inputs=3:normalize=0:duration=first[o]",
    "-map", "[o]", "-ar", "48000", "-ac", "2", f"{work}/premaster.wav",
])

# 4) two-pass, linear loudness normalisation (no pumping) + true-peak limiter
meas = subprocess.run(
    ["ffmpeg", "-hide_banner", "-i", f"{work}/premaster.wav", "-af",
     "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"],
    capture_output=True, text=True).stderr
m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
run(["-i", f"{work}/premaster.wav", "-af",
     f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
     f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
     "aresample=48000", "-ar", "48000", out])
print("mixed ->", out)
