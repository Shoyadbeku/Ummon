"""Synthesized music bed + SFX for "Pitsa stolchasi". Usage: python3 audio.py voice.wav mix_raw.wav"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1157 / 30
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 124
def sizzle(d):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 3000) * (0.4 + 0.6 * (rng.random(n) > 0.6)) * np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.25) * 0.35).astype(np.float32)
def stretch(d, f0=180, f1=420):
    n = int(d * SR); t = np.arange(n) / SR; return creak(d, 60)[:n] * 0.4 + slide(d, f0, f1)[:n] * 0.6
def hiss(d):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 5500), 1800) * np.sin(np.pi * t / d) ** 0.7 * 0.35).astype(np.float32)
# tarantella-like bouncy bed: bass, off-beat chords, mandolin-ish tremolo melody
PROG = [(45, [57, 60, 64]), (50, [57, 62, 65]), (52, [56, 59, 64]), (45, [57, 60, 64]), (48, [55, 60, 64]), (43, [55, 59, 62]), (52, [56, 59, 64]), (45, [57, 60, 64])]
MEL = [76, 77, 76, 74, 72, 74, 72, 71, 69, 71, 72, 74, 76, 74, 72, 71]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; bass, ch = PROG[(b // 4) % 8]
    if 278 <= fr < 288: continue
    sad = 599 <= fr < 772 or 836 <= fr < 873; happy = fr >= 873; tr = -5 if sad else 2 if happy else 0; k = 0.55 if sad else 1
    place(music, pluck(midi(bass + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.16) * k)
    for m in ch: place(music, pluck(midi(m + tr), 0.15, 0.5), t + beat / 2, 0.09)
    if not sad:
        m = MEL[b % 16] + tr
        for q in range(4): place(music, pluck(midi(m), 0.13, 0.7), t + q * beat / 4, 0.075 if q else 0.11)
CUTS = [34, 62, 98, 129, 204, 257, 332, 412, 466, 525, 599, 669, 771, 800, 873, 948, 996, 1057, 1118]
for f in CUTS: place(sfx, whoosh(0.45), F(f) - 0.18, 0.5)
place(sfx, stretch(0.55, 160, 520), 0, 0.8); place(sfx, creak(0.4, 110), 0, 0.5); place(sfx, snap(), F(9), 0.4); place(sfx, sting()[:int(0.9*SR)] * np.linspace(1, 0, int(0.9*SR)), F(9), 0.35)
for i in range(5): place(sfx, pop(), F(13 + i*2), 0.3)
place(sfx, ting(), F(48), 0.45); place(sfx, pop(), F(47), 0.7)
place(sfx, sizzle(2.2), F(62), 0.7); place(sfx, slide(0.9, 1100, 420), F(100), 0.12)
for i in range(3): place(sfx, dink(700 + 180*i, 0.3), F(103 + i*3), 0.3)
for i, m in enumerate((84, 88, 91, 88, 86, 89, 93)): place(sfx, dink(midi(m), 0.5), F(131 + i*6), 0.1)
place(sfx, slide(0.5, 250, 600), F(156), 0.2); place(sfx, pop(), F(178), 0.8); place(sfx, slide(0.6, 350, 900), F(180), 0.25)
for i, f in enumerate((197, 200, 204)): place(sfx, dink(1500 + 200*i, 0.2), F(f), 0.22)
place(sfx, thunk(100, 0.35), F(213), 1.2); place(sfx, splash(0.35), F(213), 0.25); place(sfx, ting(), F(216), 0.3)
place(sfx, creak(0.35, 90), F(276), 0.3)
for i, f0 in enumerate((180, 240, 320)): place(sfx, laugh(1.35, f0), F(289 + i*2), 0.42)
steps(340, 411, 4, 0.22)
for i in range(9): place(sfx, thunk(160, 0.2), F(344 + i*8), 0.7); place(sfx, dink(520 * 2 ** (i/12), 0.25), F(344 + i*8), 0.2)
for i in range(12): place(sfx, pop(), F(414 + i*3), 0.22)
place(sfx, bell(0.6), F(426), 0.55); place(sfx, thunk(120, 0.25), F(426), 0.9)
for i in range(26): place(sfx, dink(1900 + (i*397) % 1500, 0.22), F(430 + i*1.35), 0.13)
for i, f0 in enumerate((200, 270, 340, 230)): place(sfx, laugh(1.7, f0), F(468 + i*3), 0.33)
place(sfx, slide(0.6, 420, 170), F(496), 0.3)
for i in range(10): place(sfx, thunk(150 - i*5, 0.2), F(533 + i*5), 0.75)
place(sfx, creak(0.9, 110), F(568), 0.5); place(sfx, wobble(0.9, 260, 420), F(568), 0.12)
place(sfx, hiss(3.4), F(601), 0.6); place(sfx, creak(1.4, 70), F(620), 0.35)
for i, f in enumerate((628, 640, 651, 663, 684, 700)): place(sfx, dink(1100 + 160*(i % 3), 0.15), F(f), 0.22)
place(sfx, slide(1.3, 380, 120), F(674), 0.3); place(sfx, splash(0.4), F(715), 0.4); place(sfx, thunk(70, 0.4), F(715), 1.0)
place(sfx, stretch(0.7, 150, 380), F(726), 0.6); place(sfx, splash(0.4), F(760), 0.4); place(sfx, thunk(75, 0.35), F(760), 0.8)
place(sfx, dink(988, 0.6), F(773), 0.35); place(sfx, dink(784, 0.8), F(781), 0.35)
place(sfx, creak(0.4, 120), F(801), 0.35); place(sfx, stretch(0.6, 170, 560), F(808), 0.7); place(sfx, snap(), F(823), 0.6); place(sfx, sting()[:int(1.2*SR)] * np.linspace(1, 0, int(1.2*SR)), F(824), 0.35)
for i, f0 in enumerate((330, 294, 247)): place(sfx, slide(0.32, f0, f0 * 0.93), F(840 + i*10), 0.3)
place(sfx, ting(), F(884), 0.5); place(sfx, thunk(110, 0.3), F(885), 0.8); place(sfx, cheer(1.4), F(886), 0.18)
for i, m in enumerate((79, 83, 86)): place(sfx, dink(midi(m), 0.4), F(900 + i*7), 0.35); place(sfx, pop(), F(900 + i*7), 0.45)
for f in (930, 939): place(sfx, thunk(190, 0.15), F(f), 0.4)
for i, f in enumerate((954, 966, 978)): place(sfx, thunk(65, 0.5), F(f), 1.4); place(sfx, dink(300, 0.3), F(f + 1), 0.25)
place(sfx, ting(), F(986), 0.4)
for i in range(18): place(sfx, pop(), F(1000 + i*2.6), 0.32)
for f in (1000, 1022, 1042): place(sfx, wobble(0.5, 140, 210), F(f), 0.22)
for i in range(32): place(sfx, thunk(170 + (i*37) % 90, 0.12), F(1062 + i*1.7), 0.3); place(sfx, dink(880 * 2 ** ((i % 12)/12), 0.12), F(1062 + i*1.7), 0.07)
place(sfx, creak(0.25, 140), F(1118), 0.3); place(sfx, ting(), F(1127), 0.55); place(sfx, cheer(0.95), F(1127), 0.4); place(sfx, sizzle(1.0), F(1126), 0.3)
place(sfx, brass([midi(47), midi(59), midi(62), midi(66), midi(71)], 0.8), DUR - 0.85, 0.35)
voice = load_voice() * 0.88  # ovoz faqat balandligi bo'yicha o'zgaradi: siqish va filtr yo'q
k = int(0.12 * SR); rms = lambda x: np.sqrt(np.convolve(x * x, np.ones(k) / k, "same") + 1e-9)
bed = music * 0.75 + sfx * 0.42
# musiqa va effektlar gap paytida ovozdan kamida 11 dB past turadi, pauzada ochiladi
lim = np.maximum(rms(voice) * 10 ** (-11 / 20), 0.045); g = np.minimum(1, lim / rms(bed)); g = np.convolve(g, np.ones(k) / k, "same")
bed = np.tanh(bed * g * 2) / 2; mix = voice + bed
over = np.abs(mix) > 0.89; mix[over] = voice[over] + np.clip(bed[over], -0.89 - voice[over], 0.89 - voice[over]) if over.any() else mix[over]
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
