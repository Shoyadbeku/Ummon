"""Synthesized music bed + SFX for the "Qulf teshigi" short. The voice is laid in untouched (gain only)."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1075 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "../work/qulf_full.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 124
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])][(b // 4) % 4]
    if 504 <= fr < 536 or 828 <= fr < 850 or 990 <= fr < 1005: continue  # breaths before "Lekin", the burst and the oil
    sneaky = 386 <= fr < 504 or 630 <= fr < 836; tr = -5 if sneaky else 0; g = 0.6 if sneaky else 1
    place(music, pluck(midi(prog[0] + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.45), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.18) * g)
    for k in range(4): place(music, pluck(midi(prog[1][(b + k) % 3] + 12 + tr + (12 if k == 3 else 0)), 0.14, 0.55), t + k * beat / 4, 0.09 * g)
SHOTS = [31, 80, 133, 181, 217, 244, 287, 331, 386, 459, 504, 541, 577, 630, 681, 716, 799, 836, 874, 935, 969, 1007, 1051]
for f in SHOTS: place(sfx, whoosh(0.42), F(f) - 0.17, 0.45)
def drill(d, f0=95, f1=130):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 6 * np.sin(2 * np.pi * 23 * t); s = lp_fast((np.mod(np.cumsum(f) / SR, 1) * 2 - 1).astype(np.float32), 1800) + hp_fast(noise(d), 2500) * 0.35
    return (s * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.08) * 0.5).astype(np.float32)
def shower(d, lo=1200, hi=6500):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), hi), lo) * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.15)).astype(np.float32)
def drip(f0=900): return slide(0.09, f0, f0 * 1.9)
def wind(d):
    n = int(d * SR); t = np.arange(n) / SR; return (lp_fast(hp_fast(noise(d), 250), 750) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * t)) * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2) * 1.4).astype(np.float32)
def glug(f0): return slide(0.13, f0, f0 * 1.5)
# factory: drill hook, water test, hammer, drilling
place(sfx, drill(1.0), 0, 0.42); place(sfx, ting(), 0, 0.3); place(sfx, cheer(0.8), F(3), 0.18)
place(sfx, shower(1.6), F(31), 0.34)
for i in range(9): place(sfx, drip(700 + (i * 137) % 600), F(35 + i * 5), 0.16)
place(sfx, whoosh(0.4), F(95), 0.9); place(sfx, thunk(95, 0.5), F(104), 1.3); place(sfx, dink(520, 1.1), F(104), 0.6); place(sfx, dink(1370, 0.9), F(104), 0.35); place(sfx, crash(0.6), F(106), 0.25); place(sfx, wobble(0.7, 420, 300), F(112), 0.3)
place(sfx, drill(1.3, 40, 120), F(143), 0.26); place(sfx, drill(0.42, 120, 165), F(184), 0.5); place(sfx, pop(), F(197), 0.9); place(sfx, ting(), F(198), 0.5)
# laughter
place(sfx, laugh(0.8, 230), F(219), 0.5); place(sfx, laugh(0.8, 330), F(224), 0.35)
place(sfx, laugh(1.2, 210), F(246), 0.45); place(sfx, laugh(1.2, 370), F(251), 0.35); place(sfx, laugh(1.0, 480), F(258), 0.22)
# gate in rain and snow, rattling lock
place(sfx, shower(1.5, 900, 5000), F(287), 0.34); place(sfx, wind(1.85), F(331), 0.6)
for f in (291, 301, 311, 321, 335, 345, 355): place(sfx, dink(760 + (f * 7) % 200, 0.2), F(f), 0.3); place(sfx, thunk(140, 0.2), F(f), 0.55)
for k in range(8): place(sfx, tick(k), F(359 + k * 2.4), 0.14)
# water and dust get in, rust
place(sfx, ting(), F(400), 0.25)
for i in range(6): place(sfx, drip(600 + 90 * i), F(400 + i * 8), 0.4)
for i in range(7): place(sfx, pop(), F(438 + i * 3), 0.3)
for i in range(12): place(sfx, crunch(), F(446 + i * 3), 0.4)
place(sfx, creak(0.7, 110), F(462), 0.5); place(sfx, thunk(70, 0.4), F(474), 1.0); place(sfx, laugh(0.7, 110), F(478), 0.5)
# "Lekin": the engineer's secret
place(sfx, dink(1047, 0.5), F(505), 0.35); place(sfx, dink(1319, 0.5), F(511), 0.3); place(sfx, ting(), F(526), 0.3); place(sfx, slide(0.5, 400, 900), F(546), 0.2); place(sfx, ting(), F(560), 0.4)
place(sfx, laugh(0.6, 110), F(579), 0.35); place(sfx, snap(), F(600), 0.6); place(sfx, slide(0.7, 900, 200), F(601), 0.4); place(sfx, cheer(0.9), F(602), 0.45); place(sfx, ting(), F(608), 0.4)
# rain into the keyhole, chamber fills, freezes, bursts
place(sfx, shower(1.7, 900, 5000), F(630), 0.3); place(sfx, water(2.0), F(650), 0.5)
for i in range(4): place(sfx, drip(560 + 120 * i), F(687 + i * 7), 0.4)
place(sfx, water(2.6), F(716), 0.6)
for i in range(15): place(sfx, glug(230 + 22 * i), F(718 + i * 5), 0.32)
place(sfx, wind(1.3), F(799), 0.5)
for i in range(11): place(sfx, dink(1900 + (i * 263) % 1300, 0.35), F(801 + i * 2.2), 0.14)
for f in (815, 819, 824, 828, 838, 841, 844, 846): place(sfx, crunch(), F(f), 0.8); place(sfx, snap(), F(f), 0.14)
place(sfx, creak(0.42, 160), F(836), 0.5); place(sfx, sting(), F(849), 0.55); place(sfx, crash(0.9), F(849), 0.7); place(sfx, laugh(0.6, 250), F(857), 0.4)
# drains away through the little hole
place(sfx, pop(), F(886), 0.7); place(sfx, water(1.7), F(886), 0.65)
for i in range(7): place(sfx, slide(0.3, 1000 + 60 * i, 420), F(886 + i * 7), 0.2)
place(sfx, shower(1.1, 700, 4200), F(936), 0.32); place(sfx, ting(), F(952), 0.3)
# stuck key, oil, click, open
for f in (971, 978, 986, 993, 1000): place(sfx, squeak(0.2, 380, 620), F(f), 0.3); place(sfx, dink(700, 0.15), F(f + 2), 0.2)
place(sfx, whoosh(0.4), F(1008), 0.5); place(sfx, creak(0.3, 200), F(1010), 0.25)
for i in range(5): place(sfx, glug(330 + 40 * i), F(1035 + i * 5) if i < 4 else F(1049), 0.4)
place(sfx, tick(0), F(1054), 0.7); place(sfx, thunk(210, 0.2), F(1057), 0.9); place(sfx, dink(1568, 0.8), F(1057), 0.4); place(sfx, cheer(0.55), F(1058), 0.5); place(sfx, brass([midi(48), midi(60), midi(64), midi(67)], 0.55), DUR - 0.57, 0.32)
voice = load_voice()
ve = np.abs(voice) / max(np.abs(voice).max(), 1e-6); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.5 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1); sduck = 1 - 0.35 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = np.tanh((music * duck * 1.0 + sfx * sduck * 0.45) * 0.9) * 0.62  # only the bed is limited, never the voice
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); print("voice", rms(voice), "bed", rms(bed))
mix = (voice + bed).astype(np.float32); mix.tofile("../work/qulf_mix.f32"); voice.tofile("../work/qulf_voice.f32")
print("ok", len(mix) / SR, "peak", np.abs(mix).max())
