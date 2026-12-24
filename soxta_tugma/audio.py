"""Soxta tugma: sintez musiqa va effektlar, ovoz ostida. Ishlatish: python3 audio.py ovoz.wav mix_raw.wav"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1251 / 30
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
def clang(d=0.9, f0=520):
    n = int(d * SR); t = np.arange(n) / SR; return (sum(a * np.sin(2*np.pi*f0*r*t) * np.exp(-t*k) for r, a, k in [(1, .6, 7), (2.76, .5, 9), (5.4, .3, 13), (8.9, .2, 18)]) + hp_fast(noise(d), 2500) * np.exp(-t*60) * .5).astype(np.float32)
def engine(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d; ph = np.cumsum(f) / SR
    return (lp_fast(((np.mod(ph, 1) - .5) + .6 * (np.mod(ph * .5, 1) - .5) + .15 * noise(d)).astype(np.float32), 900) * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .08)).astype(np.float32)
def skid(d, f0=1250, f1=820):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 35 * np.sin(2*np.pi*31*t); return ((np.sin(2*np.pi*np.cumsum(f)/SR) * .5 + hp_fast(lp_fast(noise(d), 4000), 1200) * .4) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .12)).astype(np.float32)
def pour(d):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 7000), 1800) * (.7 + .3 * rng.random(n)) * np.minimum(1, t / .1) * np.minimum(1, (d - t) / .15)).astype(np.float32)
def barrel(k=1.0): return (np.pad(thunk(150 * k, .3), (0, int(.1 * SR))) + .5 * dink(330 * k, .4)[:int(.4 * SR)]).astype(np.float32)
def sandburst(d=.9):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(lp_fast(noise(d), 5500), 700) * np.exp(-t * 5) + lp_fast(noise(d), 300) * np.exp(-t * 9) * 2).astype(np.float32)

music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 124
P = lambda sig, f, g: place(sfx, sig, F(f), g)
def click(k=1.0): return (np.pad(thunk(420 * k, .05), (0, int(.07 * SR)))[:int(.12 * SR)] * .7 + np.pad(hp_fast(noise(.02), 3000), (0, int(.1 * SR)))[:int(.12 * SR)] * .5).astype(np.float32)
def ding(f0=988): return (dink(f0, 1.1) + .6 * np.pad(dink(f0 * .794, .9), (int(.2 * SR), 0))).astype(np.float32)
def steamer(d): return (hp_fast(noise(d), 3500) * np.minimum(1, np.arange(int(d * SR)) / SR / .05) * np.minimum(1, (d - np.arange(int(d * SR)) / SR) / .1)).astype(np.float32)
# music: bouncy factory groove; sneaky with the doubts and the bosses, wide in the flight, soft at the end
SNEAK = [(92, 154), (362, 429), (493, 622)]
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; sneak = any(p <= fr < q for p, q in SNEAK); big = 1075 <= fr < 1153; tense = 970 <= fr < 1075 or 1153 <= fr < 1207
    if 362 <= fr < 394 or 598 <= fr < 612: continue
    prog = [(45, [57, 60, 64]), (41, [53, 57, 60]), (43, [55, 59, 62]), (40, [52, 56, 59])] if sneak or tense else [(48, [60, 64, 67]), (45, [57, 60, 64]), (41, [57, 60, 65]), (43, [55, 59, 62])]
    root, ch = prog[(b // 4) % 4]
    place(music, pluck(midi(root - (0 if b % 2 == 0 else 5)), .32, .45), t, .34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (.42 if b % 2 == 0 else .2) * (.5 if sneak else 1))
    for k in ((.5,) if sneak else (0, .25, .5, .75) if tense or big else (0, .5, .75)): place(music, pluck(midi(ch[(b + int(k * 4)) % 3] + 12), .2, .72), t + k * beat, .11 if sneak else .14)
    if big and b % 4 == 0: place(music, brass([midi(n) for n in ch], beat * 3.6), t, .22)
    if not sneak and b % 2 == 1: place(music, hp_fast(noise(.05), 5000) * np.linspace(1, 0, int(.05 * SR)), t + .5 * beat, .08)
for f in [47, 92, 154, 211, 251, 298, 362, 397, 429, 467, 493, 544, 598, 622, 686, 725, 786, 869, 920, 970, 1003, 1041, 1075, 1153, 1187, 1228]: place(sfx, whoosh(.4), F(f) - .16, .45)
for f in (11, 25, 38): P(whoosh(.15), f - 4, .5); P(thunk(95, .35), f, 1.1); P(dink(300, .5), f, .4); P(squeak(.25, 700, 350), f + 2, .3)
for i in range(13): P(pop(), 57 + i * 2.2, .3); P(click(1 + .05 * i), 57 + i * 2.2, .35)
for f in (96, 101, 106): P(creak(.2, 260), f, .15)
P(clang(.4, 1400), 118, .55); P(snap(), 118, .8); P(wobble(.7, 520, 160), 119, .35); P(slide(.55, 900, 480), 126, .16)
for f in (168, 180, 190): P(click(.8), f, .9); P(squeak(.22, 420, 300), f + 1, .3)
P(slide(.2, 1200, 400), 192, .25); P(thunk(140, .25), 198, .9); P(wobble(.5, 300, 420), 199, .35); P(ting(), 200, .2)
P(slide(.5, 350, 950), 214, .28); P(click(), 230, .9); P(ting(), 231, .35)
for i, f in enumerate((256, 263, 270)): P(slide(.2, 380 + 90 * i, 760 + 90 * i), f, .3); P(pop(), f, .35)
for f in (345, 356): P(click(), f, 1.0)
P(leaves(1.0), 362, .3); P(cuckoo(), 380, .22)
for f in (366, 376, 386): P(crunch(), f, .25)
P(wobble(.8, 240, 700), 405, .45); P(pop(), 405, .7); P(clang(.3, 900), 406, .25)
for k in range(8): P(leaves(.05) if 0 else tick(k)[:300], 412 + k * 2, .1)
for k, f0 in enumerate((230, 340, 190, 280)): P(laugh(1.2, f0), 430 + k * 2, .38)
P(slide(.3, 330, 260), 470, .18); P(ting(), 484, .2)
for f in (512, 522): P(click(.8), f, .7)
P(slide(.4, 300, 180), 526, .2)
for i in range(22): P(thunk(170 + 5 * i, .1), 553 + i * 2.1, .32); P(dink(900 + 40 * i, .15), 553 + i * 2.1, .1)
P(brass([midi(45), midi(46)], .8), 598, .6); P(thunk(60, .5), 598, 1.2)
for f in (640, 652, 664, 676): P(click(), f, .6)
P(brass([midi(57), midi(60), midi(64)], .7), 643, .3); P(slide(.25, 400, 850), 664, .28)
P(rumble(.5), 686, .3); P(slide(.4, 1000, 240), 700, .4); P(ding(1175), 712, .4); P(cheer(.45), 709, .25)
steps(725, 737, 4, .25); P(slide(.25, 900, 300), 758, .2); P(thunk(65, .5), 765, 1.3); P(clang(.4, 400), 765, .3); P(ting(), 768, .25)
P(ding(), 788, .35)
for i, a0 in enumerate((793, 809, 822, 836)): steps(a0, a0 + 24, 6, .22); P(pop(), a0 + 26, .25)
for i in range(14): P(tick(i), 870 + i * 6, .4)
for f in (924, 934, 944): P(creak(.28, 120), f, .35); P(squeak(.25, 260, 340), f + 3, .22)
P(ding(), 953, .6); P(slide(.35, 260, 420), 955, .16); P(thunk(80, .35), 966, .9)
for i in range(3): P(tick(i), 972 + i * 4, .35)
P(slide(.25, 420, 1000), 984, .3); steps(990, 1002, 4, .22); steps(1004, 1036, 3, .42); P(skid(.25, 1400, 900), 1034, .25)
for i, f in enumerate((1046, 1052, 1057, 1061, 1065, 1069, 1072)): P(click(1 + .06 * i), f, 1.0)
P(steamer(.6), 1050, .15)
P(engine(2.5, 60, 130), 1076, .35); P(steamer(1.2), 1076, .15); P(brass([midi(60), midi(64), midi(67), midi(72)], 1.2), 1089, .5); P(ting(), 1092, .35)
for f in (1110, 1124, 1138): P(click(), f, .7); P(ting(), f, .3)
for f in (1160, 1167, 1174, 1181): P(click(), f, .8)
P(steamer(1.0), 1155, .18); P(rumble(.7), 1187, .35); P(steamer(.55), 1188, .2)
P(slide(.45, 1200, 220), 1205, .45); P(ding(1175), 1217, .45)
P(ding(), 1229, .35); P(slide(.5, 380, 260), 1232, .14); P(thunk(85, .3), 1247, .7); place(sfx, brass([midi(60), midi(64), midi(67), midi(72)], .6), DUR - .62, .3)
voice = load_voice()  # the voice goes in untouched; only the bed below it is shaped
ve = np.convolve(np.abs(voice), np.ones(int(.05 * SR)) / int(.05 * SR), "same"); act = np.clip(ve / max(np.percentile(ve, 90) * .5, 1e-6), 0, 1); act = np.convolve(act, np.hanning(int(.12 * SR)) / np.hanning(int(.12 * SR)).sum(), "same")
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 1e-4] ** 2)); vr = np.sqrt(np.mean(voice[act > .8] ** 2))
bed = music * (vr * .30 / rms(music)) * (1 - .4 * act) + sfx * (vr * .52 / rms(sfx)) * (1 - .45 * act)
lim = vr * 2.4; bed = lim * np.tanh(bed / lim); fade = int(.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
# keep the bed at least 9 dB under the voice wherever the voice speaks
w2 = int(.12 * SR); mrms = lambda x: np.sqrt(np.convolve(x.astype(np.float64) ** 2, np.hanning(w2) / np.hanning(w2).sum(), "same") + 1e-9)
need = np.minimum(1, mrms(voice) / mrms(bed) * 10 ** (-9 / 20)); g = np.where(act > .5, need, 1.0); k2 = np.hanning(int(.08 * SR)); bed = (bed * np.convolve(np.pad(g, len(k2), "edge"), k2 / k2.sum(), "same")[len(k2):-len(k2)]).astype(np.float32)
on = act > .8; print("ovoz/fon farqi (dB, gapirganda):", round(20 * np.log10(vr / np.sqrt(np.mean(bed[on] ** 2))), 1))
w = [(i, 20 * np.log10(np.sqrt(np.mean(voice[i:i + 9600] ** 2) + 1e-9) / np.sqrt(np.mean(bed[i:i + 9600] ** 2) + 1e-9))) for i in range(0, N - 9600, 9600) if on[i:i + 9600].mean() > .8]
print("eng yomon joylar (soniya, dB):", [(round(i / SR, 1), round(d, 1)) for i, d in sorted(w, key=lambda q: q[1])[:6]])
mix = voice + bed
with wave.open(sys.argv[2], "wb") as wv:
    wv.setnchannels(1); wv.setsampwidth(3); wv.setframerate(SR); q = (np.clip(mix * .5, -1, 1) * 8388607).astype("<i4"); wv.writeframes(q.view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
print("ok", len(mix) / SR, "peak", round(float(np.abs(mix).max()), 2))
