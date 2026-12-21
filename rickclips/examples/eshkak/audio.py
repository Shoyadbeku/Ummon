"""Synthesized music bed + SFX for the oar-duel short, mixed under voice.mp3."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1215 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "work/voice_raw.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
music = np.zeros(N, np.float32)
# Japanese in-scale (miyako-bushi) on E: E F A B C
SC = [52, 53, 57, 59, 60, 64, 65, 69, 71, 72, 76]
def koto(f, dur=0.9, bright=0.6):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((bright ** k) * np.sin(2 * np.pi * f * (k + 1) * t * (1 + 0.0004 * k)) / (k + 1) for k in range(8))
    s *= np.minimum(1, t / 0.002) * np.exp(-t * 4.5); s += 0.15 * np.sin(2 * np.pi * f * t) * np.exp(-t * 1.5)
    return s.astype(np.float32)
def taiko(g=1.0, f0=58):
    n = int(0.9 * SR); t = np.arange(n) / SR; f = f0 + 60 * np.exp(-t * 25)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) + lp_fast(noise(0.9), 700) * np.exp(-t * 30) * 0.5
    return (s * g).astype(np.float32)
def flute(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = midi(m) * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.4))
    ph = 2 * np.pi * np.cumsum(f) / SR; s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    s += hp_fast(lp_fast(noise(dur), 3000), 900) * 0.25
    return (s * np.minimum(1, t / 0.12) * np.minimum(1, (dur - t) / 0.2).clip(0)).astype(np.float32)
def pad(t0, t1, ms, gain, cutoff=700):
    dn = int((t1 - t0) * SR); td = np.arange(dn) / SR
    s = sum(np.sin(2 * np.pi * midi(m) * td * (1 + 0.002 * k)) for k, m in enumerate(ms)) * np.minimum(1, td / 0.8) * np.minimum(1, (dn / SR - td) / 0.4)
    place(music, lp_fast(s.astype(np.float32), cutoff), t0, gain)
def ostinato(t0, t1, bpm, gain, pat=(0, 4, 3, 4, 2, 4, 3, 1), oct=0):
    b = 60 / bpm / 2; k = 0; tt = t0
    while tt < t1: place(music, koto(midi(SC[pat[k % len(pat)]] + oct)), tt, gain * (1.0 if k % 4 == 0 else 0.7)); k += 1; tt += b
def drums(t0, t1, bpm, gain, every=2):
    b = 60 / bpm; k = 0; tt = t0
    while tt < t1:
        if k % every == 0: place(music, taiko(1, 55), tt, gain)
        if k % 4 == 3: place(music, taiko(0.6, 90), tt + b / 2, gain * 0.6)
        k += 1; tt += b
# hook + journey (0-409): big taiko hit, koto ostinato, flute line
place(music, taiko(1.6, 45), 0.0, 0.9); place(music, crash(1.0) * 0.4, 0.0, 0.5)
pad(0, F(409), [40, 47, 52], 0.08)
ostinato(0.15, F(409), 96, 0.11); drums(0.15, F(409), 96, 0.25)
for m, a, d in [(76, 1.0, 1.2), (77, 2.3, 0.6), (76, 2.9, 0.6), (72, 3.5, 1.4), (71, 5.2, 0.8), (69, 6.1, 1.8), (72, 8.2, 0.9), (71, 9.2, 0.6), (69, 9.8, 0.6), (65, 10.5, 2.4)]: place(music, flute(m, d), a, 0.07)
# crowd (409-529): lighter, bouncy plucks
ostinato(F(409), F(529), 120, 0.1, pat=(5, 7, 6, 8, 5, 9, 8, 6), oct=0); drums(F(409), F(529), 120, 0.16, every=4)
# late / time lapse (529-644): lazy, then clock ticks speeding up
ostinato(F(529), F(599), 70, 0.08, pat=(0, 2, 4, 2))
tt = F(599); k = 0
while tt < F(644): place(music, thunk(900, 0.05) * 0.5, tt, 0.25); tt += max(0.06, 0.3 - k * 0.02); k += 1
place(music, whoosh(1.5), F(599), 0.4)
# nerves (644-749): tense drone + heartbeat taiko
pad(F(644), F(749), [40, 41, 47], 0.1, 500)
for k in range(int((F(749) - F(644)) / 0.6)): place(music, taiko(0.8, 50), F(644) + k * 0.6, 0.3); place(music, taiko(0.5, 50), F(644) + k * 0.6 + 0.2, 0.2)
# sun (749-848): shimmering glare swell
pad(F(749), F(848), [64, 71, 76, 83], 0.05, 4000); pad(F(749), F(848), [40, 47], 0.08)
# face-off (848-1054): taiko build, rising koto, riser into the comparison
pad(F(848), F(1054), [40, 46, 52], 0.09, 600)
drums(F(848), F(983), 84, 0.3, every=2); ostinato(F(848), F(983), 84, 0.08, pat=(0, 1, 0, 3))
drums(F(983), F(1054), 100, 0.34, every=1)
dn = F(1054) - F(983); td = np.arange(int(dn * SR)) / SR
place(music, (lp_fast(noise(dn), 3000) * (td / dn) ** 2 * 0.3).astype(np.float32), F(983), 1.0)
place(music, ting(), F(1027), 0.5)
# charge (1054-1138): fast taiko roll crescendo, then silence, then the hit
tt = F(1054); k = 0
while tt < F(1136): g = 0.12 + 0.28 * (tt - F(1054)) / (F(1136) - F(1054)); place(music, taiko(1, 60 + (k % 2) * 25), tt, g); tt += max(0.1, 0.32 - k * 0.012); k += 1
music[int(F(1137) * SR):int(F(1142) * SR)] *= 0
place(music, taiko(2.0, 40), F(1142), 0.6); place(music, sting(), F(1142), 0.35)
# resolution (1165-end): soft koto chord and flute over the sea
for i, m in enumerate([52, 59, 64, 67, 71]): place(music, koto(midi(m), 2.5), F(1168) + i * 0.08, 0.14)
place(music, flute(76, 1.6), F(1178), 0.07); pad(F(1165), DUR, [40, 47, 52], 0.06)
sfx = np.zeros(N, np.float32)
def engine(d, f0=92, gain_env=None):
    n = int(d * SR); t = np.arange(n) / SR
    saw = 2 * np.mod(f0 * t, 1) - 1; s = lp_fast((saw + 0.6 * np.sign(np.sin(2 * np.pi * f0 * 1.5 * t))).astype(np.float32), 700)
    s = s * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * t)); return (s * (gain_env(t) if gain_env else 1)).astype(np.float32)
def chirp():
    n = int(0.18 * SR); t = np.arange(n) / SR; f = 3200 + 1400 * np.sin(np.pi * t / 0.18)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.18) * 0.25).astype(np.float32)
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 25) + 300
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40)).astype(np.float32)
def sigh(d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast(noise(d), 900) * np.sin(np.pi * t / d) ** 2 * 0.5).astype(np.float32)
def cheer(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = hp_fast(lp_fast(noise(d), 3000), 500) * np.minimum(1, t / 0.15) * np.exp(-t * 1.4)
    for k in range(5):
        f0 = rng.uniform(380, 620); s += np.sin(2 * np.pi * f0 * t * (1 + 0.05 * np.sin(2 * np.pi * 6 * t))) * np.exp(-t * 2.2) * 0.08
    return s.astype(np.float32)
def cash():
    return np.concatenate([thunk(160, 0.12) * 0.6, ting()])

def laugh(d=1.4, f0=260):
    n = int(d * SR); t = np.arange(n) / SR; s = np.zeros(n, np.float32)
    for k in range(int(d / 0.2)):
        i = int(k * 0.2 * SR + rng.uniform(0, 0.03) * SR); m = int(0.14 * SR)
        if i + m > n: break
        tt = np.arange(m) / SR; f = f0 * (1 - 0.15 * k / (d / 0.2)) * (1 + 0.1 * np.exp(-tt * 20))
        buzz = (np.mod(np.cumsum(f) / SR, 1) < 0.35).astype(np.float32)
        s[i:i + m] += lp_fast(buzz + noise(0.14)[:m] * 0.3, 1600) * np.sin(np.pi * tt / 0.14) ** 2
    return s * np.exp(-t * 0.8)
def hiss(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 2500) * np.sin(np.pi * t / d) * 0.5).astype(np.float32)
def squeak(d=0.5, f0=500, f1=900):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * t / d + 40 * np.sin(2 * np.pi * 9 * t)
    return (lp_fast(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)).astype(np.float32), 2500) * np.sin(np.pi * t / d) * 0.25).astype(np.float32)
def bang(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    s = lp_fast(noise(d), 3000) * np.exp(-t * 9) * 1.4 + lp_fast(noise(d), 180) * np.exp(-t * 2.5) * 3 + np.sin(2 * np.pi * 45 * t) * np.exp(-t * 4)
    return s.astype(np.float32)
def flap(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR; f = 70 + 40 * np.exp(-t * 3)
    s = (np.mod(np.cumsum(f) / SR, 1) < 0.25).astype(np.float32)
    return (lp_fast(s + noise(d) * 0.3, 900) * np.exp(-t * 2.2) * 0.7).astype(np.float32)
def crickets(d):
    n = int(d * SR); t = np.arange(n) / SR
    g = (np.mod(t * 2.6, 1) < 0.18) * (np.mod(t * 60, 1) < 0.5)
    return (np.sin(2 * np.pi * 4300 * t) * g * 0.12).astype(np.float32)
def tankroar(d):
    n = int(d * SR); t = np.arange(n) / SR
    e = engine(d, 46, lambda t: np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5).clip(0)) * 1.2
    tracks = hp_fast(lp_fast(noise(d), 2500), 600) * (np.mod(t * 9, 1) < 0.3) * 0.5
    return (e + tracks * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5).clip(0) + rumble(d) * 0.6).astype(np.float32)
def drone(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(engine(d, f0) for f0 in (62, 63.3, 64.9)) / 3
    return (s * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 0.8).clip(0)).astype(np.float32)
def birds(d):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d * 2)): place_into(s, chirp(), rng.uniform(0, d - 0.2), rng.uniform(0.3, 0.7))
    return s
def place_into(buf, sig, t0, g):
    i = int(t0 * SR); j = min(len(buf), i + len(sig)); buf[i:j] += sig[: j - i] * g


def gull():
    n = int(0.5 * SR); t = np.arange(n) / SR; f = 1500 + 700 * np.sin(np.pi * t / 0.5) - 900 * t
    return (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * t / 0.5) ** 2 * 0.08).astype(np.float32)
def slash():
    d = 0.4; n = int(d * SR); t = np.arange(n) / SR
    return (hp_fast(noise(d), 1800) * np.sin(np.pi * np.minimum(1, t / 0.3)) ** 2 * np.exp(-t * 4) * 0.8).astype(np.float32)
# sea ambience under the beach scenes, quieter on the hit
amb = water(DUR) * 0.35; i0, i1 = int(F(1136) * SR), int(F(1150) * SR); amb[i0:i1] *= 0.2
place(sfx, amb, 0, 1.0)
for tt in (0.8, 4.5, 9.0, 13.0, 19.5, 26.5, 36.6, 39.0): place(sfx, gull(), tt, 0.7)
for f in (94, 194, 322, 409, 529, 599, 644, 749, 800, 848, 983, 1054): place(sfx, whoosh(0.5), F(f) - 0.2, 0.5)
place(sfx, splash(0.8), 0.1, 0.4)
for tt in (0.0, 1.4, 2.6, 3.9, 5.1, 6.0): place(sfx, splash(0.9) * 0.5, tt, 0.35)   # bow slapping the waves
place(sfx, whoosh(0.4), F(165), 0.4)                       # oar swung onto the shoulder
place(sfx, scrape(0.8), F(200), 0.6)                       # katana drawn
place(sfx, ting(), F(263), 0.45); place(sfx, ting(), F(281), 0.3)
for f in (352, 372, 392): place(sfx, hiss(), F(f), 0.6)    # steam of rage
place(sfx, thunk(200, 0.2), F(468), 0.5)                   # hourglass flipped
place(sfx, laugh(1.4, 240), F(505), 0.4); place(sfx, laugh(1.2, 300), F(510), 0.3); place(sfx, laugh(1.2, 200), F(516), 0.28)
place(sfx, snore(1.1), F(540), 0.3)
for f in range(648, 704, 18): place(sfx, thunk(150, 0.12), F(f), 0.25)     # pacing steps
for f in (660, 690, 720): place(sfx, hiss(), F(f), 0.4)
place(sfx, splash(1.0), F(906), 0.8); place(sfx, scrape(0.9) * 0.6, F(874), 0.5); place(sfx, thunk(60, 0.5), F(882), 0.5)
for f in range(922, 972, 18): place(sfx, thunk(140, 0.12), F(f), 0.22)
place(sfx, water(1.6) * np.linspace(0, 1, int(1.6 * SR)).astype(np.float32)[::-1], F(848), 0.5)
for f in range(1096, 1140, 11): place(sfx, thunk(130, 0.1), F(f), 0.3)    # running steps
place(sfx, slash(), F(1134), 0.9)
place(sfx, bang(0.8), F(1142), 0.4); place(sfx, thunk(90, 0.4), F(1142), 0.6)
place(sfx, ting(), F(1158), 0.4)                           # katana spinning off
place(sfx, thunk(70, 0.5), F(1168), 0.8); place(sfx, splash(0.6) * 0.3, F(1168), 0.6)  # the fall in the sand
place(sfx, thunk(300, 0.1), F(1172), 0.4)
voice = load_voice()
peak = np.abs(voice).max(); voice = voice / max(peak, 1e-6) * 0.85
ve = np.abs(voice); k = int(0.05 * SR)
ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.7 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
mix = voice + music * duck * 0.6 + sfx * duck * 0.4
mix = np.tanh(mix * 0.95) / np.tanh(0.95)
fade = int(0.05 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open("work/mix_raw.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
