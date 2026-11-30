"""Original music bed + SFX (procedurally synthesized, no third-party samples)."""
import numpy as np, wave, sys
SR = 48000; DUR = 281.16 + 0.5
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)

def write(name, x):
    x = np.clip(x, -1, 1)
    st = (np.stack([x[0], x[1]], 1) * 32767).astype('<i2') if x.ndim == 2 else (x * 32767).astype('<i2')
    with wave.open(name, 'wb') as w:
        w.setnchannels(2 if x.ndim == 2 else 1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())

def env_curve(points):
    xs, ys = zip(*points); return np.interp(t, xs, ys)

def lp(x, a):  # one-pole lowpass
    y = np.empty_like(x); acc = 0.0
    for i in range(0, len(x), 1):
        pass
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)

# intensity over time (narrative arc)
I = env_curve([(0, 1.0), (11, 0.9), (12, 0.55), (26, 0.6), (32, 0.45), (92, 0.5), (108, 0.45), (132, 0.6), (154, 0.8),
               (160, 1.0), (172, 0.7), (190, 0.55), (212, 0.6), (233, 0.55), (253, 0.7), (268, 0.75), (281.6, 0.0)])

BPM = 112; beat = 60 / BPM
# chord progression Am - F - C - G (4 beats each)
roots = [110.0, 87.31, 130.81, 98.0]
chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63], [196.0, 246.94, 293.66]]
bar = 4 * beat
idx = ((t // bar) % 4).astype(int)

music = np.zeros(N)
# sub drone
r = np.array(roots)[idx]
ph = 2 * np.pi * np.cumsum(r / 2) / SR
music += 0.22 * np.sin(ph) + 0.06 * np.sin(2 * ph)
# pad: detuned saws softened
pad = np.zeros(N)
for v in range(3):
    f = np.array([c[v] for c in chords])[idx]
    for det in (-0.12, 0.12):
        phs = np.cumsum((f + det) / SR)
        saw = 2 * (phs % 1) - 1
        pad += saw
from scipy.signal import butter, sosfilt
sos = butter(2, 900, 'low', fs=SR, output='sos')
pad = sosfilt(sos, pad) * 0.035
music += pad
# chess-clock pulse: short ticks on 8ths
step = beat / 2
pos = (t % step) / step
tick_env = np.exp(-pos * 40)
acc = ((t // step) % 2 == 0) * 0.5 + 0.5
noise = rng.standard_normal(N)
sos_h = butter(2, 3500, 'high', fs=SR, output='sos')
ticks = sosfilt(sos_h, noise) * tick_env * acc * 0.10
# kick on beats (only when intense)
bpos = (t % beat)
kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-bpos * 30)) * bpos) * np.exp(-bpos * 9) * 0.45
music = music * (0.6 + 0.4 * I) + ticks * I + kick * np.clip((I - 0.55) * 2.2, 0, 1)
# arpeggio for drama
arp_notes = np.array([c for c in chords])
an = arp_notes[idx, ((t // step) % 3).astype(int)] * 2
apos = (t % step)
arp = np.sin(2 * np.pi * np.cumsum(an) / SR) * np.exp(-apos * 10) * 0.06
music += arp * np.clip((I - 0.5) * 2, 0, 1)

# ---- SFX ----
sfx = np.zeros(N)
def add(at, sig, g=1.0):
    i = int(at * SR); j = min(N, i + len(sig)); sfx[i:j] += sig[:j - i] * g

def whoosh(d=0.55):
    n = int(d * SR); x = rng.standard_normal(n); tt = np.arange(n) / n
    env = np.sin(np.pi * tt) ** 2
    out = np.zeros(n); seg = 512
    for s in range(0, n, seg):
        fc = 300 + 5000 * (tt[s] ** 1.5)
        so = butter(2, [max(80, fc * 0.6), min(SR / 2 - 100, fc * 1.4)], 'band', fs=SR, output='sos')
        out[s:s + seg] = sosfilt(so, x[s:s + seg])
    return out * env * 0.5

def impact(d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (40 + 80 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 3.2)
    crack = rng.standard_normal(n) * np.exp(-tt * 30) * 0.4
    return (boom + crack) * 0.8

def clock_tick():
    n = int(0.06 * SR); tt = np.arange(n) / SR
    return sosfilt(sos_h, rng.standard_normal(n)) * np.exp(-tt * 120) * 0.6

cuts = [4.98, 7.36, 11.4, 26.2, 32.6, 38.5, 54.9, 61.85, 70.3, 92.8, 108.2, 124.7, 132.3, 154.3, 172.9, 178.9, 190.8, 202.9,
        212.1, 233.8, 253.1, 261.26, 268.0]
for c in cuts: add(c - 0.3, whoosh(), 0.35)
for at, g in [(0.35, 0.9), (3.75, 1.0), (160.5, 1.0), (162.2, 0.7), (170.4, 0.8), (106.0, 0.6), (209.4, 0.6), (279.18, 0.6)]:
    add(at, impact(), g)
for k in range(int((160.4 - 156.9) / 0.5)):
    add(156.9 + k * 0.5, clock_tick(), 0.5)

# riser into game-5 turning point
n = int(3.0 * SR); tt = np.arange(n) / n
riser = sosfilt(butter(2, 2000, 'high', fs=SR, output='sos'), rng.standard_normal(n)) * tt ** 2 * 0.25
add(157.5, riser)

# fade
fade = np.clip(np.minimum(t / 0.3, (DUR - 0.3 - t) / 2.5), 0, 1)
music *= fade
music /= np.max(np.abs(music)) + 1e-9
music *= 0.8
sfx /= np.max(np.abs(sfx)) + 1e-9
sfx *= 0.8
# stereo widen pad a bit
write('music.wav', np.stack([music, np.roll(music, 240)]))
write('sfx.wav', np.stack([sfx, sfx]))
print('ok')
