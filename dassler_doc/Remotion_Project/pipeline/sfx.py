"""O'tish tovushlari (whoosh, pop, zarba) — tashqi fayllarsiz, shu yerda sintez qilinadi."""
import wave

import numpy as np

SR = 48000
_rng = np.random.default_rng(7)


def _noise(n):
    return _rng.standard_normal(n).astype(np.float32)


def _lowpass_sweep(x, f0, f1=None, sr=SR):
    """Vaqt bo'yicha chastotasi o'zgaradigan bir qutbli past chastota filtri (shamol/vush effekti).
    f0 massiv bo'lsa — har bir namuna uchun chastota."""
    n = len(x)
    if np.ndim(f0):
        f = np.asarray(f0, dtype=np.float64)
    else:
        f = np.geomspace(f0, f1, n)
    a = 1 - np.exp(-2 * np.pi * f / sr)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(n):  # n ~ 50k: tez yetarli
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def whoosh(dur=0.9, lo=180.0, hi=2600.0):
    """Havo "vush"i: markaziy chastotasi ko'tarilib-tushadigan polosali shovqin."""
    n = int(SR * dur)
    t = np.linspace(0, 1, n)
    bell = np.sin(np.pi * np.clip(t, 0, 1) ** 0.8)
    cut = lo * (hi / lo) ** bell
    x = _noise(n)
    y = _lowpass_sweep(x, cut) - _lowpass_sweep(x, cut * 0.3)
    y = _lowpass_sweep(y, cut * 1.6)  # yumshoqroq
    env = bell ** 2.2
    y = y * env
    return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)


def pop(freq=620.0):
    n = int(SR * 0.11)
    t = np.arange(n) / SR
    f = freq * np.exp(-t * 18) + freq * 0.45
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-t * 38) * (1 - np.exp(-t * 2500))
    y = np.sin(ph) * env + 0.15 * _noise(n) * np.exp(-t * 120)
    return y / (np.abs(y).max() + 1e-9)


def boom():
    n = int(SR * 0.9)
    t = np.arange(n) / SR
    f = 95 * np.exp(-t * 4) + 38
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    y += 0.35 * _lowpass_sweep(_noise(n), 900, 120) * np.exp(-t * 9)
    return y / (np.abs(y).max() + 1e-9)


def build_track(events, duration, path):
    """events: [(t, turi, kuch)] -> stereo WAV."""
    n = int(SR * (duration + 1.5))
    L = np.zeros(n, np.float32)
    R = np.zeros(n, np.float32)
    cache = {}
    for i, (t, kind, gain) in enumerate(events):
        key = kind if kind != "pop" else ("pop", i % 4)
        if key not in cache:
            if kind == "whoosh":
                cache[key] = whoosh(1.1)
            elif kind == "whoosh_short":
                cache[key] = whoosh(0.5, 300, 3200)
            elif kind == "boom":
                cache[key] = boom()
            else:
                cache[key] = pop(560 + 70 * (i % 4))
        s = cache[key] * gain
        # whoosh boshi kamera harakatidan biroz oldin eshitilsin
        start = int(SR * max(0.0, t - (0.15 if kind.startswith("whoosh") else 0.0)))
        end = min(n, start + len(s))
        if end <= start:
            continue
        pan = 0.5 + 0.35 * np.sin(i * 1.7)  # biroz chap-o'ng
        L[start:end] += s[: end - start] * (1 - pan) * 1.4
        R[start:end] += s[: end - start] * pan * 1.4
    peak = max(np.abs(L).max(), np.abs(R).max(), 1e-9)
    if peak > 0.98:
        L, R = L / peak * 0.98, R / peak * 0.98
    data = (np.stack([L, R], 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def plan_events(plan):
    ev = []
    for t0, t1, a, b, kind in plan.cam.segs:
        if kind == "fly":
            ev.append((t0, "whoosh", 0.9))
        elif kind == "crash":
            ev.append((t0, "whoosh", 1.0))
            ev.append((t1 - 0.05, "boom", 0.8))
    for c in plan.cards:
        ev.append((c["t"], "pop", 0.55))
        if c.get("park") is not None:
            ev.append((c["park"], "whoosh_short", 0.25))
    hook = plan.tl.get("hook") or {}
    for col in hook.get("collages", []):
        ev.append((col["t"], "boom" if col["t"] <= 0 else "whoosh_short", 0.7))
        ev.append((col["end"] - 0.25, "whoosh_short", 0.6))
    return sorted(ev)
