"""Original fon musiqasi va tovush effektlari (sintez, litsenziya muammosi yo'q).
Foydalanish: python3 audio.py <ish_papka>"""
import os
import sys
import wave
import numpy as np
from scipy.signal import butter, sosfilt
from edl import S, END

SR = 48000
N = int(END * SR)
WORK = sys.argv[1]
rng = np.random.default_rng(7)


def note(n):  # MIDI -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)


def env(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def pad_chord(notes, dur, bright=1800):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for m in notes:
        for det in (-0.08, 0.0, 0.07):
            f = note(m + det)
            ph = rng.uniform(0, 1)
            x += 2 * ((t * f + ph) % 1) - 1  # saw
    x = lp(x, bright, 2) / (len(notes) * 3)
    return x * env(n, min(1.2, dur / 3), min(1.5, dur / 3))


# Bo'limlar: (boshlanish, tugash, akkordlar, akkord davomiyligi, puls, yorqinlik, balandlik)
Am, F, C, G, Dm, E = [57, 60, 64], [53, 57, 60], [48, 52, 55, 60], [55, 59, 62], [50, 53, 57], [52, 56, 59]
SECTIONS = [
    (0.0, 22.0, [Am, F, Am, E], 2.75, 1, 1400, 0.9),     # hook: keskin
    (22.0, 32.8, [Am, F, C, G], 2.7, 1, 1800, 0.8),
    (32.8, 74.4, [F, C, G, Am], 4.0, 0, 1500, 0.65),     # biografiya: iliq
    (74.4, 137.9, [Am, F, Dm, E], 3.2, 1, 1600, 0.75),   # match
    (137.9, 166.5, [Am, Am, F, E], 3.2, 2, 1300, 0.85),  # 13-partiya: eng keskin
    (166.5, 231.0, [C, G, Am, F], 3.2, 1, 2400, 0.8),    # g'alaba: yorqin
    (231.0, END, [F, C, G, C], 4.0, 0, 2200, 0.7),       # yakun
]
BPM = 96
music = np.zeros(N + SR * 6)
for (a, b, chords, cd, pulse, bright, vol) in SECTIONS:
    t = a
    k = 0
    while t < b:
        d = min(cd, b - t) + 0.8
        ch = chords[k % len(chords)]
        x = pad_chord(ch + [ch[0] - 12], d, bright) * vol
        i0 = int(t * SR)
        music[i0:i0 + len(x)] += x
        # bas
        n = len(x)
        tt = np.arange(n) / SR
        bass = np.sin(2 * np.pi * note(ch[0] - 24) * tt) * env(n, 0.05, 0.6) * 0.35 * vol
        music[i0:i0 + n] += bass
        t += cd
        k += 1
    if pulse:
        beat = 60 / BPM / (2 if pulse == 2 else 1)
        t = a
        while t < b - 0.1:
            n = int(0.35 * SR)
            tt = np.arange(n) / SR
            f = 55 * np.exp(-tt * 18) + 42
            kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * 0.55 * vol
            i0 = int(t * SR)
            music[i0:i0 + n] += kick
            # tick (soat)
            nt = int(0.03 * SR)
            tick = hp(rng.standard_normal(nt), 4000) * np.exp(-np.arange(nt) / SR * 160) * 0.12 * vol
            j = int((t + beat / 2) * SR)
            music[j:j + nt] += tick
            t += beat
music = music[:N]
# fade in/out
music[: int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))
music[-int(4 * SR):] *= np.linspace(1, 0, int(4 * SR))
music /= np.max(np.abs(music)) + 1e-9
music *= 0.5

# ---- SFX ----
sfx = np.zeros(N + SR * 3)


def add(x, t):
    i0 = int(t * SR)
    sfx[i0:i0 + len(x)] += x[: len(sfx) - i0]


def whoosh(t):
    n = int(0.7 * SR)
    tt = np.linspace(0, 1, n)
    x = rng.standard_normal(n)
    lo = bp(x, 300, 1500) * np.sin(np.pi * tt) ** 2
    hi = bp(x, 1500, 6000) * np.sin(np.pi * tt) ** 3
    add((lo * 0.5 + hi * 0.35) * 0.6, t - 0.35)


def impact(t):
    n = int(1.6 * SR)
    tt = np.arange(n) / SR
    f = 70 * np.exp(-tt * 4) + 30
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.2)
    crack = lp(rng.standard_normal(n), 2500) * np.exp(-tt * 25) * 0.5
    add((boom * 0.9 + crack) * 0.7, t)


def ticks(t, d):
    k = t
    while k < t + d:
        n = int(0.04 * SR)
        x = bp(rng.standard_normal(n), 2500, 7000) * np.exp(-np.arange(n) / SR * 120)
        add(x * 0.35, k)
        k += 0.5


for s in S:
    for fx in s["fx"]:
        if fx == "whoosh":
            whoosh(s["t"])
        elif fx == "impact":
            impact(s["t"])
        elif fx == "tick":
            ticks(s["t"], 5.5)
sfx = sfx[:N]
sfx /= np.max(np.abs(sfx)) + 1e-9
sfx *= 0.6


def save(name, x):
    st = np.stack([x, x], 1)
    st = np.clip(st, -1, 1)
    with wave.open(os.path.join(WORK, name), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


save("music.wav", music)
save("sfx.wav", sfx)
print("audio OK")
