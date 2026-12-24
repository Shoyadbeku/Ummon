"""Sariq bochkalar: sintez musiqa va effektlar, ovoz ostida. Ishlatish: python3 audio.py ovoz.wav mix_raw.wav"""
import numpy as np, subprocess, sys, wave

SR = 48000
DUR = 1307 / 30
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
# music: twangy desert groove; dark in the crashes, sneaky at the office, open and bright from the genius on
DARK, SNEAK = (34, 111), (271, 622)
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; dark = DARK[0] <= fr < DARK[1]; sneak = SNEAK[0] <= fr < SNEAK[1]; big = fr >= 622
    prog = [(45, [57, 60, 64]), (43, [55, 59, 62]), (41, [53, 57, 60]), (40, [52, 56, 59])] if dark or sneak or fr < 111 else [(45, [57, 61, 64]), (50, [57, 62, 66]), (52, [56, 59, 64]), (50, [57, 62, 66])]
    root, ch = prog[(b // 4) % 4]
    if 952 <= fr < 992 or 584 <= fr < 604: continue
    if dark:
        place(music, pluck(midi(root - 12), .6, .5), t, .36)
        if b % 2 == 0: place(music, drum("kick"), t, .35)
        continue
    place(music, pluck(midi(root - (0 if b % 2 == 0 else 5)), .35, .45), t, .34); place(music, drum("kick" if b % 2 == 0 else "snare"), t, (.42 if b % 2 == 0 else .2) * (.5 if sneak else 1))
    for k in ((.5,) if sneak else (0, .5, .75)): place(music, pluck(midi(ch[(b + int(k * 4)) % 3] + 12), .22, .72), t + k * beat, .11 if sneak else .14)
    if big and b % 4 == 0: place(music, brass([midi(n) for n in ch], beat * 3.6), t, .16)
    if big and b % 2 == 1: place(music, hp_fast(noise(.05), 5000) * np.linspace(1, 0, int(.05 * SR)), t + .5 * beat, .1)
for f in [34, 77, 111, 161, 214, 271, 325, 363, 431, 485, 548, 622, 681, 728, 791, 869, 902, 952, 992, 1067, 1123, 1169, 1214, 1256]: place(sfx, whoosh(.4), F(f) - .16, .45)
# hook and crashes
P(engine(1.4, 70, 150), 0, .5); P(skid(1.0), 8, .4); P(bell(.01), 0, 0)
P(crash(1.1), 42, 1.0); P(thunk(55, .5), 42, 1.3); P(clang(.5, 300), 43, .35); P(engine(.7, 90, 130), 48, .25); P(skid(.45), 54, .3); P(crash(1.0), 67, .9); P(thunk(60, .5), 67, 1.2)
for i in range(4): P(tick(i), 50 + i * 5, .12)
P(rumble(1.2), 77, .35); P(slide(.8, 420, 210), 84, .18)
# the ex-racer
P(engine(.75, 140, 70), 111, .55); P(skid(.6, 1500, 900), 116, .4); P(slide(.25, 300, 800), 131, .25); P(thunk(130, .2), 141, .7); P(ting(), 143, .22)
P(pour(1.35), 168, .55); P(thunk(110, .2), 210, .4)
for i in range(12): P(barrel(1 + .035 * i), 214 + i * 4, .62)
P(ting(), 260, .35)
# office
P(tick(0), 280, .2); P(tick(1), 290, .2); P(slide(.3, 260, 330), 297, .2)
for k, f0 in enumerate((230, 330, 190)): P(laugh(1.25, f0), 326 + k * 3, .42)
P(engine(2.2, 85, 170), 363, .5); P(slide(.5, 300, 900), 364, .12)
for f in (439, 453, 467): P(clang(.9, 470), f, .5); P(thunk(90, .25), f, .6)
P(engine(1.6, 45, 48), 431, .22)
P(dink(620, .4), 494, .45); P(wobble(.6, 260, 180), 495, .3); P(dink(560, .4), 520, .45); P(wobble(.6, 240, 170), 521, .3); P(slide(.25, 300, 380), 513, .15)
P(slide(.45, 250, 700), 564, .25); P(whoosh(.2), 580, .8); P(snap(), 584, 1.0); P(sandburst(), 584, .7); P(barrel(.8), 584, .7)
P(laugh(.55, 230), 605, .4); P(laugh(.5, 190), 607, .35)
# the genius
P(brass([midi(57), midi(61), midi(64), midi(69)], 1.1), 622, .4); P(ting(), 625, .3); P(ting(), 660, .35)
P(dink(700, .3), 694, .5); P(crunch(), 694, .6); P(crunch(), 700, .5); P(snap(), 707, .7); P(sandburst(), 707, .65)
P(pour(.95), 741, .5)
for i in range(5): P(pour(.4), 792 + i * 9, .35); P(dink(440 * 2 ** (i * 2 / 12), .35), 804 + i * 9, .28)
P(ting(), 848, .25)
P(engine(1.15, 90, 190), 869, .55)
for i, f in enumerate((902, 917, 930, 944, 958, 973)): P(snap(), f, .85); P(sandburst(), f, .8); P(barrel(1 - .05 * i), f, .8); P(thunk(60, .4), f, .8)
P(engine(2.4, 150, 40), 902, .3); P(pour(1.4), 955, .4); P(skid(.5, 900, 500), 976, .22)
# the shrinking punch
P(slide(.35, 200, 90), 992, .3)
for i, f in enumerate((1003, 1016, 1029, 1042, 1054)): P(thunk(55 + 18 * i, .4), f, 1.2 - .17 * i); P(snap(), f, .6 - .07 * i); P(sandburst(.7), f, .5); P(creak(.25, 170 + 30 * i), f + 2, .15)
P(dink(1500, .5), 1065, .5)
# alive
for i in range(6): P(pour(.12), 1070 + i * 4, .1)
P(tick(0), 1078, .3); P(tick(1), 1084, .3); P(ting(), 1104, .35)
for i in range(5): P(tick(i), 1125 + i * 5, .3)
P(slide(.5, 330, 150), 1150, .35); steps(1152, 1168, 5, .2)
P(cheer(1.7), 1169, .6)
for i in range(3): P(np.concatenate([brass([midi(65), midi(69)], .16), np.zeros(1200), brass([midi(65), midi(69)], .16)]).astype(np.float32), 1172 + i * 13, .18)
for i in range(12): P(dink(330 * (1 + .03 * i), .2), 1216 + i * 3, .16)
P(cheer(1.75), 1256, .5)
for i in range(8): P(pop(), 1257 + i * 5, .3)
P(ting(), 1284, .35); place(sfx, brass([midi(57), midi(61), midi(64), midi(69)], .9), DUR - .95, .35)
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
