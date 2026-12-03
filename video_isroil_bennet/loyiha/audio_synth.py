# Original procedurally generated news-documentary score + sound effects (no third-party music).
import numpy as np, wave, sys, os
from scipy.signal import butter, lfilter

SR = 48000
DUR = 352.04
N = int(DUR * SR)
rng = np.random.default_rng(7)
OUT = sys.argv[1]


def lp(x, f, o=2): b, a = butter(o, f / (SR / 2)); return lfilter(b, a, x)
def hp(x, f, o=2): b, a = butter(o, f / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, f1, f2, o=2): b, a = butter(o, [f1 / (SR / 2), f2 / (SR / 2)], 'band'); return lfilter(b, a, x)
def saw(f, n, ph=0): t = np.arange(n) / SR; return 2 * ((t * f + ph) % 1) - 1
def note(m): return 440 * 2 ** ((m - 69) / 12)


def envcurve(pts):
    t = np.arange(N) / SR; xs, ys = zip(*pts); return np.interp(t, xs, ys)


INT = envcurve([(0, 1.0), (25.5, 1.0), (28.5, 0.5), (36, 0.6), (100, 0.62), (160, 0.62), (166.9, 1.0), (176, 0.72),
                (245, 0.75), (248.7, 1.0), (281.5, 1.0), (283.5, 0.55), (300, 0.6), (327, 0.7), (343.5, 0.95), (349, 0.8), (352.04, 0.0)])

BPM = 96; BEAT = 60 / BPM; BAR = BEAT * 4
# D minor progression: Dm - Bb - Gm - A  (2 bars each)
CH = [(50, [62, 65, 69]), (46, [62, 65, 70]), (43, [62, 67, 70]), (45, [61, 64, 69])]

L = np.zeros(N); R = np.zeros(N)
# ---- pad ----
seg = int(2 * BAR * SR); xf = int(0.6 * SR)
pos = 0; k = 0
while pos < N:
    root, notes = CH[k % 4]; n = min(seg + xf, N - pos)
    sl = np.zeros(n); sr_ = np.zeros(n)
    for m in notes + [root + 12]:
        f = note(m)
        sl += saw(f * 0.997, n, rng.random()) + saw(f * 1.004, n, rng.random())
        sr_ += saw(f * 1.002, n, rng.random()) + saw(f * 0.995, n, rng.random())
    env = np.ones(n); a = min(xf, n); env[:a] = np.linspace(0, 1, a); env[-a:] *= np.linspace(1, 0, a)
    L[pos:pos + n] += lp(sl, 900) * env * 0.05; R[pos:pos + n] += lp(sr_, 900) * env * 0.05
    # sub/bass drone
    sub = np.sin(2 * np.pi * note(root - 12) * np.arange(n) / SR) * 0.22 * env
    L[pos:pos + n] += sub; R[pos:pos + n] += sub
    pos += seg; k += 1

# ---- pulse: 8th-note bass ostinato, kicks, hats, ticking ----
t_beats = np.arange(0, DUR, BEAT / 2)
kick = None
kl = int(0.35 * SR); tk = np.arange(kl) / SR
kick = np.sin(2 * np.pi * (45 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 9)
hl = int(0.05 * SR); hat = hp(rng.standard_normal(hl), 7000) * np.exp(-np.arange(hl) / SR * 90)
tl = int(0.03 * SR); tick = bp(rng.standard_normal(tl), 2500, 5000) * np.exp(-np.arange(tl) / SR * 160)
bl = int(BEAT / 2 * SR * 0.9); tb = np.arange(bl) / SR
for i, tb0 in enumerate(t_beats):
    s = int(tb0 * SR); it = INT[min(s, N - 1)]
    bar_i = int(tb0 // (2 * BAR)); root = CH[bar_i % 4][0]
    # bass pluck
    if it > 0.45:
        b = lp(saw(note(root - 12 + 12), bl), 500) * np.exp(-tb * 7) * 0.10 * it
        e = min(N, s + bl); L[s:e] += b[:e - s]; R[s:e] += b[:e - s]
    # kick on beats 1 & 3 when intense
    if i % 4 == 0 and it > 0.85:
        e = min(N, s + kl); L[s:e] += kick[:e - s] * 0.35; R[s:e] += kick[:e - s] * 0.35
    # hats on off-beats
    if i % 2 == 1 and it > 0.55:
        e = min(N, s + hl); L[s:e] += hat[:e - s] * 0.05 * it; R[s:e] += hat[:e - s] * 0.07 * it
    # news ticking (16ths approximated on 8ths)
    e = min(N, s + tl); g = 0.035 * (0.4 + it)
    L[s:e] += tick[:e - s] * g * (1 if i % 2 else 0.6); R[s:e] += tick[:e - s] * g * (0.6 if i % 2 else 1)

mus = np.stack([L, R], 1) * INT[:, None]
# fade in/out
fi = int(0.05 * SR); mus[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(3.0 * SR); mus[-fo:] *= np.linspace(1, 0, fo)[:, None]
mus /= np.max(np.abs(mus)) + 1e-9; mus *= 0.5

# ---- SFX ----
sfx = np.zeros((N, 2))

def put(x, t0, g=1.0, pan=0.0):
    s = int(t0 * SR); e = min(N, s + len(x))
    if s >= N or e <= s: return
    sfx[s:e, 0] += x[:e - s] * g * (1 - max(0, pan)); sfx[s:e, 1] += x[:e - s] * g * (1 + min(0, pan))

def whoosh(d=0.7, f0=300, f1=4000):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    out = np.zeros(n); blk = 1024
    for i in range(0, n, blk):
        p = i / n; f = f0 * (f1 / f0) ** (np.sin(np.pi * p) ** 0.7 if p < 1 else 1)
        out[i:i + blk] = bp(x[i:i + blk], max(80, f * 0.6), min(20000, f * 1.4), 1)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    return out * env

def impact():
    n = int(2.2 * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (38 + 70 * np.exp(-t * 12)) * t) * np.exp(-t * 2.2)
    crack = lp(rng.standard_normal(n), 3000) * np.exp(-t * 18)
    tail = lp(rng.standard_normal(n), 600) * np.exp(-t * 2.5) * 0.3
    return boom * 1.0 + crack * 0.5 + tail

def riser(d=2.5):
    n = int(d * SR); t = np.arange(n) / SR
    x = hp(rng.standard_normal(n), 1500) * (t / d) ** 2
    tone = np.sin(2 * np.pi * (200 * (1 + 3 * (t / d) ** 2)) * t) * (t / d) ** 3 * 0.3
    return x * 0.6 + tone

def thud():
    n = int(0.5 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * (60 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 10) + lp(rng.standard_normal(n), 2000) * np.exp(-t * 40) * 0.5

def tape_rewind(d=1.3):
    n = int(d * SR); t = np.arange(n) / SR
    f = 300 + 2500 * (t / d)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + bp(rng.standard_normal(n), 1500, 6000) * 0.5
    return x * np.minimum(1, (d - t) * 8) * np.minimum(1, t * 20)

def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 880 * t) * np.exp(-t * 40) * 0.5

for t0 in (0.0, 4.30, 166.90, 248.70, 282.00):
    put(impact(), t0, 0.9)
for t0 in (163.9, 246.2):
    put(riser(2.9 if t0 < 200 else 2.4), t0, 0.5)
for t0 in (11.2, 36.6, 70.6, 85.3, 97.5, 106.1, 120.7, 132.1, 152.6, 176.2, 189.4, 193.9, 213.1, 218.7, 229.0,
           237.9, 255.6, 261.3, 283.5, 300.3, 343.5):
    put(whoosh(0.7), t0 - 0.25, 0.35, pan=rng.uniform(-0.4, 0.4))
put(tape_rewind(1.3), 26.0, 0.35)
put(thud(), 261.3 + 6.4, 0.8)
for i in range(6):
    put(pop(), 11.2 + 1.6 + i * 0.12, 0.25)
    put(pop(), 176.2 + 0.3 + i * 1.25, 0.25)
put(pop(), 216.5, 0.3)  # "Men qolaman"
sfx /= np.max(np.abs(sfx)) + 1e-9; sfx *= 0.7


def save(path, x):
    x = np.clip(x, -1, 1); b = (x * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b.tobytes())

save(os.path.join(OUT, 'music.wav'), mus)
save(os.path.join(OUT, 'sfx.wav'), sfx)
print('ok')
