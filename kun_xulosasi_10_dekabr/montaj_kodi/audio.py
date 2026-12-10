"""Original synthesized news bed + SFX, voice cleanup and final mix."""
import subprocess, numpy as np, wave
from edl import END, WHOOSH, HOOK_CUTS

R = "/tmp/claude-0/s/833341996307/scratchpad"
SR = 48000
N = int(END * SR)
rng = np.random.default_rng(7)

def wav(path, x):
    x = np.clip(x, -1, 1); y = (x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(y.shape[1] if y.ndim == 2 else 1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())

def lp(x, a):  # one-pole lowpass
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)

try:
    import scipy  # noqa
except ImportError:
    subprocess.run(["pip", "install", "-q", "scipy"], check=True)

t = np.arange(N) / SR
BPM = 100; beat = 60 / BPM; bar = 4 * beat
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G
roots = [45, 41, 48, 43]

music = np.zeros(N)
# pad
for bi in range(int(END / bar) + 1):
    s0 = int(bi * bar * SR); s1 = min(N, int((bi + 1) * bar * SR) + SR // 4)
    if s0 >= N: break
    tt = np.arange(s1 - s0) / SR
    env = np.minimum(1, tt / 0.4) * np.exp(-tt * 0.25)
    ch = prog[bi % 4]; seg = np.zeros(s1 - s0)
    for m in ch:
        for det in (-0.08, 0.08):
            f = hz(m + det)
            seg += sum(np.sin(2 * np.pi * f * k * tt) / k for k in range(1, 6))
    music[s0:s1] += 0.05 * seg * env
music = lp(music, 0.93)
# bass pulse on 8ths
bass = np.zeros(N)
for i in range(int(END / (beat / 2))):
    s0 = int(i * beat / 2 * SR); L = int(0.28 * SR)
    if s0 + L > N: break
    tt = np.arange(L) / SR
    r = roots[int(i * beat / 2 / bar) % 4]
    bass[s0:s0 + L] += np.sin(2 * np.pi * hz(r - 12) * tt) * np.exp(-tt * 9) * (1.0 if i % 2 == 0 else 0.6)
music += 0.22 * bass
# ticks on 16ths
ticks = np.zeros(N); noise = rng.standard_normal(int(0.03 * SR))
hp = noise - lp(noise, 0.6)
for i in range(int(END / (beat / 4))):
    s0 = int(i * beat / 4 * SR); L = len(hp)
    if s0 + L > N: break
    ticks[s0:s0 + L] += hp * np.exp(-np.arange(L) / SR * 120) * (1.0 if i % 4 == 0 else 0.45)
music += 0.05 * ticks
# kick in hook and summary
def kick(at, g=1.0):
    s0 = int(at * SR); L = int(0.35 * SR)
    if s0 + L > N: return
    tt = np.arange(L) / SR
    f = 50 + 90 * np.exp(-tt * 30)
    music[s0:s0 + L] += g * 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 8)
for i in range(int(13.9 / beat)): kick(i * beat, 0.8)
for i in range(int(316.9 / beat), int(333.6 / beat)): kick(i * beat, 0.5)

# arrangement gain: louder in hook/intro and outro, bed elsewhere
g = np.full(N, 0.32)
def ramp(a, b, v0, v1):
    i0, i1 = int(a * SR), int(b * SR); g[i0:i1] = np.linspace(v0, v1, i1 - i0)
g[: int(13.9 * SR)] = 0.75; ramp(13.9, 19.3, 0.75, 0.32)
g[int(333.6 * SR):] = 0.8; ramp(333.0, 333.6, 0.32, 0.8)
fade = np.ones(N); fade[: int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR)); fade[-int(2.0 * SR):] = np.linspace(1, 0, int(2.0 * SR))
music *= g * fade
music /= np.max(np.abs(music)) / 0.6 + 1e-9

# SFX
sfx = np.zeros(N)
def whoosh(at, g=0.35, L=0.7):
    s0 = int((at - L * 0.6) * SR); n = int(L * SR)
    if s0 < 0: s0 = 0
    x = rng.standard_normal(n); tt = np.arange(n) / n
    a = 0.97 - 0.5 * np.sin(np.pi * tt)  # sweeping lowpass
    y = np.zeros(n); acc = 0.0
    for i in range(n): acc = a[i] * acc + (1 - a[i]) * x[i]; y[i] = acc
    y *= np.sin(np.pi * tt) ** 2
    sfx[s0:s0 + n] += g * y / (np.max(np.abs(y)) + 1e-9)
def impact(at, g=0.6):
    s0 = int(at * SR); L = int(1.2 * SR); tt = np.arange(L) / SR
    f = 40 + 120 * np.exp(-tt * 12)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.5)
    nz = rng.standard_normal(L) * np.exp(-tt * 25) * 0.4
    sfx[s0:s0 + L] += g * (y + nz)
impact(0.05, 0.7); impact(13.9, 0.55)
for w in WHOOSH: whoosh(w, 0.3)
for c in HOOK_CUTS: whoosh(c, 0.22, 0.45)

bed = music + sfx
wav(f"{R}/bed.wav", np.stack([bed, bed], 1) * 0.9)

# voice cleanup
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{R}/voice.mp3", "-af",
    "highpass=f=75,afftdn=nf=-28,equalizer=f=220:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1:g=2.5,"
    "acompressor=threshold=-22dB:ratio=3:attack=5:release=150:makeup=3,alimiter=limit=0.95",
    "-ar", str(SR), "-ac", "2", f"{R}/voice_proc.wav"], check=True)
# mix: duck bed under voice, then loudness normalise for YouTube
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{R}/voice_proc.wav", "-i", f"{R}/bed.wav", "-filter_complex",
    "[0:a]apad=whole_dur=%.2f,asplit[v][sc];[1:a]volume=0.55[b];"
    "[b][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[bd];"
    "[v][bd]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]" % END,
    "-map", "[out]", "-ar", str(SR), "-t", "%.2f" % END, f"{R}/mix.wav"], check=True)
print("audio ok")
