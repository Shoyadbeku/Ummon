"""Generate original ambient score + whoosh/impact SFX, then mix with the cleaned narration.
usage: python3 sound.py voice_clean.wav events.json out_mix.wav
events.json: {"duration": sec, "whoosh": [t...], "impact": [t...], "music_sections": [[start,end,intensity],...]}
"""
import json, sys, subprocess, numpy as np
def movavg(x, k):
    c = np.cumsum(np.concatenate([[0.0], x])); y = (c[k:] - c[:-k]) / k
    pad = len(x) - len(y); return np.concatenate([np.full(pad // 2, y[0]), y, np.full(pad - pad // 2, y[-1])])
SR = 48000
voice_p, ev_p, out_p = sys.argv[1:4]
ev = json.load(open(ev_p)); D = ev["duration"]; N = int(D * SR) + SR
rng = np.random.default_rng(7)
t = np.arange(N) / SR

def note(f): return 440 * 2 ** ((f - 69) / 12)
# Chord progression (A minor, cinematic): Am - F - C - G / Dm - Am - E
prog = [[57,64,69,72],[53,60,65,69],[48,55,64,67],[55,62,67,71],[50,57,65,69],[57,64,69,72],[52,59,64,68]]
bar = 8.0  # seconds per chord
music = np.zeros(N)
for i in range(int(D / bar) + 2):
    ch = prog[i % len(prog)]; s0 = int(i * bar * SR); L = int((bar + 3) * SR)
    seg_t = np.arange(L) / SR
    env = np.minimum(1, seg_t / 2.5) * np.exp(-np.maximum(0, seg_t - bar) / 1.2)
    seg = np.zeros(L)
    for k, m in enumerate(ch):
        f = note(m - 12 if k == 0 else m)
        det = 1 + 0.0015 * np.sin(2 * np.pi * 0.13 * seg_t + k)
        seg += (0.6 * np.sin(2 * np.pi * f * det * seg_t) + 0.25 * np.sin(2 * np.pi * 2 * f * seg_t) * 0.5) / len(ch)
    seg += 0.5 * np.sin(2 * np.pi * note(ch[0] - 24) * seg_t)  # low drone
    if s0 >= N: break
    e = min(N, s0 + L); music[s0:e] += (seg * env)[: e - s0]
# slow tremolo + gentle noise air
music *= 0.85 + 0.15 * np.sin(2 * np.pi * 0.07 * t)
air = movavg(rng.standard_normal(N), 400) * 0.6
music += air * 0.15
# intensity automation per section
inten = np.full(N, 0.7)
for a, b, v in ev.get("music_sections", []):
    inten[int(a * SR):int(b * SR)] = v
k = SR // 2; inten = movavg(inten, k)
music *= inten
fade = np.minimum(1, t / 3) * np.minimum(1, np.maximum(0, (D - t)) / 4)
music *= fade
music /= np.max(np.abs(music)) + 1e-9

sfx = np.zeros(N)
def add(sig, at):
    s = int(at * SR); e = min(N, s + len(sig))
    if 0 <= s < N: sfx[s:e] += sig[: e - s]
L = int(0.7 * SR); wt = np.arange(L) / SR
whoosh_env = np.sin(np.pi * wt / 0.7) ** 2
for at in ev.get("whoosh", []):
    n = rng.standard_normal(L)
    # sweep: progressively less smoothing -> brighter towards the middle
    out = np.zeros(L); acc = 0.0
    alpha = 0.02 + 0.25 * whoosh_env
    for i in range(L): acc += alpha[i] * (n[i] - acc); out[i] = acc
    add(out * whoosh_env * 0.9, at - 0.35)
L2 = int(2.5 * SR); it = np.arange(L2) / SR
for at in ev.get("impact", []):
    f = 55 * np.exp(-it * 1.5) + 30
    hit = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-it * 2.2)
    hit += np.convolve(rng.standard_normal(L2), np.ones(30) / 30, mode="same") * np.exp(-it * 9) * 0.5
    add(hit * 0.9, at)

def wav(x, p):
    x = np.clip(x, -1, 1); (x * 32767).astype(np.int16).tofile(p + ".raw")
wav(music * 0.5, "/tmp/yulduz_work/music"); wav(sfx * 0.5, "/tmp/yulduz_work/sfx")
# Mix with ffmpeg: music ducked under voice via sidechain compression
cmd = ["ffmpeg", "-y", "-loglevel", "error",
  "-i", voice_p,
  "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/yulduz_work/music.raw",
  "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "/tmp/yulduz_work/sfx.raw",
  "-filter_complex",
  f"[0:a]aresample=48000,apad=whole_dur={D},asplit=2[v][sc];"
  "[1:a]aecho=0.8:0.7:60|120:0.3|0.2,lowpass=f=6000,volume=-21dB[m];"
  "[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[md];"
  "[2:a]volume=-17dB,lowpass=f=9000[s];"
  "[v][md][s]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=11[out]",
  "-map", "[out]", "-ar", "48000", "-ac", "2", out_p]
subprocess.run(cmd, check=True); print("mixed", out_p)
