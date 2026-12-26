"""Synthesized music bed + SFX for "Mitti teshik". The voice is added untouched (only a constant gain).
usage: python3 audio.py voice.wav out.wav"""
import sys, numpy as np, subprocess, wave

SR = 48000
DUR = 1260 / 30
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
def drill(d=1.0, f0=170):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.25 * np.minimum(1, t / 0.15)) + 6 * np.sin(2 * np.pi * 31 * t); ph = np.cumsum(f) / SR
    return (lp_fast((np.mod(ph, 1) - 0.5).astype(np.float32) + 0.5 * (np.mod(ph * 3.01, 1) - 0.5).astype(np.float32) + noise(d) * 0.12, 3200) * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.12)).astype(np.float32)
def honk(f0=370, d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return (lp_fast((np.sign(np.sin(2*np.pi*f0*t)) + np.sign(np.sin(2*np.pi*f0*1.26*t))).astype(np.float32), 1800) * np.minimum(1, t/0.02) * np.minimum(1, (d-t)/0.05) * 0.35).astype(np.float32)
def wind(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; a = lp_fast(noise(d), 700) - lp_fast(noise(d), 250)
    return (a * (0.6 + 0.4*np.sin(2*np.pi*1.7*t)) * np.sin(np.pi*t/d) * 1.6).astype(np.float32)
def zap(d=0.5): return slide(d, 1900, 120) + hp_fast(noise(d), 2500) * np.exp(-np.arange(int(d*SR))/SR*14) * 0.4

music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 108
# bouncy curious groove; sneaky half-time while the secret is revealed; bright major at the end
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30
    prog = [(50, [62, 65, 69]), (46, [58, 62, 65]), (53, [60, 65, 69]), (48, [60, 64, 67])][(b // 4) % 4]
    sneaky = 665 <= fr < 808; end = fr >= 1124; tr = -12 if sneaky else (2 if end else 0)
    if 354 <= fr < 376 or 1088 <= fr < 1098: continue
    place(music, pluck(midi(prog[0] + tr - (0 if b % 2 == 0 else -7)), 0.4, 0.35), t, 0.36)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.36 if b % 2 == 0 else 0.15) * (0.4 if sneaky else 1))
    for j, k in enumerate((0, 0.25, 0.5, 0.75) if not sneaky else (0.5,)): place(music, pluck(midi(prog[1][(b * 2 + j) % 3] + 12 + (2 if end else 0)), 0.14, 0.55), t + k * beat, 0.10 if j else 0.13)
pad(F(701), F(808), [midi(38), midi(45), midi(53)], 0.10)
for f in [58, 112, 199, 239, 292, 342, 392, 481, 536, 582, 629, 665, 701, 732, 808, 868, 931, 988, 1061, 1124, 1172, 1208]: place(sfx, whoosh(0.4), F(f) - 0.16, 0.45)
# 1 hook: drill on glass
place(sfx, drill(1.85), 0, 0.42); place(sfx, crash(0.6), 0.02, 0.35)
for f in (6, 17, 30, 44): place(sfx, dink(2300 + 90 * (f % 5), 0.25), F(f), 0.14)
for i, f in enumerate((62, 72, 83, 95, 104)): place(sfx, ting(), F(f), 0.22)
place(sfx, squeak(0.25, 900, 1300), F(76), 0.12); place(sfx, squeak(0.25, 900, 1300), F(92), 0.12)
place(sfx, slide(0.6, 1400, 700), F(132), 0.2); place(sfx, ting(), F(151), 0.35); place(sfx, snap(), F(186), 0.9); place(sfx, crash(0.5), F(187), 0.5); place(sfx, pop(), F(189), 0.6)
for f in (212, 226): place(sfx, thunk(120, 0.25), F(f), 0.9); place(sfx, pop(), F(f), 0.4)
place(sfx, thunk(70, 0.4), F(240), 0.7); place(sfx, squeak(0.8, 1300, 2100), F(260), 0.14); place(sfx, hp_fast(noise(1.0), 2500) * np.exp(-np.arange(SR) / SR * 2.2).astype(np.float32), F(260), 0.22)
for f in range(294, 354, 9): place(sfx, scrape(0.28), F(f), 0.2)
place(sfx, slide(0.55, 500, 1500), F(356), 0.4); place(sfx, pop(), F(356), 0.7); place(sfx, crash(0.7), F(374), 0.7); place(sfx, thunk(65, 0.45), F(374), 1.2); place(sfx, wobble(0.5, 900, 1100), F(377), 0.14)
for i in range(9): place(sfx, dink(420 + (i * 71) % 260, 0.14), F(404 + i * 4), 0.2)
place(sfx, leaves(1.0), F(398), 0.25); place(sfx, splash(1.0), F(424), 0.8); w = water(1.85); w *= np.minimum(1, np.arange(len(w))[::-1] / SR / 0.2); place(sfx, w.astype(np.float32), F(425), 0.5)
place(sfx, cheer(1.7), F(482), 0.22)
for i in range(6): place(sfx, pop(), F(484 + i * 7), 0.25)
for i in range(6): place(sfx, thunk(150 if i % 2 else 210, 0.12), F(537 + i * 7.5), 0.4); place(sfx, tick(i), F(540 + i * 7.5), 0.18)
place(sfx, bell(0.35), F(556), 0.2)
for i in range(4): place(sfx, thunk(260, 0.1), F(588 + i * 12), 0.55); place(sfx, dink(900, 0.15), F(588 + i * 12), 0.12)
for i in range(3): place(sfx, squeak(0.12, 1500, 2000), F(636 + i * 15), 0.12); place(sfx, dink(1700, 0.2), F(636 + i * 15), 0.14)
place(sfx, slide(1.1, 200, 900), F(667), 0.18); place(sfx, whoosh(1.1), F(701), 1.0); place(sfx, sting(), F(732), 0.35); place(sfx, pop(), F(741), 0.4)
place(sfx, creak(0.4, 120), F(752), 0.35); place(sfx, thunk(70, 0.4), F(765), 0.9); place(sfx, ting(), F(766), 0.5); place(sfx, brass([midi(50), midi(57), midi(62), midi(65)], 0.9), F(766), 0.35)
# street
for f, p in ((810, 370), (819, 330), (838, 440), (858, 300)): place(sfx, honk(p), F(f), 0.42)
place(sfx, rumble(2.2), F(808), 0.4)
for i in range(3): place(sfx, pop(), F(820 + i * 9), 0.4)
for i in range(12): place(sfx, dink(700 + 60 * (i % 5), 0.16), F(870 + i * 5), 0.14)
place(sfx, pop(), F(961), 0.7); place(sfx, ting(), F(966), 0.35)
for f, p in ((990, 390), (1006, 330), (1013, 440)): place(sfx, honk(p), F(f), 0.45)
place(sfx, wind(1.3), F(1022), 0.7)
for f in (1010, 1017, 1024, 1031, 1036, 1040, 1046): place(sfx, slide(0.28, 500, 1700), F(f), 0.18); place(sfx, pop(), F(f + 9), 0.4)
place(sfx, thunk(90, 0.35), F(1051), 0.9)
for i in range(4): place(sfx, squeak(0.2, 420, 300), F(1064 + i * 4), 0.3)
place(sfx, thunk(80, 0.35), F(1089), 1.1); place(sfx, zap(), F(1091), 0.6)
for i in range(4): place(sfx, pop(), F(1097 + i * 2), 0.8)
place(sfx, ting(), F(1106), 0.35); place(sfx, dink(1047), F(1126), 0.2); place(sfx, dink(1319), F(1131), 0.2)
place(sfx, honk(350), F(1173), 0.3); place(sfx, wobble(0.4, 500, 1100), F(1177), 0.3)
for i in range(4): place(sfx, dink(500, 0.12), F(1184 + i * 6), 0.2)
for i in range(6): place(sfx, dink(784 * 2 ** (i * 2 / 12), 0.3), F(1210 + i * 4), 0.14)
place(sfx, ting(), F(1238), 0.45); place(sfx, brass([midi(52), midi(59), midi(64), midi(68)], 0.7), DUR - 0.75, 0.3)
voice = load_voice()
# the voice itself is never compressed or limited: the bed ducks under it and is kept below the headroom that is left
ve = np.abs(voice); k = int(0.05 * SR); ve = np.convolve(ve, np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * duck * 0.54 + sfx * (0.55 + 0.45 * duck) * 0.36
bed = np.tanh(bed * 1.6) / 1.6
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
room = np.maximum(0, 0.97 - np.abs(voice)); bed = np.clip(bed, -room, room)
rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9); sp = ve > ve.max() * 0.1
print("voice rms %.1f dB, bed under voice %.1f dB, peak voice %.3f, peak mix %.3f" % (rms(voice[sp]), rms(bed[sp]), np.abs(voice).max(), np.abs(voice + bed).max()))
pcm = (np.clip((voice + bed) * float(sys.argv[3] if len(sys.argv) > 3 else 1), -1, 1) * 32767).astype(np.int16)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
