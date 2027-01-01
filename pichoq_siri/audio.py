"""Synthesized music bed + SFX for "Pichoq siri". usage: python3 audio.py voice.wav mix_raw.wav"""
import numpy as np, subprocess, wave, sys

SR = 48000
DUR = 1052 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    v = np.frombuffer(raw, np.float32).copy()
    out = np.zeros(N, np.float32); out[:min(N, len(v))] = v[:N]; return out

def env(n, a=0.005, r=0.2, sus=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
    return e

def lp(x, k):  # one-pole low-pass, k in (0,1)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += k * (x[i] - acc); y[i] = acc
    return y

def lp_fast(x, cutoff):
    # FFT brick-ish low-pass (fast, fine for beds)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def hp_fast(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 - 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)

def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N and j > i: buf[i:j] += sig[: j - i] * gain

midi = lambda m: 440 * 2 ** ((m - 69) / 12)

def pluck(f, dur=0.35, bright=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((bright ** k) * np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) for k in range(6))
    return (s * env(n, 0.003, dur * 0.35)).astype(np.float32)
def brass(fs, dur):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for f in fs:
        ph = 2 * np.pi * f * t + 0.003 * np.sin(2 * np.pi * 5 * t)
        s += sum(np.sin((k + 1) * ph) / (k + 1) ** 1.3 for k in range(8))
    a = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.15).clip(0)
    return lp_fast((s * a).astype(np.float32), 1800) / len(fs)
def drum(kind):
    if kind == "kick":
        n = int(0.35 * SR); t = np.arange(n) / SR; f = 50 + 90 * np.exp(-t * 30)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32)
    n = int(0.18 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-t * 28) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 20) * 0.5
    return hp_fast(s.astype(np.float32), 300)

def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)
def thunk(f0=90, d=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f0 * t * (1 + 0.6 * np.exp(-t * 40))) * np.exp(-t * 14) + lp_fast(noise(d), 1200) * np.exp(-t * 30) * 0.5).astype(np.float32)
def rumble(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 160) * 3 * np.minimum(1, t / 0.15) * np.exp(-t / (d * 0.45))
    return s.astype(np.float32)
def crash(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k in range(14):
        tk = rng.uniform(0, d * 0.6); i = int(tk * SR); g = thunk(rng.uniform(60, 160), 0.35) * rng.uniform(0.3, 0.9)
        s[i:i + len(g)] += g[: n - i]
    s += lp_fast(noise(d), 2500) * np.exp(-t * 3) * 0.25
    return s
def cuckoo():
    out = []
    for f, d in [(740, 0.16), (587, 0.24)]:
        n = int(d * SR); t = np.arange(n) / SR
        out.append(np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.01) * np.exp(-t * 6)); out.append(np.zeros(int(0.06 * SR)))
    return np.concatenate(out).astype(np.float32)
def scrape(d=0.8):
    n = int(d * SR); t = np.arange(n) / SR
    s = noise(d) * (0.5 + 0.5 * np.sin(2 * np.pi * 13 * t)) * np.sin(np.pi * t / d)
    s = hp_fast(lp_fast(s, 5000), 1500)
    ring = np.sin(2 * np.pi * 1870 * t) * np.exp(-t * 3) * 0.2
    return (s * 0.6 + ring).astype(np.float32)
def ting():
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(2093, 4), (3136, 6), (4186, 8)]) * 0.3).astype(np.float32)
def sting():
    n = int(2.0 * SR); t = np.arange(n) / SR
    low = np.sin(2 * np.pi * 41 * t) * np.exp(-t * 1.5) * 1.2
    hit = lp_fast(noise(2.0), 900) * np.exp(-t * 6) * 0.8
    stab = brass([midi(45), midi(48), midi(51)], 1.4); s = low + hit; s[: len(stab)] += stab * 2.2 * np.exp(-np.arange(len(stab)) / SR * 2)
    return s.astype(np.float32)
def creak(d=0.6, f0=140):
    n = int(d * SR); t = np.arange(n) / SR
    rate = f0 * (1 + 0.35 * np.sin(2 * np.pi * 1.3 * t / d))
    ph = np.cumsum(rate) / SR; pulses = (np.mod(ph, 1) < 0.08).astype(np.float32)
    s = lp_fast(pulses * (0.6 + 0.4 * rng.random(n).astype(np.float32)), 2200) * np.sin(np.pi * t / d)
    return hp_fast(s, 200) * 2.5
def snap():
    d = 0.5; n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 800) * np.exp(-t * 18) * 1.4 + np.pad(thunk(120, 0.4), (0, n - int(0.4 * SR))) * 0.6).astype(np.float32)
def splash(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 4000) * (np.exp(-t * 4) * np.minimum(1, t / 0.01)) + lp_fast(noise(d), 400) * np.exp(-t * 7) * 1.5
    return s.astype(np.float32)
def whoosh(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 1500) * np.sin(np.pi * t / d) ** 2 * 0.6).astype(np.float32)
def snore(d=1.1):
    n = int(d * SR); t = np.arange(n) / SR
    buzz = (np.mod(np.cumsum(60 + 25 * np.sin(np.pi * t / d)) / SR, 1) < 0.3).astype(np.float32)
    return (lp_fast(buzz * 0.5 + noise(d) * 0.15, 700) * np.sin(np.pi * t / d) ** 2).astype(np.float32)
def leaves(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 6000), 2500) * (0.3 + 0.3 * np.sin(2 * np.pi * 0.7 * t) ** 2) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)).astype(np.float32)
def water(d):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 900) * 0.5 + hp_fast(lp_fast(noise(d), 3000), 1200) * 0.15 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t))).astype(np.float32)




F = lambda f: f / 30
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 25) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)).astype(np.float32)
def squeak(d=0.5, f0=500, f1=900):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 40 * np.sin(2 * np.pi * 9 * t)
    return (lp_fast(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 2500) * np.sin(np.pi * t / d) * 0.25).astype(np.float32)

def pad(t0, t1, fs, gain, cutoff=700):
    n = int((t1 - t0) * SR); td = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * td) for f in fs) * np.minimum(1, td / 0.3) * np.minimum(1, (n / SR - td) / 0.3); place(music, lp_fast(s.astype(np.float32), cutoff), t0, gain)
def tick(k): return (np.sin(2 * np.pi * (1900 if k % 2 else 2400) * np.arange(1800) / SR) * np.exp(-np.arange(1800) / 260)).astype(np.float32)
def laugh(d=1.4, f0=260):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32); m = int(0.14 * SR); tt = np.arange(m) / SR
    for k in range(int(d / 0.2)):
        i = int(k * 0.2 * SR + rng.uniform(0, 0.03) * SR)
        if i + m > n: break
        f = f0 * (1 - 0.15 * k / (d / 0.2)) * (1 + 0.1 * np.exp(-tt * 20)); s[i:i + m] += lp_fast((np.mod(np.cumsum(f) / SR, 1) < 0.35).astype(np.float32) + noise(0.14)[:m] * 0.3, 1600) * np.sin(np.pi * tt / 0.14) ** 2
    return s * np.exp(-t * 0.8)
def wobble(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 60 * np.sin(2 * np.pi * 5 * t); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.2) * 0.4).astype(np.float32)
def crunch():
    n = int(0.12 * SR); t = np.arange(n) / SR; return (hp_fast(noise(0.12), 900) * (np.mod(t * 70, 1) < 0.5) * np.exp(-t * 25)).astype(np.float32)
def bell(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; return (sum(np.sin(2 * np.pi * f * t) for f in (1800, 2650, 3900)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t))) * np.minimum(1, (d - t) / 0.3) * 0.15).astype(np.float32)
def steps(a, b, gap=5, g=0.22):
    for k, f in enumerate(range(a, b, gap)): place(sfx, thunk(200 + 40 * (k % 2), 0.1), F(f), g)

def dink(f0, d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; return ((np.sin(2*np.pi*f0*t) + 0.4*np.sin(4*np.pi*f0*t)) * np.exp(-t*9)).astype(np.float32)
def cheer(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 2600), 500) * (0.7 + 0.3*np.sin(2*np.pi*7*t)) * np.minimum(1, t/0.12) * np.minimum(1, (d-t)/0.7)).astype(np.float32)
def slide(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (f1/f0) ** (t/d); return (np.sin(2*np.pi*np.cumsum(f)/SR) * np.minimum(1, t/0.03) * np.minimum(1, (d-t)/0.08) * 0.4).astype(np.float32)
def clang(f0=620, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return (sum(a * np.sin(2*np.pi*f0*r*t) * np.exp(-t*k) for r, a, k in [(1, .6, 6), (2.76, .5, 8), (5.4, .35, 12), (8.9, .2, 18)]) + hp_fast(noise(d), 2500) * np.exp(-t*60) * 0.8).astype(np.float32)
def grind(d):
    n = int(d * SR); t = np.arange(n) / SR
    buzz = np.sign(np.sin(2*np.pi*np.cumsum(180 + 25*np.sin(2*np.pi*10*t)) / SR)).astype(np.float32)
    return ((hp_fast(lp_fast(noise(d), 7000), 2500) * 0.5 + lp_fast(buzz, 1400) * 0.25) * np.minimum(1, t/0.05) * np.minimum(1, (d-t)/0.08)).astype(np.float32)
def chopfx(): # knife on wood
    n = int(0.16 * SR); t = np.arange(n) / SR
    return (np.sin(2*np.pi*210*t*(1+0.5*np.exp(-t*60))) * np.exp(-t*32) + hp_fast(noise(0.16), 1500) * np.exp(-t*70) * 0.6).astype(np.float32)
def shing(d=0.7):
    n = int(d * SR); t = np.arange(n) / SR
    return ((np.sin(2*np.pi*3100*t) + 0.7*np.sin(2*np.pi*4630*t)) * np.exp(-t*6) * np.minimum(1, t/0.04) * 0.3 + hp_fast(noise(d), 4000) * np.exp(-t*9) * 0.25).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
# forge: minor and heavy; kitchen: light; doubt: sneaky; answer: bright
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    prog = [(50, [62, 65, 69]), (46, [58, 62, 65]), (53, [60, 65, 69]), (48, [60, 64, 67])][(b // 4) % 4]
    sneaky = 388 <= fr < 509 or 579 <= fr < 682; bright = fr >= 758; tr = -5 if sneaky else 0
    if 246 <= fr < 262: continue
    place(music, pluck(midi(prog[0] + tr - 12 + (0 if b % 2 == 0 else 7)), 0.4, 0.45), t, 0.36)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * (0.5 if sneaky else 1))
    for k in (0.0, 0.5) if sneaky else (0.0, 0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12 + tr), 0.16, 0.6), t + k * beat, 0.11 if not bright else 0.14)
    if fr >= 957: place(music, drum("snare"), t + beat / 2, 0.1)
SHOTS = [43, 96, 185, 218, 281, 338, 388, 454, 479, 509, 579, 632, 682, 734, 758, 829, 898, 957, 1023]
for f in SHOTS: place(sfx, whoosh(0.42), F(f) - 0.17, 0.45)
for f, g in ((0, 1.0), (14, 0.7), (28, 0.7)): place(sfx, clang(620 - f * 3), F(f), g * 0.75); place(sfx, thunk(80, 0.35), F(f), g)
place(sfx, rumble(1.5), 0, 0.3); place(sfx, shing(0.8), F(48), 0.5); place(sfx, ting(), F(70), 0.3)
place(sfx, whoosh(0.7), F(97), 0.8); place(sfx, shing(0.5), F(112), 0.35)
for i in range(20): place(sfx, grind(0.085), F(118 + i * 3.1), 0.28); place(sfx, dink(700 + 45 * i, 0.16), F(120 + i * 3.1), 0.12)
for f in (188, 196, 204): place(sfx, thunk(95, 0.25), F(f), 0.6)
place(sfx, slide(0.35, 700, 300), F(206), 0.22)
place(sfx, ting(), F(224), 0.35); place(sfx, slide(0.28, 350, 900), F(246), 0.35); place(sfx, pop(), F(255), 0.6)
place(sfx, shing(0.9), F(300), 0.35); place(sfx, shing(0.9), F(322), 0.3)
place(sfx, whoosh(0.25), F(347), 0.8); place(sfx, shing(0.4), F(351), 0.5); place(sfx, chopfx(), F(353), 1.0); place(sfx, splash(0.35), F(354), 0.35); place(sfx, ting(), F(368), 0.35)
place(sfx, wobble(0.9, 300, 380), F(402), 0.22)
for i in range(6): place(sfx, crunch(), F(414 + i * 3), 0.6)
place(sfx, snap(), F(433), 1.0); place(sfx, slide(0.6, 900, 250), F(435), 0.25)
for i in range(7): place(sfx, pop(), F(455 + i * 1.7), 0.5); place(sfx, squeak(0.1, 700 + 90 * (i % 3), 1000), F(457 + i * 3), 0.12)
place(sfx, laugh(1.0, 260), F(480), 0.5); place(sfx, laugh(1.0, 360), F(482), 0.35); place(sfx, laugh(0.9, 200), F(484), 0.35)
steps(511, 522, 3, 0.25)
for f in (531, 540, 556, 566): place(sfx, chopfx(), F(f), 0.9); place(sfx, squeak(0.12, 320, 200), F(f + 2), 0.3)
place(sfx, pop(), F(546), 0.7)
for f in range(596, 630, 6): place(sfx, whoosh(0.16), F(f), 0.45); place(sfx, squeak(0.1, 420, 300), F(f + 2), 0.16)
place(sfx, creak(0.7, 110), F(634), 0.5); place(sfx, slide(0.75, 200, 520), F(636), 0.25)
place(sfx, thunk(60, 0.5), F(659), 1.3); place(sfx, splash(0.4), F(659), 0.5); place(sfx, wobble(0.7, 900, 600), F(666), 0.15)
for i in range(9): place(sfx, dink(1047 * 2 ** ([0, 2, 4, 7, 9, 12, 14, 16, 19][i] / 12), 0.4), F(686 + i * 4.6), 0.2)
place(sfx, shing(0.4), F(745), 0.4); place(sfx, chopfx(), F(750), 1.0)
for i in range(3): place(sfx, pop(), F(759 + i * 3), 0.5); place(sfx, pop(), F(779 + i * 3), 0.5)
place(sfx, leaves(2.0), F(770), 0.5); place(sfx, slide(1.0, 300, 800), F(774), 0.12)
for f in (833, 843, 852, 861, 870, 878, 886): place(sfx, chopfx(), F(f), 0.85); place(sfx, thunk(240, 0.1), F(f + 7), 0.3)
for i, f in enumerate((902, 908, 913, 918, 924, 930, 936)): place(sfx, pop(), F(f), 0.3); place(sfx, dink(880 - 50 * i, 0.3), F(f + 8), 0.25); place(sfx, thunk(200, 0.12), F(f + 8), 0.4)
place(sfx, ting(), F(942), 0.3)
for i in range(24): place(sfx, chopfx(), F(958 + i * 2.7), 0.6)
place(sfx, whoosh(1.0), F(985), 0.5); place(sfx, slide(1.6, 300, 1100), F(965), 0.1)
place(sfx, cheer(1.0), F(1024), 0.5); place(sfx, ting(), F(1036), 0.5); place(sfx, brass([midi(53), midi(60), midi(65), midi(69)], 0.85), DUR - 0.9, 0.4)
voice = load_voice()
# the voice itself is only scaled by one constant gain (no compression, no clipping); the bed is ducked under it
k = int(0.05 * SR); rms = lambda x: np.sqrt(np.convolve(x.astype(np.float64) ** 2, np.ones(k) / k, "same").clip(0))
ve = rms(voice); lvl = np.sqrt(np.mean(voice[ve > ve.max() * 0.1] ** 2))
music *= 1 / np.sqrt(np.mean(music ** 2)); sfx = np.tanh(sfx * 1.2)
duck = 1 - 0.35 * np.clip(ve / lvl, 0, 1); duck = np.convolve(duck, np.ones(k) / k, "same")
bed = music * lvl * 10 ** (-17 / 20) * duck * 1.3
fx = sfx * lvl * 10 ** (-3 / 20) * duck; fe = rms(fx); cap = lvl * 10 ** (-10 / 20) # effects never sit closer than ~10 dB to the speech level
fx *= np.minimum(1, cap / np.maximum(fe, 1e-9))
bed = (bed + fx).astype(np.float32); fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
g = 0.93 / np.abs(voice + bed).max(); mix = (voice + bed) * g
act = ve > ve.max() * 0.1; print("voice/bed dB", round(20 * np.log10(np.sqrt(np.mean(voice[act] ** 2)) / np.sqrt(np.mean(bed[act] ** 2))), 1), "gain", round(float(g), 3), "peak", round(float(np.abs(mix).max()), 3))
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
