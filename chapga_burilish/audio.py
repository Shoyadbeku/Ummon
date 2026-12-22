"""Synthesized music bed + SFX for "Chapga burilish", mixed under ../work/voice.wav."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 39.10
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "../work/voice.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def horn(d=0.5, f0=392):
    n = int(d * SR); t = np.arange(n) / SR; s = sum(np.sign(np.sin(2*np.pi*f*t)) for f in (f0, f0*1.26)); return (lp_fast(s.astype(np.float32), 2200) * np.minimum(1, t/0.02) * np.minimum(1, (d-t)/0.05) * 0.3).astype(np.float32)
def skid(d=0.6):
    n = int(d * SR); t = np.arange(n) / SR; f = 1250 - 350*t/d + 50*np.sin(2*np.pi*31*t); s = np.sin(2*np.pi*np.cumsum(f)/SR) + 0.6*np.sin(2*np.pi*np.cumsum(f*1.52)/SR) + hp_fast(noise(d), 1500)*0.35
    return (s * np.minimum(1, t/0.02) * np.minimum(1, (d-t)/0.12) * 0.35).astype(np.float32)
def engine(d, f0=48, f1=48):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1-f0)*t/d; p = np.cumsum(f)/SR
    s = (np.mod(p, 1) < 0.35).astype(np.float32) - 0.35 + 0.5*np.sin(4*np.pi*p) + noise(d)*0.12
    return lp_fast(s.astype(np.float32), 420) * (np.minimum(1, t/0.1) * np.minimum(1, (d-t)/0.12)).astype(np.float32)
def pour(d):
    n = int(d * SR); t = np.arange(n) / SR; s = lp_fast(noise(d), 1400) * 0.6
    for k in range(int(d*16)):
        i = int(rng.uniform(0, d-0.1)*SR); m = int(0.07*SR); tt = np.arange(m)/SR; f = rng.uniform(350, 900)*(1+4*tt); s[i:i+m] += np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*50)*0.5
    return (s * np.minimum(1, t/0.08) * np.minimum(1, (d-t)/0.2)).astype(np.float32)
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 116
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [64, 69, 72]), (41, [60, 65, 69]), (48, [64, 67, 72]), (43, [59, 62, 67])][(b // 4) % 4]
    if 150 <= fr < 176 or 606 <= fr < 624 or 908 <= fr < 942: continue  # hits land in silence
    low = 619 <= fr < 658 or 707 <= fr < 908; happy = fr >= 942
    if low: prog = [(45, [57, 60, 64]), (44, [56, 59, 64])][(b // 4) % 2]
    place(music, pluck(midi(prog[0] + (0 if b % 2 == 0 else 7)), 0.32, 0.45), t, 0.34)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.42 if b % 2 == 0 else 0.2) * (0.45 if low else 1))
    for k in (0.0, 0.5): place(music, pluck(midi(prog[1][(b + int(k * 4)) % 3] + (0 if low else 12)), 0.16, 0.6), t + (k + 0.25) * beat, 0.11)
    if happy and b % 4 == 0: place(music, brass([midi(m) for m in prog[1]], beat * 1.6), t, 0.16)
GM, GS = 0.75, 0.32  # music / effects level
TURNS = [436, 443, 450]
SH = [51, 94, 139, 176, 218, 256, 303, 361, 410, 493, 527, 587, 619, 658, 707, 751, 790, 814, 844, 902, 940, 991, 1042, 1079, 1127, 1148]
for f in SH: place(sfx, whoosh(0.42), F(f) - 0.18, 0.45)
place(sfx, skid(0.6), 0, 0.75); place(sfx, horn(0.42), F(1), 0.5); place(sfx, thunk(70, 0.4), F(17), 0.9); place(sfx, creak(0.3, 120), F(18), 0.3); place(sfx, thunk(95, 0.4), F(28), 1.3); place(sfx, ting(), F(28), 0.35)
place(sfx, engine(1.4, 44, 62), F(94), 0.4); place(sfx, slide(0.45, 420, 900), F(97), 0.25)
for f in range(96, 138, 14): place(sfx, tick(f // 14), F(f), 0.3)
place(sfx, pop(), F(140), 0.6); place(sfx, whoosh(0.3), F(146), 0.6); place(sfx, sting(), F(153), 0.55); place(sfx, thunk(65, 0.5), F(153), 1.2)
for i in range(3): place(sfx, thunk(150 - 20*i, 0.3), F(209 + 2*i), 0.8)
place(sfx, slide(0.5, 800, 260), F(222), 0.28)
for f in range(244, 254, 3): place(sfx, dink(1500 + 40*(f % 5), 0.15), F(f), 0.14)
place(sfx, engine(1.4, 60, 48), F(258), 0.3); place(sfx, ting(), F(298), 0.3)
for i in range(8): place(sfx, tick(i), F(308 + i*3), 0.28)
place(sfx, bell(0.35), F(331), 0.35); steps(318, 341, 5, 0.25); place(sfx, dink(1318, 0.5), F(345), 0.25); place(sfx, dink(1760, 0.6), F(349), 0.22)
for f in (370, 383, 396): place(sfx, skid(0.32), F(f), 0.4)
place(sfx, thunk(120, 0.25), F(378), 0.6); place(sfx, wobble(0.4, 700, 400), F(398), 0.22)
place(sfx, engine(2.4, 50, 66), F(410), 0.32)
for i, f in enumerate(TURNS): place(sfx, pop(), F(f), 0.6); place(sfx, dink(700 + 130*i, 0.35), F(f), 0.3)
place(sfx, slide(0.5, 700, 300), F(482), 0.2)
place(sfx, cheer(0.9), F(495), 0.14)
place(sfx, bell(0.6), F(527), 0.5)
for i in range(16): place(sfx, tick(i), F(528 + i*1.5), 0.25)
place(sfx, thunk(120, 0.3), F(548), 0.7); place(sfx, pour(0.9), F(557), 0.55); place(sfx, laugh(0.6, 300), F(573), 0.35)
place(sfx, laugh(1.0, 210), F(588), 0.45); place(sfx, laugh(1.0, 330), F(591), 0.35); place(sfx, laugh(0.9, 270), F(595), 0.35)
for i in range(18): place(sfx, dink([1200, 1500, 1350, 1700][i % 4], 0.09), F(620 + i*2), 0.16); place(sfx, tick(i), F(620 + i*2), 0.14)
for i in range(5): place(sfx, thunk(110 + 14*i, 0.25), F(662 + i*3.6), 0.7)
place(sfx, sting(), F(678), 0.4); place(sfx, slide(0.4, 330, 760), F(677), 0.28)
place(sfx, engine(3.4, 40, 40), F(707), 0.5); place(sfx, engine(1.1, 38, 36), F(812), 0.7)
for f in range(707, 844, 14): place(sfx, tick(f // 14), F(f), 0.3)
for f in (716, 734, 756, 772): place(sfx, whoosh(0.5), F(f), 0.55)
place(sfx, horn(0.22, 440), F(745), 0.2); place(sfx, snore(0.8), F(796), 0.35)
for f in range(816, 842, 6): place(sfx, thunk(75, 0.15), F(f), 0.35)
place(sfx, engine(2.4, 42, 70), F(844), 0.45); place(sfx, horn(0.45, 466), F(903), 0.45); place(sfx, skid(0.5), F(905), 0.55)
place(sfx, crash(1.1), F(919), 1.1); place(sfx, snap(), F(919), 1.0); place(sfx, thunk(48, 0.7), F(919), 1.4)
for f in range(927, 939, 3): place(sfx, dink(1500 + 40*(f % 5), 0.15), F(f), 0.16)
place(sfx, ting(), F(941), 0.4); place(sfx, engine(1.6, 46, 58), F(942), 0.3)
place(sfx, pour(1.6), F(992), 0.4); place(sfx, slide(1.5, 260, 900), F(994), 0.14)
for i in range(4): place(sfx, whoosh(0.2), F(1009 + i*7), 0.35)
for i in range(14): place(sfx, thunk(120 + 8*i, 0.25), F(1042 + i*1.9), 0.65)
place(sfx, cheer(1.1), F(1050), 0.35)
for i in range(46): place(sfx, thunk(130 + (i*37) % 110, 0.14), F(1080 + i*0.95), 0.3)
place(sfx, engine(0.8, 55, 110), F(1125), 0.6); place(sfx, horn(0.2, 494), F(1132), 0.25); place(sfx, horn(0.25, 494), F(1137), 0.25); place(sfx, skid(0.25), F(1149), 0.35)
place(sfx, whoosh(0.25), F(1154), 0.5); place(sfx, pop(), F(1161), 0.6); place(sfx, dink(1568, 0.5), F(1161), 0.3); place(sfx, cheer(0.4), F(1160), 0.3)
place(sfx, brass([midi(48), midi(60), midi(64), midi(67), midi(72)], 0.7), DUR - 0.72, 0.4)
voice = load_voice()
# the voice only gets a constant gain; music and effects are ducked under it
voice = voice / max(np.abs(voice).max(), 1e-6) * 0.85
k = int(0.08 * SR); env = np.sqrt(np.convolve(voice ** 2, np.ones(k) / k, "same")); act = np.clip(env / (env.max() * 0.3), 0, 1)
soft = lambda x, c: c * np.tanh(x / c)
bed = music * (1 - 0.6 * act) * GM + soft(sfx * GS, 0.4) * (1 - 0.55 * act)
sp = act > 0.5; db = lambda x: 20 * np.log10(np.sqrt(np.mean(x[sp] ** 2)) + 1e-9)
print("voice over bed, dB:", round(db(voice) - db(bed), 1), " music:", round(db(voice) - db(music * (1 - 0.6 * act) * GM), 1))
w = SR // 2; r = [20 * np.log10(np.sqrt(np.mean(voice[a:a+w] ** 2)) / (np.sqrt(np.mean(bed[a:a+w] ** 2)) + 1e-9) + 1e-9) for a in range(0, N - w, w)]
print("lowest half-seconds:", sorted((round(float(x), 1), round(a * 0.5, 1)) for a, x in enumerate(r))[:10])
mix = voice + bed
mix = mix / max(1, np.abs(mix).max() / 0.98)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("../work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
