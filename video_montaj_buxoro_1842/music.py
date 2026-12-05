# Procedural cinematic score + sound design (all synthesized, royalty-free).
# Usage: python3 music.py timeline.json  -> music.wav (score bed), amb.wav (ambience bed), sfx.wav (hits)
import json, sys, math
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
TL = json.load(open(sys.argv[1]))
TOTAL = TL["total"]
N = int(TOTAL * SR) + SR
rng = np.random.default_rng(3)

def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), "low", output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), "high", output="sos"), x)
def bp(x, f1, f2, o=2): return sosfilt(butter(o, [f1 / (SR / 2), f2 / (SR / 2)], "band", output="sos"), x)
def midi(m): return 440.0 * 2 ** ((m - 69) / 12)

def make_ir(sec=3.2, damp=2.2, seed=1):
    r = np.random.default_rng(seed)
    n = int(sec * SR); t = np.arange(n) / SR
    env = np.exp(-t * damp)
    L = r.normal(0, 1, n) * env; R = r.normal(0, 1, n) * env
    L = lp(L, 5000); R = lp(R, 5000)
    L[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    R[: int(0.017 * SR)] *= np.linspace(0, 1, int(0.017 * SR))
    return L / np.sqrt(np.sum(L ** 2)), R / np.sqrt(np.sum(R ** 2))
IR = make_ir()

def reverb(mono, wet=0.35):
    L = fftconvolve(mono, IR[0])[: len(mono)]; R = fftconvolve(mono, IR[1])[: len(mono)]
    return np.stack([mono * (1 - wet) + L * wet * 3, mono * (1 - wet) + R * wet * 3], 1)

def saw(f, t, ph=0.0):
    return 2 * ((f * t + ph) % 1.0) - 1

# ---------------- mood curves ----------------
# moods: mystery, tension, epic, sad, dark, calm, silence
MOODS = TL["music"]
def curve(name, fade=3.0):
    c = np.zeros(N, np.float32)
    for m in MOODS:
        lv = m.get("lv", {}).get(name, None)
        if lv is None:
            lv = DEFAULT[m["mood"]].get(name, 0.0)
        a, b = int(m["t0"] * SR), int(m["t1"] * SR)
        c[a:b] = lv
    # smooth
    k = int(fade * SR)
    ker = np.hanning(k); ker /= ker.sum()
    return fftconvolve(c, ker, mode="same").astype(np.float32)

DEFAULT = {
    "mystery": {"pad": 0.7, "drone": 0.8, "flute": 0.5, "drum": 0.0, "ost": 0.0, "doira": 0.0, "choir": 0.3},
    "tension": {"pad": 0.6, "drone": 1.0, "flute": 0.0, "drum": 0.55, "ost": 0.7, "doira": 0.0, "choir": 0.2},
    "epic":    {"pad": 1.0, "drone": 1.0, "flute": 0.3, "drum": 0.9, "ost": 0.8, "doira": 0.0, "choir": 0.7},
    "eastern": {"pad": 0.6, "drone": 0.7, "flute": 0.8, "drum": 0.0, "ost": 0.0, "doira": 0.6, "choir": 0.0},
    "sad":     {"pad": 0.8, "drone": 0.5, "flute": 0.6, "drum": 0.0, "ost": 0.0, "doira": 0.0, "choir": 0.5},
    "dark":    {"pad": 0.4, "drone": 1.0, "flute": 0.0, "drum": 0.25, "ost": 0.0, "doira": 0.0, "choir": 0.4},
    "calm":    {"pad": 0.9, "drone": 0.4, "flute": 0.5, "drum": 0.0, "ost": 0.0, "doira": 0.0, "choir": 0.3},
    "silence": {"pad": 0.0, "drone": 0.15, "flute": 0.0, "drum": 0.0, "ost": 0.0, "doira": 0.0, "choir": 0.0},
}

t = np.arange(N) / SR
BPM = 76.0
beat = 60 / BPM
# chord progression (D hijaz / D minor world): Dm, Bb, Gm, A  -- 2 bars each (8 beats)
CHORDS = [[50, 53, 57, 62], [46, 50, 53, 58], [43, 50, 55, 58], [45, 49, 52, 57]]
bar_len = beat * 8
chord_idx = ((t // bar_len) % 4).astype(int)

def chord_env():
    # crossfaded chord weights
    w = np.zeros((4, N), np.float32)
    for c in range(4):
        w[c] = (chord_idx == c)
    k = int(1.2 * SR); ker = np.hanning(k); ker /= ker.sum()
    for c in range(4):
        w[c] = fftconvolve(w[c], ker, mode="same")
    return w
CW = chord_env()

out = np.zeros((N, 2), np.float32)

# PAD: detuned saws, lowpassed, per chord
print("pad", flush=True)
pad = np.zeros(N, np.float32)
lfo = 0.5 + 0.5 * np.sin(2 * np.pi * t / 11.0)
for c, ch in enumerate(CHORDS):
    s = np.zeros(N, np.float32)
    for m in ch:
        f = midi(m + 12)
        for det in (-0.12, 0.0, 0.11):
            s += saw(f * 2 ** (det / 12), t, rng.random()).astype(np.float32)
    pad += s * CW[c]
pad = lp(pad, 900) * 0.5 + lp(pad, 2200) * 0.15 * lfo
pad *= curve("pad")
pad = pad / 12.0

# DRONE: root D + fifth, sub
print("drone", flush=True)
dr = (np.sin(2 * np.pi * midi(38) * t) + 0.6 * np.sin(2 * np.pi * midi(45) * t + 1) + 0.5 * np.sin(2 * np.pi * midi(26) * t)
      + 0.25 * lp(saw(midi(38), t), 300))
dr *= (0.75 + 0.25 * np.sin(2 * np.pi * t / 7.3))
dr = dr * curve("drone") * 0.22

# CHOIR: vowel-ish formant filtered saws (aah), slow
print("choir", flush=True)
ch = np.zeros(N, np.float32)
for c, chd in enumerate(CHORDS):
    s = np.zeros(N, np.float32)
    for m in chd[1:]:
        f = midi(m + 12)
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t + m)
        s += saw(f * vib, t).astype(np.float32)
    ch += s * CW[c]
ch = bp(ch, 600, 1100) * 0.7 + bp(ch, 250, 450) * 0.5
ch = ch * curve("choir") * 0.18

# OSTINATO: low string 8th-note pulse on chord root/fifth
print("ost", flush=True)
ost = np.zeros(N, np.float32)
step = beat / 2
n_steps = int(TOTAL / step)
note_len = int(step * SR * 0.85)
env = np.exp(-np.arange(note_len) / SR * 6.0).astype(np.float32)
env[:200] *= np.linspace(0, 1, 200)
tt = np.arange(note_len) / SR
for k in range(n_steps):
    st = int(k * step * SR)
    ci = int((k * step) // bar_len) % 4
    root = CHORDS[ci][0]
    m = root + (12 if k % 4 == 2 else 0) + (7 if k % 8 == 5 else 0)
    f = midi(m - 12 + 12)
    sig = (saw(f, tt) + saw(f * 1.003, tt)) * env * (1.0 if k % 2 == 0 else 0.7)
    e = min(st + note_len, N)
    ost[st:e] += sig[: e - st]
ost = lp(ost, 1400) * curve("ost") * 0.16

# DRUMS: taiko-like hits (beats 1, 3+, 4) and doira pattern
print("drums", flush=True)
def taiko(dur=1.2, f0=95, f1=42):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-tt * 4.2)
    nz = lp(rng.normal(0, 1, n), 1800) * np.exp(-tt * 30) * 0.5
    return (s + nz).astype(np.float32)
TK = taiko()
def doira_hit(kind):
    n = int(0.5 * SR); tt = np.arange(n) / SR
    if kind == "dum":
        f = 70 + 60 * np.exp(-tt * 25)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
    else:
        s = bp(rng.normal(0, 1, n), 1500, 5000) * np.exp(-tt * 40) * 0.5
        s += np.sin(2 * np.pi * 380 * tt) * np.exp(-tt * 30) * 0.4
    jing = hp(rng.normal(0, 1, n), 6000) * np.exp(-tt * 14) * 0.25
    return (s + jing).astype(np.float32)
DUM, TAK = doira_hit("dum"), doira_hit("tak")
drum = np.zeros(N, np.float32)
doi = np.zeros(N, np.float32)
pattern = [0, 2.5, 3, 4, 6, 6.5, 7]  # in beats over 8-beat bar
dpat = [(0, DUM), (1, TAK), (1.5, TAK), (2, DUM), (3, TAK), (3.5, TAK), (3.75, TAK)]
nb = int(TOTAL / bar_len) + 1
for b in range(nb):
    for p in pattern:
        st = int((b * bar_len + p * beat) * SR)
        if st >= N: continue
        e = min(st + len(TK), N); g = 1.0 if p in (0, 4) else 0.6
        drum[st:e] += TK[: e - st] * g
    for half in (0, 4):
        for p, smp in dpat:
            st = int((b * bar_len + (half + p) * beat) * SR)
            if st >= N: continue
            e = min(st + len(smp), N)
            doi[st:e] += smp[: e - st]
drum = drum * curve("drum", 2.0) * 0.5
doi = doi * curve("doira", 2.0) * 0.16

# FLUTE (ney-like) melody in D hijaz: D Eb F# G A Bb C D
print("flute", flush=True)
HIJ = [62, 63, 66, 67, 69, 70, 72, 74]
phr = [[4, 3, 2, 1, 0], [0, 1, 2, 3, 4, 5, 4], [7, 6, 5, 4, 3, 2, 1, 2, 0], [4, 5, 4, 3, 2, 1, 0], [2, 3, 4, 3, 2, 1, 0]]
fl_f = np.zeros(N, np.float32); fl_a = np.zeros(N, np.float32)
pos = 4.0; pi_ = 0
while pos < TOTAL:
    ph = phr[pi_ % len(phr)]; pi_ += 1
    for j, deg in enumerate(ph):
        d = beat * (2 if j == len(ph) - 1 else (1 if j % 3 else 1.5))
        a, b = int(pos * SR), int(min(pos + d, TOTAL) * SR)
        fl_f[a:b] = midi(HIJ[deg])
        fl_a[a:b] = 1.0
        pos += d
    a = min(int(pos * SR), N - 1); pos += beat * 6; fl_a[a:int(pos * SR)] = 0
    fl_f[a:int(pos * SR)] = fl_f[a - 1]
# portamento & envelope smoothing
fl_f = lp(fl_f, 12, 1).astype(np.float32)
fl_a = lp(fl_a, 6, 1).astype(np.float32)
vib = 1 + 0.009 * np.sin(2 * np.pi * 5.0 * t) * np.clip(fl_a, 0, 1)
phs = 2 * np.pi * np.cumsum(fl_f * vib) / SR
fl = (np.sin(phs) + 0.25 * np.sin(2 * phs) + 0.08 * np.sin(3 * phs))
breath = bp(rng.normal(0, 1, N), 1200, 4000) * 0.12
fl = (fl + breath) * fl_a * curve("flute") * 0.07

print("mix", flush=True)
mono_dry = pad + dr + ost + drum
mono_wet = ch + fl + doi
music = reverb(mono_dry, 0.25) + reverb(mono_wet, 0.45)
music += np.stack([pad * 0.3, -pad * 0.3], 1) * 0.3  # width
# global fades
fi = int(0.05 * SR); music[:fi] *= np.linspace(0, 1, fi)[:, None]
music = music / (np.max(np.abs(music)) + 1e-9) * 0.7

# ---------------- ambience ----------------
print("ambience", flush=True)
amb = np.zeros((N, 2), np.float32)
def noise_st(n): return rng.normal(0, 1, (n, 2)).astype(np.float32)
for a in TL.get("ambience", []):
    s0, s1 = int(a["t0"] * SR), int(min(a["t1"], TOTAL) * SR)
    n = s1 - s0
    if n <= 0: continue
    tt = np.arange(n) / SR
    k = a["kind"]
    if k == "wind":
        x = noise_st(n)
        x = np.stack([bp(x[:, 0], 200, 900), bp(x[:, 1], 220, 950)], 1)
        gust = (0.55 + 0.45 * np.sin(2 * np.pi * tt / 6.1 + 1) * np.sin(2 * np.pi * tt / 2.3))[:, None]
        x = x * gust * 0.5
    elif k == "storm":
        x = noise_st(n)
        x = np.stack([bp(x[:, 0], 300, 2500), bp(x[:, 1], 300, 2600)], 1)
        gust = (0.6 + 0.4 * np.sin(2 * np.pi * tt / 3.1) * np.sin(2 * np.pi * tt / 1.3 + 2))[:, None]
        x = x * gust * 0.55
    elif k == "fire":
        x = lp(noise_st(n)[:, 0], 600)[:, None] * 0.25 * np.ones((1, 2))
        cr = np.zeros(n)
        for _ in range(int(n / SR * 9)):
            p = rng.integers(0, max(n - 2000, 1)); L = rng.integers(200, 1500)
            cr[p:p + L] += hp(rng.normal(0, 1, L), 2000) * np.exp(-np.arange(L) / (L / 4)) * rng.uniform(0.3, 1.2)
        x = x + np.stack([cr, cr * 0.8], 1)
    elif k == "crowd":
        base = noise_st(n)
        x = np.stack([bp(base[:, 0], 250, 1500), bp(base[:, 1], 260, 1600)], 1)
        mod = lp(np.abs(rng.normal(0, 1, n)), 4, 1)
        x = x * (0.4 + mod[:, None] * 2.0) * 0.25
    elif k == "drip":
        x = lp(noise_st(n), 300) * 0.15
        for _ in range(int(n / SR * 0.6)):
            p = rng.integers(0, max(n - 8000, 1)); L = 6000
            ttt = np.arange(L) / SR
            fd = 900 + 1400 * np.exp(-ttt * 40)
            d = np.sin(2 * np.pi * np.cumsum(fd) / SR) * np.exp(-ttt * 25) * 0.5
            x[p:p + L, 0] += d; x[p:p + L, 1] += d * 0.7
    elif k == "city":
        x = lp(noise_st(n), 500) * 0.3
        for _ in range(int(n / SR * 2.0)):  # hooves on cobblestone
            p = rng.integers(0, max(n - 4000, 1)); L = 2500
            h = bp(rng.normal(0, 1, L), 800, 3000) * np.exp(-np.arange(L) / 300)
            x[p:p + L] += h[:, None] * 0.35
    elif k == "quill":
        x = np.zeros((n, 2), np.float32)
        p = 0
        while p < n - 20000:
            L = int(rng.uniform(0.15, 0.5) * SR)
            s = hp(rng.normal(0, 1, L), 3000) * (0.5 + 0.5 * np.sin(np.arange(L) / SR * 2 * np.pi * rng.uniform(4, 9))) ** 2
            s *= np.hanning(L)
            x[p:p + L] += s[:, None] * 0.3
            p += L + int(rng.uniform(0.1, 0.6) * SR)
    elif k == "hooves":
        x = np.zeros((n, 2), np.float32)
        per = a.get("per", 0.42)
        p = 0.0
        while int(p * SR) < n - 4000:
            for off in (0, 0.08, 0.17):
                st = int((p + off) * SR); L = 3000
                if st + L >= n: break
                h = lp(rng.normal(0, 1, L), 1200) * np.exp(-np.arange(L) / 350)
                h += np.sin(2 * np.pi * 120 * np.arange(L) / SR) * np.exp(-np.arange(L) / 500) * 0.6
                x[st:st + L] += h[:, None] * 0.4
            p += per
    else:
        continue
    x = x / (np.max(np.abs(x)) + 1e-9)
    fade = min(int(1.2 * SR), n // 3)
    envl = np.ones(n); envl[:fade] = np.linspace(0, 1, fade); envl[-fade:] = np.linspace(1, 0, fade)
    amb[s0:s1] += x * envl[:, None] * a.get("g", 0.15)

# ---------------- sfx hits ----------------
print("sfx", flush=True)
sfx = np.zeros(N, np.float32)
def put(sig, at, g):
    st = int(at * SR); e = min(st + len(sig), N)
    if st < 0 or st >= N: return
    sfx[st:e] += sig[: e - st] * g
def boom(dur=3.5):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 30 + 55 * np.exp(-tt * 6)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.3)
    s += lp(rng.normal(0, 1, n), 400) * np.exp(-tt * 3) * 0.6
    s += bp(rng.normal(0, 1, n), 800, 4000) * np.exp(-tt * 25) * 0.4
    return s
def whoosh(dur=1.0, rev=False):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    out = np.zeros(n)
    seg = 512
    for i in range(0, n, seg):
        u = i / n
        fc = 300 + 3500 * math.sin(math.pi * u) ** 2
        out[i:i + seg] = bp(x[max(0, i - 2048):i + seg], fc * 0.6, fc * 1.4)[-len(out[i:i + seg]):]
    env = np.sin(np.pi * tt / dur) ** 2
    if rev: env = (tt / dur) ** 3
    return out * env
def shing(dur=2.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * tt + i) * np.exp(-tt * (2 + i)) / (i + 1) for i, f in enumerate([2350, 3610, 5230, 7100]))
    s += hp(rng.normal(0, 1, n), 4000) * np.exp(-tt * 12) * 0.5
    s *= np.clip(tt / 0.01, 0, 1)
    return s
def heartbeat():
    n = int(0.9 * SR); tt = np.arange(n) / SR
    def thump(at, g):
        x = np.sin(2 * np.pi * (48 + 20 * np.exp(-(tt - at).clip(0) * 30)) * (tt - at).clip(0)) * np.exp(-(tt - at).clip(0) * 14) * (tt >= at)
        return x * g
    return thump(0, 1.0) + thump(0.28, 0.7)
def riser(dur=3.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 80 * (1 + 4 * (tt / dur) ** 2)
    s = saw(f, tt) * 0.3 + bp(rng.normal(0, 1, n), 1000, 6000) * 0.5
    return lp(s, 6000) * (tt / dur) ** 2.5
def thud():
    n = int(0.6 * SR); tt = np.arange(n) / SR
    return lp(rng.normal(0, 1, n), 500) * np.exp(-tt * 18) + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 15)
def bell(dur=5.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * 146.8 * r * tt) * np.exp(-tt * d) * g for r, d, g in [(1, 0.8, 1), (2.76, 1.4, 0.5), (5.4, 2.5, 0.25), (0.5, 0.6, 0.6)])
LIB = {"boom": boom, "whoosh": whoosh, "shing": shing, "heart": heartbeat, "riser": riser, "thud": thud, "bell": bell,
       "rwhoosh": lambda: whoosh(1.4, True)}
for e in TL.get("sfx", []):
    sig = LIB[e["k"]]()
    sig = sig / (np.max(np.abs(sig)) + 1e-9)
    put(sig, e["t"], e.get("g", 0.5))
sfx_st = reverb(sfx, 0.3)

def save(name, x):
    import wave
    x = np.clip(x, -1, 1)
    d = (x * 32767).astype(np.int16)
    with wave.open(name, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
save("music.wav", music[: int(TOTAL * SR)])
save("amb.wav", amb[: int(TOTAL * SR)])
save("sfx.wav", sfx_st[: int(TOTAL * SR)] * 0.9)
print("done")
