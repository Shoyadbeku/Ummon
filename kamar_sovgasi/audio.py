"""Musiqa + effektlar (kamar sovg'asi). Ishlatish: python3 audio.py <ovoz.wav> <mix.wav>. Ovozga faqat bitta doimiy daraja qo'yiladi, boshqa ishlov yo'q."""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1323 / 30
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
music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 116
def S(sig, f, g): place(sfx, sig, F(f), g)
MAJ = [(48, [64, 67, 71]), (45, [60, 64, 67]), (53, [60, 65, 69]), (43, [59, 62, 67])]
MIN = [(45, [60, 64, 69]), (41, [60, 65, 69]), (38, [62, 65, 69]), (40, [59, 64, 68])]
# kayfiyat: yorug' / g'azab / o'y / qo'rqinch
def mood(fr):
    if 273 <= fr < 379: return "mad"
    if 796 <= fr < 856: return "calm"
    if 971 <= fr < 1036: return "fear"
    if 1036 <= fr < 1106: return "hush"
    return "up"
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; m = mood(fr); root, ch = (MIN if m in ("mad", "fear", "hush") else MAJ)[(b // 4) % 4]
    if fr < 4 or m == "hush": continue
    big = 1.2 if fr >= 1106 else 1
    if m != "calm":
        place(music, pluck(midi(root + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.34 * big)
        place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.17) * (0.7 if m == "fear" else 1) * big)
    for k in ((0, 0.5) if m in ("calm", "fear") else (0.25, 0.5, 0.75)):
        place(music, pluck(midi(ch[(b + int(k * 4)) % 3] + 12), 0.2, 0.55), t + k * beat, 0.12 * big)
    if b % 4 == 0 and m != "mad": pad(t, min(DUR, t + 4 * beat), [midi(x) for x in ch], 0.035)
    if m == "mad" and b % 4 == 0: place(music, brass([midi(root), midi(root + 12), midi(ch[1])], 0.5), t, 0.3)
pad(F(1040), F(1106), [midi(45), midi(52), midi(60)], 0.09, 500)
for f in [44, 125, 181, 232, 273, 313, 379, 422, 481, 530, 589, 670, 725, 796, 830, 910, 971, 1069, 1144, 1209, 1276]: place(sfx, whoosh(0.4), F(f) - 0.16, 0.4)
# 1) sinov to'qnashuvi, kamar ushlab qoldi
S(crash(0.9), 4, 0.8); S(snap(), 4, 0.9); S(rumble(0.8), 4, 0.6); S(whoosh(0.6), 5, 0.5); S(slide(0.35, 260, 520), 8, 0.35); S(tick(0), 20, 0.5); S(tick(1), 23, 0.5); S(ting(), 27, 0.35)
# 2) million dollarlik kashfiyot
for i, f in enumerate(range(52, 178, 5)): S(dink(1200 + 170 * (i * 5 % 7), 0.25), f, 0.11)
S(bell(0.35), 74, 0.35); S(brass([midi(60), midi(64), midi(67)], 0.6), 125, 0.5); S(ting(), 163, 0.35)
# 3) sovg'a qilish
for i, f in enumerate((192, 203, 214)): S(pop(), f, 0.6); S(dink(700 + 120 * i, 0.3), f, 0.2)
S(pop(), 239, 0.9); S(slide(0.35, 350, 1000), 239, 0.3); S(cheer(1.0), 240, 0.35); S(ting(), 250, 0.35)
# 4) kengash g'azabi
S(thunk(75, 0.4), 290, 1.1); S(tick(0), 291, 0.2); S(thunk(75, 0.4), 342, 1.0); S(thunk(95, 0.3), 358, 0.8); S(squeak(0.3, 300, 520), 300, 0.25); S(wobble(0.9, 700, 420), 318, 0.25)
for f in range(330, 376, 7): S(crunch(), f, 0.18)
# 5) laboratoriya, uch nuqta
S(ting(), 383, 0.4); S(tick(0), 396, 0.6); S(thunk(210, 0.12), 397, 0.6); S(laugh(0.6, 300), 404, 0.2)
for i, f in enumerate((424, 434, 444)): S(pop(), f, 0.8); S(dink((659, 784, 988)[i], 0.4), f, 0.3)
S(slide(0.3, 300, 800), 449, 0.3); S(snap(), 455, 0.35); S(ting(), 458, 0.3)
# 6) boshqa mashinalarda yo'q
for f, p in ((497, 260), (505, 230), (513, 200)): S(thunk(p * 0.5, 0.3), f, 0.8); S(slide(0.2, p, p * 0.75), f, 0.5)
# 7) sotganda: pul mashinasi, zavod
for f in range(534, 588, 6): S(thunk(150, 0.12), f, 0.3); S(crunch(), f + 3, 0.12)
for f in (547, 561, 575): S(bell(0.25), f, 0.22)
S(rumble(1.1), 592, 0.5); S(slide(0.8, 260, 900), 592, 0.2)
for i, f in enumerate(range(620, 668, 4)): S(dink(1300 + 190 * (i * 3 % 5), 0.25), f, 0.13)
for f in (628, 640, 652, 663): S(pop(), f, 0.4)
S(brass([midi(55), midi(60), midi(64), midi(67)], 0.7), 625, 0.35)
# 8) raqobatchilar
S(laugh(1.5, 230), 674, 0.45); S(laugh(1.4, 170), 684, 0.4); S(laugh(1.0, 300), 698, 0.3)
steps(728, 790, 4, 0.28); S(whoosh(0.35), 742, 0.5); S(pop(), 744, 0.5); S(whoosh(0.35), 755, 0.5); S(pop(), 757, 0.5); S(whoosh(0.4), 776, 0.5)
# 9) tarozi
S(tick(0), 806, 0.25); S(tick(1), 816, 0.25); S(thunk(85, 0.35), 834, 1.0)
for f in (838, 842, 846): S(thunk(110, 0.2), f, 0.5); S(dink(1500, 0.2), f, 0.12)
for i, f in enumerate((848, 856, 864)): S(pop(), f, 0.45); S(dink((523, 659, 784)[i], 0.3), f, 0.2)
S(creak(0.5, 120), 866, 0.3); S(thunk(65, 0.5), 877, 1.2); S(ting(), 880, 0.35); S(brass([midi(48), midi(60), midi(64), midi(67)], 0.8), 877, 0.4)
# 10) bitta brend, xavf, halokat
S(ting(), 914, 0.3); S(slide(0.6, 520, 240), 952, 0.25); S(rumble(1.8), 985, 0.35); S(slide(0.6, 420, 700), 1012, 0.25)
for f in range(985, 1034, 12): S(thunk(60, 0.2), f, 0.7); S(thunk(55, 0.2), f + 4, 0.5)
S(squeak(0.3, 1500, 1100), 1029, 0.35); S(crash(1.1), 1038, 0.8); S(rumble(1.2), 1038, 0.45); S(snap(), 1038, 0.45); S(thunk(300, 0.1), 1056, 0.35)
# 11) patent ochildi
S(tick(0), 1094, 0.6); S(creak(0.25, 170), 1097, 0.4); S(snap(), 1106, 0.7); S(brass([midi(60), midi(64), midi(67), midi(72)], 0.8), 1106, 0.5)
for f in (1108, 1111, 1115, 1120): S(dink(1700 + (f * 37) % 500, 0.25), f, 0.2)
for f in range(1112, 1143, 5): S(whoosh(0.22), f, 0.25)
# 12) har bir mashinada, million inson, oila
for i in range(12): S(tick(i), 1152 + i * 4, 0.35)
for f in (1187, 1192): S(squeak(0.14, 420, 430), f, 0.3)
S(cheer(2.2), 1212, 0.5); S(cheer(1.4), 1255, 0.4)
for i, f in enumerate((1288, 1294, 1301)): S(pop(), f, 0.4); S(dink((784, 988, 1175)[i], 0.4), f, 0.2)
S(laugh(0.6, 320), 1284, 0.2); S(brass([midi(48), midi(60), midi(64), midi(67), midi(72)], 0.85), 1296, 0.4); S(ting(), 1303, 0.4)
voice = load_voice()
G = 10 ** (-2.6 / 20); voice = voice * G   # ovoz: faqat doimiy daraja
k = int(0.08 * SR); ve = np.convolve(np.abs(voice), np.ones(k) / k, "same"); act = np.clip(ve / 0.05, 0, 1)
bed = music * 0.42 * (1 - 0.4 * act) + sfx * 0.36 * (1 - 0.3 * act)
# to'silmaslik uchun cho'qqida faqat fon pasayadi, ovoz emas
lim = 10 ** (-1.6 / 20); room = np.clip(lim - np.abs(voice), 0, None); need = np.minimum(1, room / np.maximum(np.abs(bed), 1e-6))
w = int(0.006 * SR); from numpy.lib.stride_tricks import sliding_window_view as sw
g = sw(np.pad(need, (w, w), constant_values=1), 2 * w + 1).min(axis=1); g = np.convolve(np.pad(g, (w, w), mode="edge"), np.ones(2 * w + 1) / (2 * w + 1), "valid")
bed = bed * g; fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
mix = voice + bed
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x[act > 0.9] ** 2)) + 1e-9)
print("ovoz %.1f dB, fon %.1f dB, farq %.1f dB, cho'qqi %.2f" % (rms(voice), rms(bed), rms(voice) - rms(bed), np.abs(mix).max()))
if len(sys.argv) > 3:
    for i in range(0, 44, 2): j = slice(i * SR, (i + 2) * SR); r = lambda x: 20 * np.log10(np.sqrt(np.mean(x[j] ** 2)) + 1e-9); print(i, "%.1f %.1f" % (r(voice), r(bed)), end=" | ")
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w_:
    w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
