"""Synthesized music bed + SFX for "Telefon chiziqlari", mixed under the untouched voice."""
import numpy as np, subprocess, wave

SR = 48000
DUR = 1364 / 30
N = int(DUR * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR

def load_voice():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "work/ovoz.wav", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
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
def grind(d, f0=420):  # circular saw biting metal
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.05 * np.sin(2*np.pi*3*t)); ph = np.cumsum(f) / SR
    s = lp_fast((2 * np.mod(ph, 1) - 1).astype(np.float32), 3200) * 0.35 + hp_fast(noise(d), 3000) * (0.6 + 0.4 * np.sin(2*np.pi*46*t)) * 0.45
    return (s * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.12)).astype(np.float32)
def boing(d=0.45, f0=180):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * (1 + 0.5 * np.exp(-t * 6) * np.sin(2*np.pi*13*t)); return (np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 7) * 0.8).astype(np.float32)
def beep(f0, d=0.12):
    n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2*np.pi*f0*t) * np.minimum(1, t/0.008) * np.minimum(1, (d-t)/0.02) * 0.6).astype(np.float32)
def clang(d=1.4):
    n = int(d * SR); t = np.arange(n) / SR; return (sum(np.sin(2*np.pi*f*t) * np.exp(-t*k) for f, k in [(196, 3), (311, 4), (523, 5), (817, 7), (1290, 9)]) * 0.35).astype(np.float32)
def steam(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR; return (hp_fast(noise(d), 3500) * np.minimum(1, t/0.05) * np.exp(-t*6) * 0.5).astype(np.float32)

music = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32); beat = 60 / 112
for b in range(int(DUR / beat) + 1):
    t = b * beat; fr = t * 30; prog = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])][(b // 4) % 4]
    if 707 <= fr < 734 or 1036 <= fr < 1052: continue  # breath before the slam and the "no internet" gag
    dark = 734 <= fr < 1078; happy = fr >= 1150; g = 0.6 if dark else 1.0; tr = -5 if dark else (3 if happy else 0)
    place(music, pluck(midi(prog[0] + tr + (0 if b % 2 == 0 else 7)), 0.35, 0.4), t, 0.36 * g)
    place(music, drum("kick" if b % 2 == 0 else "snare"), t, (0.4 if b % 2 == 0 else 0.2) * g)
    for k, off in ((0, 0.25), (1, 0.5), (2, 0.75)): place(music, pluck(midi(prog[1][(b + k) % 3] + 12 + tr), 0.18, 0.6), t + off * beat, 0.13 * (0.7 if dark else 1))
    if happy: place(music, dink(midi(prog[1][b % 3] + 27), 0.3), t, 0.07)
SHOTS = [42, 66, 125, 194, 257, 298, 371, 445, 523, 584, 656, 707, 766, 836, 859, 950, 1004, 1079, 1150, 1195, 1246, 1302, 1338]
for f in SHOTS: place(sfx, whoosh(0.42), F(f) - 0.17, 0.45)
place(sfx, snap(), 0.0, 0.6); place(sfx, grind(1.45), 0.0, 0.42); place(sfx, laugh(0.9, 190), F(10), 0.25); place(sfx, ting(), F(56), 0.4)
for f in (70, 84, 98, 112): place(sfx, ting(), F(f), 0.22)
for c in (143, 157, 168, 181): place(sfx, grind(0.34, 500), F(c - 6), 0.42); place(sfx, clang(0.5), F(c), 0.4)
for i, f in enumerate((213, 224, 235, 246)): place(sfx, whoosh(0.22), F(f - 6), 0.35); place(sfx, pop(), F(f), 0.9); place(sfx, dink(780 * 2 ** (i / 6), 0.3), F(f), 0.25)
place(sfx, thunk(75, 0.45), F(274), 1.2); place(sfx, crash(0.4), F(274), 0.25)
for f in range(302, 366, 12): place(sfx, steam(), F(f), 0.35)
place(sfx, slide(0.4, 260, 190), F(300), 0.35); place(sfx, thunk(90, 0.3), F(335), 0.8); place(sfx, creak(0.4, 110), F(337), 0.3)
for f in (373, 381, 390): place(sfx, ting(), F(f), 0.3)
place(sfx, slide(1.35, 1150, 320), F(400), 0.4); place(sfx, whoosh(1.3), F(400), 0.5); place(sfx, boing(), F(441), 0.5)
for f in (452, 467): place(sfx, snap(), F(f), 0.6); place(sfx, boing(0.4, 140), F(f + 1), 0.6)
place(sfx, slide(0.7, 420, 170), F(480), 0.4); place(sfx, creak(0.5, 100), F(486), 0.3)
place(sfx, cheer(1.8), F(524), 0.22); place(sfx, pop(), F(537), 0.8); place(sfx, bell(0.4), F(540), 0.35)
for f in (548, 561): place(sfx, squeak(0.14, 700, 1100), F(f), 0.5)
place(sfx, laugh(1.0, 270), F(556), 0.3)
steps(586, 654, 7, 0.22)
for f in (602, 620, 638): place(sfx, slide(0.3, 500, 1300), F(f - 4), 0.2); place(sfx, ting(), F(f), 0.25)
place(sfx, pop(), F(661), 0.7); place(sfx, dink(1050, 0.4), F(664), 0.25); place(sfx, ting(), F(689), 0.35)
place(sfx, slide(0.45, 1300, 260), F(721), 0.35); place(sfx, crash(1.3), F(734), 0.3); place(sfx, sting(), F(734), 0.25); place(sfx, clang(1.6), F(734), 0.45); place(sfx, thunk(48, 0.7), F(732), 1.0)
for i, h in enumerate((772, 780, 787, 795, 803, 812, 820, 828)): place(sfx, whoosh(0.25), F(h - 7), 0.25); place(sfx, clang(0.45), F(h), 0.5); place(sfx, boing(0.4, 210 + 25 * (i % 4)), F(h), 0.55); place(sfx, slide(0.4, 700, 250), F(h + 7), 0.12)
place(sfx, slide(0.35, 330, 620), F(840), 0.3)
for f in range(868, 900, 6): place(sfx, squeak(0.15, 300 + 4 * (f - 868), 420 + 4 * (f - 868)), F(f), 0.35)
for f in (902, 926): place(sfx, pop(), F(f), 1.0); place(sfx, snap(), F(f), 0.6); place(sfx, slide(0.4, 400, 1200), F(f), 0.25)
place(sfx, clang(0.7), F(931), 0.4)
for k in range(3): place(sfx, beep(620, 0.13), F(962 + k * 12), 0.4)
place(sfx, slide(0.4, 500, 220), F(985), 0.3)
steps(1006, 1078, 4, 0.2)
for k in range(8): place(sfx, tick(k), F(1006 + k * 4), 0.18)
place(sfx, beep(300, 0.18), F(1036), 0.8); place(sfx, beep(220, 0.35), F(1043), 0.8)
place(sfx, ting(), F(1084), 0.35); place(sfx, ting(), F(1098), 0.3); place(sfx, pop(), F(1113), 1.0); place(sfx, slide(0.3, 1100, 300), F(1113), 0.4); place(sfx, thunk(80, 0.4), F(1127), 1.3); place(sfx, scrape(0.4), F(1134), 0.25)
for f in (1158, 1176): place(sfx, ting(), F(f), 0.4)
place(sfx, whoosh(0.9), F(1174), 0.7); pad(F(1195), F(1246), [midi(63), midi(67), midi(70), midi(75)], 0.05, 1500)
for i in range(16): place(sfx, dink(523 * 2 ** ([0, 4, 7, 12, 7, 4, 9, 12][i % 8] / 12), 0.35), F(1246 + i * 5), 0.26); place(sfx, pop(), F(1246 + i * 5), 0.25)
place(sfx, cheer(1.3), F(1302), 0.35)
for i in range(6): place(sfx, dink(1047 * 2 ** ([0, 4, 7, 12, 16, 19][i] / 12), 0.35), F(1338 + i * 3), 0.24)
place(sfx, brass([midi(51), midi(63), midi(67), midi(70)], 0.7), DUR - 0.75, 0.3)
voice = load_voice()  # narration goes in untouched (gain 1.0, no processing)
k = int(0.05 * SR); ve = np.convolve(np.abs(voice), np.ones(k) / k, "same"); duck = 1 - 0.55 * np.clip(ve / max(ve.max() * 0.25, 1e-6), 0, 1)
bed = music * duck * 0.62 + np.tanh(sfx * 0.9) * 0.30 * (0.5 + 0.5 * duck)
fade = int(0.05 * SR); bed[-fade:] *= np.linspace(1, 0, fade)
room = np.maximum(0.95 - np.abs(voice), 0); bed = np.clip(bed, -room, room)  # only the bed gives way on peaks
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()))
print("voice peak %.3f, voice over bed %.1f dB" % (np.abs(voice).max(), db(voice) - db(bed)))
w8 = [db(voice[a:a + SR // 2]) - db(bed[a:a + SR // 2]) for a in range(0, N - SR // 2, SR // 2)]; print("worst half-seconds (s, dB):", sorted([(round(float(d), 1), i / 2) for i, d in enumerate(w8)])[:8])
pcm = (np.clip(voice + bed, -1, 1) * 32767).astype(np.int16)
with wave.open("work/mix.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok", len(pcm) / SR)
