#!/usr/bin/env python3
"""ovoz-effektlari.py — ovoz effektlari va fon musiqasini NOLDAN sintez qiladi (mualliflik huquqi muammosi yo'q).

Yaratiladigan fayllar (remotion/public/sfx/):
  whoosh.wav      — sahna o'tishi / xarita uchishi (filtrlangan shovqin supurgisi)
  whoosh-qisqa.wav— tez o'tish (whip)
  pop.wav         — kartochka/yorliq paydo bo'lishi
  zarba.wav       — sarlavha, muhim fakt (past chastotali "boom")
  tik.wav         — raqam hisoblagichi, vaqt chizig'i nuqtasi
  riser.wav       — kulminatsiyadan oldin kuchayib boruvchi tovush
  chaqnash.wav    — oq chaqnash o'tishi uchun yorqin "shimmer"

Fon musiqasi (--musiqa SONIYA): hujjatli film uslubidagi sokin, sirli "ambient" — minor akkordlar,
past puls, yengil arpedjio. Chiqish: <chiqish>/musiqa.wav (yoki --musiqa-fayl).

Ishlatish:
  python3 ovoz-effektlari.py                      # faqat SFX
  python3 ovoz-effektlari.py --musiqa 95 --musiqa-fayl loyiha/musiqa.wav --tempo 84
"""
from __future__ import annotations

import argparse
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

from _umumiy import REMOTION_DIR

SR = 44100
RNG = np.random.default_rng(7)


def yoz(yol: Path, x: np.ndarray, stereo: bool = True) -> None:
    yol.parent.mkdir(parents=True, exist_ok=True)
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1 and stereo:
        x = np.stack([x, x], axis=1)
    peak = np.max(np.abs(x)) + 1e-9
    x = x / peak * 0.89  # -1 dBFS
    d = (x * 32767).astype(np.int16)
    with wave.open(str(yol), "wb") as w:
        w.setnchannels(d.shape[1] if d.ndim == 2 else 1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(d.tobytes())


def t_(sek: float) -> np.ndarray:
    return np.arange(int(sek * SR)) / SR


def lowpass(x: np.ndarray, fc: np.ndarray | float) -> np.ndarray:
    """Bir qutbli o'zgaruvchan past chastota filtri."""
    fc = np.broadcast_to(np.asarray(fc, float), x.shape)
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def bandpass(x, fc, q=1.0):
    return lowpass(x, fc * (1 + 0.5 / q)) - lowpass(x, fc * (1 - 0.5 / q) if np.isscalar(fc) else fc * 0.5)


def konvert(n: int, hujum: float, susayish: float) -> np.ndarray:
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(hujum, 1e-4)) * np.exp(-np.maximum(0, t - hujum) / max(susayish, 1e-4))
    return e


# ------------------------------------------------------------------ SFX

def whoosh(dav=1.1, past=300, yuqori=4200):
    t = t_(dav)
    n = RNG.standard_normal(len(t))
    # chastota supurgisi: past -> yuqori -> past
    s = np.sin(np.pi * t / dav) ** 1.5
    fc = past + (yuqori - past) * s
    y = lowpass(n, fc) - lowpass(n, fc * 0.35)
    y *= s ** 1.2
    # stereo panorama chapdan o'ngga
    pan = t / dav
    return np.stack([y * (1 - 0.6 * pan), y * (0.4 + 0.6 * pan)], axis=1)


def pop():
    t = t_(0.18)
    f = 900 * np.exp(-t * 18) + 420
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * konvert(len(t), 0.002, 0.045)
    klik = RNG.standard_normal(len(t)) * konvert(len(t), 0.0005, 0.004) * 0.3
    return y + klik


def zarba():
    t = t_(1.8)
    f = 110 * np.exp(-t * 6) + 38
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * konvert(len(t), 0.004, 0.55)
    n = lowpass(RNG.standard_normal(len(t)), 900) * konvert(len(t), 0.001, 0.08) * 0.8
    return np.tanh((y + n) * 1.6)


def tik():
    t = t_(0.06)
    return np.sin(2 * np.pi * 2400 * t) * konvert(len(t), 0.0005, 0.012) + \
        RNG.standard_normal(len(t)) * konvert(len(t), 0.0003, 0.003) * 0.4


def riser(dav=2.5):
    t = t_(dav)
    n = RNG.standard_normal(len(t))
    fc = 200 + 6000 * (t / dav) ** 2
    y = lowpass(n, fc) * (t / dav) ** 2
    ton = np.sin(2 * np.pi * np.cumsum(110 + 330 * (t / dav) ** 2) / SR) * (t / dav) ** 3 * 0.4
    return y + ton


def chaqnash():
    t = t_(0.9)
    y = sum(np.sin(2 * np.pi * f * t + RNG.uniform(0, 6)) for f in (2093, 2637, 3136, 4186)) / 4
    return y * konvert(len(t), 0.01, 0.25) + lowpass(RNG.standard_normal(len(t)), 8000) * konvert(len(t), 0.002, 0.05) * 0.3


# ------------------------------------------------------------------ musiqa

NOTA = {"A": 220.0, "B": 246.94, "C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23, "G": 392.0}


def akkord(ildiz: str, minor: bool) -> list[float]:
    f = NOTA[ildiz]
    return [f / 2, f, f * (2 ** ((3 if minor else 4) / 12)), f * 2 ** (7 / 12)]


def musiqa(dav: float, tempo: float = 84) -> np.ndarray:
    """Sokin hujjatli film foni: Am – F – C – G (har biri 2 takt), past puls va arpedjio."""
    progressiya = [("A", True), ("F", False), ("C", False), ("G", False)]
    takt = 4 * 60 / tempo
    n = int(dav * SR)
    L = np.zeros(n)
    R = np.zeros(n)
    t_all = np.arange(n) / SR
    blok = 2 * takt
    i = 0
    while i * blok < dav + blok:
        ildiz, mn = progressiya[i % 4]
        b0 = int(i * blok * SR)
        dl = int((blok + 1.5) * SR)  # akkordlar bir-biriga o'tadi
        if b0 >= n:
            break
        seg = np.arange(min(dl, n - b0)) / SR
        env = np.minimum(1, seg / 1.2) * np.minimum(1, np.maximum(0, (blok + 1.5 - seg)) / 1.5)
        for k, f in enumerate(akkord(ildiz, mn)):
            for det, side in ((-0.12, 0), (0.12, 1)):
                faza = RNG.uniform(0, 6.28)
                # yumshoq "pad": asosiy + oktava harmonikalari, sekin vibrato
                v = (np.sin(2 * np.pi * (f + det) * seg + faza + 0.3 * np.sin(2 * np.pi * 0.2 * seg))
                     + 0.35 * np.sin(2 * np.pi * 2 * (f + det) * seg + faza)
                     + 0.12 * np.sin(2 * np.pi * 3 * (f + det) * seg))
                v *= env * (0.16 if k == 0 else 0.1)
                (L if side == 0 else R)[b0:b0 + len(seg)] += v
        # arpedjio (8-lik notalar), past balandlikda
        akk = akkord(ildiz, mn)[1:] + [akkord(ildiz, mn)[1] * 2]
        sakkiz = takt / 8
        for j in range(int(blok / sakkiz)):
            s0 = b0 + int(j * sakkiz * SR)
            if s0 >= n:
                break
            ln = min(int(0.6 * SR), n - s0)
            tt = np.arange(ln) / SR
            f = akk[(j * 3) % len(akk)] * 2
            nota = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) * 0.05
            pan = 0.5 + 0.35 * np.sin(j)
            L[s0:s0 + ln] += nota * (1 - pan)
            R[s0:s0 + ln] += nota * pan
        i += 1
    # past puls (har chorakda), "yurak urishi"
    chorak = 60 / tempo
    for k in range(int(dav / chorak)):
        s0 = int(k * chorak * SR)
        ln = min(int(0.35 * SR), n - s0)
        tt = np.arange(ln) / SR
        kuch = 1.0 if k % 4 == 0 else 0.55
        p = np.sin(2 * np.pi * (55 * np.exp(-tt * 9) + 42) * tt) * np.exp(-tt * 9) * 0.22 * kuch
        L[s0:s0 + ln] += p
        R[s0:s0 + ln] += p
    # umumiy yumshatish va oxirida so'nish
    L = lowpass(L, 5200)
    R = lowpass(R, 5200)
    fade = np.minimum(1, t_all / 2.0) * np.minimum(1, (dav - t_all) / 3.0).clip(0, 1)
    return np.stack([np.tanh(L * 1.1) * fade, np.tanh(R * 1.1) * fade], axis=1)


def main() -> None:
    p = argparse.ArgumentParser(description="SFX va fon musiqasini sintez qilish")
    p.add_argument("--chiqish", type=Path, default=REMOTION_DIR / "public" / "sfx")
    p.add_argument("--musiqa", type=float, default=0, help="fon musiqasi davomiyligi (soniya), 0 — yaratilmaydi")
    p.add_argument("--musiqa-fayl", type=Path, default=None)
    p.add_argument("--tempo", type=float, default=84)
    a = p.parse_args()

    effektlar = {
        "whoosh.wav": whoosh(), "whoosh-qisqa.wav": whoosh(0.45, 600, 6000), "pop.wav": pop(),
        "zarba.wav": zarba(), "tik.wav": tik(), "riser.wav": riser(), "chaqnash.wav": chaqnash(),
    }
    for nom, x in effektlar.items():
        yol = a.chiqish / nom
        if not yol.exists():
            yoz(yol, x)
        print(f"  {yol}")
    if a.musiqa > 0:
        yol = a.musiqa_fayl or (a.chiqish.parent / "musiqa.wav")
        print(f"  Musiqa sintez qilinmoqda: {a.musiqa:.0f} s, {a.tempo} BPM ...")
        yoz(yol, musiqa(a.musiqa, a.tempo))
        print(f"  {yol}")


if __name__ == "__main__":
    main()
