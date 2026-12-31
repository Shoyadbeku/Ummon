"""Synthesized music bed + SFX for 'Rakovina teshigi', mixed under the voice."""
import numpy as np, subprocess, wave, sys
VOICE, OUT = sys.argv[1], sys.argv[2]  # python3 audio.py ovoz.wav mix_raw.wav

SR = 48000
DUR = 1063 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VOICE, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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

def drill(d, f0=95):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.25 * np.minimum(1, t / 0.15)) + 6 * np.sin(2 * np.pi * 11 * t); ph = np.cumsum(f) / SR
    return ((lp_fast((np.mod(ph, 1) - 0.5).astype(np.float32), 2600) * 0.8 + hp_fast(noise(d), 2500) * 0.12 * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.12)).astype(np.float32)
def pour(d):
    n = int(d * SR); t = np.arange(n) / SR; s = hp_fast(lp_fast(noise(d), 3800), 500) * 0.5
    for _ in range(int(d * 22)):
        k = int(rng.uniform(0, max(1, n - 2600))); m = 2400; q = np.arange(m) / SR; f = rng.uniform(420, 1100); s[k:k + m] += np.sin(2 * np.pi * (f + 2400 * q) * q) * np.exp(-q * 70) * 0.22
    return (s * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.15)).astype(np.float32)
def gurgle(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 190 + 70 * np.sin(2 * np.pi * 6.5 * t) + 40 * np.sin(2 * np.pi * 15 * t); a = (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)) ** 2
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * a * np.sin(np.pi * t / d) * 0.7).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 122
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(53, [65, 69, 72]), (50, [62, 65, 69]), (46, [62, 65, 70]), (48, [64, 67, 70])][(b // 4) % 4]
    if 454 <= fr < 462: continue
    sneaky = 245 <= fr < 454; danger = 629 <= fr < 712; tr = -5 if sneaky else (3 if danger else 0)
    place(music, pluck(midi(prog[0] - 12 + tr + (0 if b % 2 == 0 else 7)), 0.38, 0.45), t, 0.36); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.18) * (0.45 if sneaky else 1))
    for k in (0.25, 0.5, 0.75) if danger else (0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (0 if sneaky else 12) + tr), 0.17, 0.6), t + k * beat, 0.12)
for f in [49, 101, 154, 209, 245, 281, 324, 371, 409, 454, 485, 558, 629, 671, 712, 765, 832, 862, 938, 1002, 1040]: place(sfx, whoosh(0.42), F(f) - 0.17, 0.45)
place(sfx, drill(1.15, 105), 0, 0.5); place(sfx, crash(0.5), 0, 0.3); place(sfx, ting(), F(36), 0.2)
place(sfx, slide(0.6, 260, 700), F(50), 0.2); place(sfx, pop(), F(73), 0.6); place(sfx, dink(1300), F(76), 0.25)
place(sfx, pour(1.1), F(101), 0.55)
for i, f in enumerate(range(112, 152, 9)): place(sfx, pop(), F(f), 0.35); place(sfx, dink(700 + 60 * i, 0.2), F(f), 0.12)
place(sfx, squeak(0.18, 900, 1300), F(124), 0.35)
place(sfx, drill(0.95, 85), F(156), 0.28); place(sfx, crash(0.5), F(169), 0.45); place(sfx, thunk(85, 0.35), F(170), 1.0); place(sfx, ting(), F(192), 0.4)
place(sfx, slide(0.35, 330, 620), F(214), 0.2)
for f in (250, 256, 261): place(sfx, pop(), F(f), 0.45)
place(sfx, laugh(1.1, 420), F(284), 0.4)
for i in range(14): place(sfx, thunk(150 + (i * 37) % 90, 0.14), F(283 + i * 2.2), 0.35)
for i in range(5): place(sfx, squeak(0.12, 600 + 90 * i, 900 + 90 * i), F(283 + i * 4), 0.25)
place(sfx, slide(0.4, 420, 230), F(330), 0.25)
for i in range(9): place(sfx, tick(i), F(371 + i * 4.2), 0.3)
for f in (381, 390, 400): place(sfx, pop(), F(f), 0.45); place(sfx, whoosh(0.25), F(f - 2), 0.4)
place(sfx, creak(0.5, 120), F(415), 0.25); place(sfx, slide(0.5, 240, 300), F(432), 0.2)
place(sfx, thunk(60, 0.5), F(456), 1.0); place(sfx, ting(), F(462), 0.6); place(sfx, brass([midi(53), midi(60), midi(65), midi(69)], 0.6), F(464), 0.45)
place(sfx, cheer(2.2), F(486), 0.2); place(sfx, pop(), F(489), 0.8); place(sfx, dink(1047), F(490), 0.3); place(sfx, pop(), F(514), 0.8); place(sfx, dink(1319), F(515), 0.3)
place(sfx, creak(0.2, 260), F(569), 0.4); place(sfx, pour(1.95), F(572), 0.5)
for i, m in enumerate((72, 76, 79, 76, 81)): place(sfx, dink(midi(m), 0.25), F(582 + i * 5), 0.12)
steps(596, 624, 6, 0.25)
place(sfx, water(1.5), F(629), 0.9); place(sfx, splash(1.0), F(633), 0.6); steps(632, 652, 3, 0.3); place(sfx, slide(0.5, 500, 1000), F(646), 0.15)
place(sfx, splash(1.3), F(671), 0.8); place(sfx, water(1.5), F(671), 0.9); place(sfx, creak(0.5, 110), F(684), 0.25); place(sfx, bell(0.8), F(674), 0.25)
place(sfx, pour(0.6), F(712), 0.4); place(sfx, ting(), F(724), 0.3)
for i in range(5): place(sfx, slide(0.55, 900 - 60 * i, 320), F(727 + i * 9), 0.17); place(sfx, pop(), F(727 + i * 9), 0.4)
place(sfx, gurgle(1.0), F(736), 0.35)
for f in (768, 795): place(sfx, squeak(0.16, 900, 1300), F(f), 0.3)
place(sfx, water(2.1), F(766), 0.3); place(sfx, creak(0.2, 200), F(834), 0.4); place(sfx, pop(), F(840), 1.0); place(sfx, thunk(120, 0.3), F(840), 0.8); place(sfx, gurgle(0.8), F(844), 0.5)
for i in range(8): place(sfx, whoosh(0.5), F(866 + i * 13), 0.35); place(sfx, slide(0.3, 500 + 40 * i, 900 + 40 * i), F(870 + i * 13), 0.08)
place(sfx, gurgle(2.5), F(868), 0.22); place(sfx, water(2.2), F(938), 0.6)
for i in range(6): place(sfx, dink(800 + 90 * i, 0.22), F(940 + i * 10), 0.13)
place(sfx, gurgle(1.25), F(1002), 0.4); place(sfx, wobble(1.2, 400, 1100), F(1002), 0.18); place(sfx, cheer(1.2), F(1004), 0.18); place(sfx, squeak(0.18, 900, 1400), F(1020), 0.3)
place(sfx, ting(), F(1046), 0.5); place(sfx, brass([midi(53), midi(60), midi(65), midi(69)], 0.7), DUR - 0.75, 0.4)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * duck * 1.25 + sfx * 0.55 * (0.4 + 0.6 * (duck - 0.45) / 0.55)
bed = np.tanh(bed * 1.2) / 1.2 * 0.52; fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); act = ve > ve.max() * 0.15
print("voice %.1f dB, bed under speech %.1f dB" % (db(voice[act]), db(bed[act])))
k2 = SR // 2; r = [db(voice[i:i + k2]) - db(bed[i:i + k2]) for i in range(0, N - k2, k2) if db(voice[i:i + k2]) > -26]
print("loudest bed spots (s, dB):", sorted((round(q, 1), i * 0.5) for i, q in enumerate([db(voice[i:i + k2]) - db(bed[i:i + k2]) if db(voice[i:i + k2]) > -26 else 99 for i in range(0, N - k2, k2)]))[:8])
print("voice over bed per half second: min %.1f dB, median %.1f dB" % (min(r), np.median(r)))
mix = voice + bed; mix = mix * min(1, 0.98 / np.abs(mix).max())
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
