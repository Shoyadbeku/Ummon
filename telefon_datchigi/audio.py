"""Synthesized music bed + SFX for "Telefon datchigi", mixed under the voice. usage: audio.py voice.wav mix_raw.wav"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 987 / 30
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
def chirp(a, b, d=0.09): return slide(d, a, b)
def buzz(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(np.sign(np.sin(2 * np.pi * 155 * t)).astype(np.float32), 900) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 24 * t))) * np.minimum(1, (d - t) / 0.05) * 0.5).astype(np.float32)
def ringtone():
    s = np.zeros(int(0.75 * SR), np.float32)
    for k, m in enumerate((76, 80, 83, 88, 83, 88)):
        g = dink(midi(m), 0.25); i = int(k * 0.1 * SR); s[i:i + len(g)] += g[: len(s) - i]
    return s
def zap(d=0.3): return slide(d, 2400, 180) + hp_fast(noise(d), 2500) * np.linspace(0.25, 0, int(d * SR)).astype(np.float32)
def rip(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(lp_fast(noise(d), 7000), 1200) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * (60 + 90 * t / d) * t))) * np.sin(np.pi * t / d) ** 0.5).astype(np.float32)
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    spy = 241 <= fr < 356; bad = 709 <= fr < 752 or 924 <= fr
    prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])][(b // 4) % 4] if not (spy or bad) else [(45, [57, 60, 63]), (44, [56, 59, 63])][(b // 2) % 2]
    if 407 <= fr < 437 or 866 <= fr < 893: continue
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 12)), 0.35, 0.45), t, 0.36)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.18) * (0.55 if spy or bad else 1))
    for k in (0.25, 0.5, 0.75): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + 12), 0.14, 0.65), t + k * beat, 0.11)
pad(0, F(220), [midi(57), midi(64)], 0.02); pad(F(241), F(356), [midi(45), midi(51)], 0.05, 500); pad(F(709), F(752), [midi(44), midi(50)], 0.05, 500)
SHOTS = [50, 100, 157, 187, 220, 263, 303, 331, 356, 407, 462, 530, 577, 649, 709, 752, 833, 862, 879, 893, 924, 953]
for f in SHOTS: place(sfx, whoosh(0.4), F(f) - 0.16, 0.45)
# hook: the engineer drops on a rope with the glowing sensor
place(sfx, slide(0.5, 900, 260), 0, 0.5); place(sfx, creak(0.5, 160), F(8), 0.35); place(sfx, ting(), F(2), 0.5)
for f in (14, 24, 34): place(sfx, chirp(1500, 1700), F(f), 0.22)
place(sfx, rumble(1.3), F(52), 0.3); place(sfx, slide(1.3, 180, 420), F(52), 0.18); place(sfx, ting(), F(93), 0.35)
for f in (110, 117): place(sfx, squeak(0.14, 900, 1200), F(f), 0.25)
place(sfx, whoosh(0.5), F(124), 0.6); place(sfx, dink(1568), F(139), 0.45)
for i, f in enumerate((158, 164, 170, 176, 182)): place(sfx, wobble(0.3, 700, 300), F(f), 0.3)
place(sfx, slide(0.35, 400, 1100), F(189), 0.3); place(sfx, snap(), F(201), 0.55); place(sfx, thunk(190, 0.2), F(205), 0.8); place(sfx, ting(), F(211), 0.35)
for i in range(5): place(sfx, pop(), F(230 + i * 3), 0.4)
place(sfx, slide(0.3, 300, 800), F(244), 0.3)
place(sfx, slide(0.3, 200, 1300), F(266), 0.5); place(sfx, creak(0.35, 260), F(268), 0.5)
for f in (279, 283): place(sfx, chirp(600, 700, 0.2), F(f), 0.2)
for f in (288, 296): place(sfx, snap(), F(f), 0.45); place(sfx, chirp(2500, 4200, 0.25), F(f), 0.1)
for f in range(304, 330, 5): place(sfx, chirp(1800 if f % 2 else 2200, 1900, 0.05), F(f), 0.22)
place(sfx, rip(0.7), F(333), 0.8)
for f in (362, 372, 383, 393): place(sfx, rip(0.16), F(f) - 0.16, 0.6); place(sfx, thunk(150, 0.22), F(f), 1.1); place(sfx, snap(), F(f), 0.2)
place(sfx, laugh(0.5, 250), F(396), 0.25)
place(sfx, dink(880), F(409), 0.3)
for f in (437, 452): place(sfx, buzz(0.42), F(f), 0.45); place(sfx, ringtone(), F(f), 0.5)
place(sfx, rip(0.25), F(440), 0.4)
place(sfx, slide(0.7, 300, 1500), F(464), 0.4); place(sfx, thunk(70, 0.5), F(485), 1.4); place(sfx, brass([midi(60), midi(64), midi(67), midi(72)], 0.7), F(486), 0.5); place(sfx, ting(), F(510), 0.35)
place(sfx, whoosh(0.5), F(540), 0.5); place(sfx, pop(), F(556), 0.5)
for f in range(580, 640, 8): place(sfx, wobble(0.22, 1100, 800), F(f), 0.17)
for k, m in enumerate((79, 84, 88)): place(sfx, dink(midi(m)), F(629 + k * 2), 0.4)
place(sfx, creak(0.35, 180), F(669), 0.5); place(sfx, thunk(110, 0.3), F(679), 1.3); place(sfx, zap(0.35), F(680), 0.5); place(sfx, ting(), F(694), 0.3)
place(sfx, slide(0.45, 700, 300), F(709), 0.25); place(sfx, pop(), F(721), 1.0); place(sfx, snap(), F(721), 0.5); place(sfx, slide(0.7, 600, 200), F(726), 0.3)
steps(754, 776, 5, 0.25)
for i, f in enumerate((781, 796, 809, 820)): place(sfx, thunk(170, 0.25), F(f), 1.0); place(sfx, squeak(0.2, 500, 800), F(f), 0.35); place(sfx, dink([1209, 1336, 1477, 941][i], 0.3), F(f) + 0.04, 0.5)
place(sfx, laugh(0.6, 380), F(834), 0.25)
place(sfx, whoosh(0.3), F(862), 0.7); place(sfx, thunk(60, 0.5), F(869), 1.6); place(sfx, snap(), F(869), 0.5)
for f in (872, 880, 888): place(sfx, chirp(430, 430, 0.17), F(f), 0.45)
place(sfx, thunk(120, 0.3), F(898), 1.1); place(sfx, slide(0.25, 700, 200), F(899), 0.45)
for f in (906, 912, 918): place(sfx, lp_fast(squeak(0.18, 260, 200), 500), F(f), 0.6)
for i in range(18): place(sfx, tick(i), F(925 + 20 * (i / 18) ** 1.6), 0.35)
place(sfx, thunk(85, 0.4), F(945), 1.2); place(sfx, bell(0.4), F(946), 0.25)
place(sfx, snore(0.35), F(954), 0.3); place(sfx, slide(0.25, 250, 900), F(963), 0.35); place(sfx, sting(), F(967), 0.45)
for f in (972, 979): place(sfx, hp_fast(noise(0.2), 2500) * np.linspace(0.3, 0, int(0.2 * SR)).astype(np.float32), F(f), 0.6)
voice = load_voice()  # the voice is only scaled by one constant gain: no EQ, compression or limiting
ve = np.convolve(np.abs(voice), np.ones(2400) / 2400, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * duck * 0.6 + sfx * 0.3 * (0.55 + 0.45 * duck); bed = np.tanh(bed * 1.6) / 1.6
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = voice + bed; g = 0.86 / np.abs(mix).max(); rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
pcm = (mix * g * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR, "gain dB", round(20 * np.log10(g), 2), "voice-bed dB", round(rms(voice) - rms(bed), 1), "voice-music", round(rms(voice) - rms(music * duck * 0.6), 1))
