"""Sound design, generated from scratch (no copyrighted music or samples).

  * Ambient documentary score: slow minor-key pads, sub bass, soft pulse, shimmer.
  * Whooshes for transitions, impacts, risers for map zooms, pops for cards, ticks for counters.
  * Mix: voice stays dominant; the music is ducked under speech (sidechain) and the
    result is loudness-normalised for YouTube/Instagram (-14 LUFS).
"""

import subprocess
import wave

import numpy as np

SR = 44100


def _write_wav(path, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    data = (x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


def _fft_filter(x, lo=None, hi=None):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 4)
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(X * g, n)


def _reverb(x, seconds=2.8, mix=0.35, seed=1):
    rng = np.random.default_rng(seed)
    n = int(SR * seconds)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir = _fft_filter(ir, hi=5000)
    ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    size = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x)]
    return x * (1 - mix) + wet * mix * 2.2


def _note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def music(duration, seed=7, bpm=70):
    """Ambient score of the requested length (stereo float array)."""
    rng = np.random.default_rng(seed)
    n = int((duration + 3) * SR)
    t = np.arange(n) / SR
    L = np.zeros(n)
    R = np.zeros(n)
    # Am - F - C - G (and a darker variant), 8 beats per chord.
    progs = [[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62],
             [57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]
    bass = [45, 41, 36, 43, 45, 41, 38, 40]
    chord_len = 8 * 60 / bpm
    k = 0
    pos = 0.0
    while pos < duration + 3:
        s0 = int(pos * SR)
        ln = int((chord_len + 2.0) * SR)
        seg_t = np.arange(min(ln, n - s0)) / SR
        if len(seg_t) == 0:
            break
        env = np.minimum(1, seg_t / 1.6) * np.minimum(1, np.maximum(0, (chord_len + 2.0 - seg_t) / 2.0))
        pad_l = np.zeros(len(seg_t))
        pad_r = np.zeros(len(seg_t))
        for m in progs[k % len(progs)]:
            f = _note(m)
            for det, pan in ((-0.12, 0.8), (0.0, 0.5), (0.12, 0.2)):
                ff = f * 2 ** (det / 12)
                ph = rng.uniform(0, 6.28)
                # additive "warm saw": a few harmonics with roll-off
                w = sum(np.sin(2 * np.pi * ff * h * seg_t + ph * h) / h ** 1.6 for h in range(1, 6))
                pad_l += w * pan
                pad_r += w * (1 - pan)
        lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * seg_t + k)
        pad_l *= env * lfo * 0.05
        pad_r *= env * lfo * 0.05
        b = np.sin(2 * np.pi * _note(bass[k % len(bass)] - 12) * seg_t) * env * 0.16
        L[s0:s0 + len(seg_t)] += pad_l + b
        R[s0:s0 + len(seg_t)] += pad_r + b
        # shimmer: sparse high notes
        for j in range(4):
            st = rng.uniform(0, chord_len)
            m = progs[k % len(progs)][rng.integers(0, 3)] + 24
            i0 = s0 + int(st * SR)
            ln2 = min(int(3.0 * SR), n - i0)
            if ln2 <= 0:
                continue
            tt = np.arange(ln2) / SR
            tone = np.sin(2 * np.pi * _note(m) * tt) * np.exp(-tt * 1.6) * 0.035
            pan = rng.uniform(0.2, 0.8)
            L[i0:i0 + ln2] += tone * pan
            R[i0:i0 + ln2] += tone * (1 - pan)
        pos += chord_len
        k += 1
    # soft pulse (heartbeat-like low drum) every 2 beats, after the intro
    beat = 60 / bpm
    for bt in np.arange(chord_len, duration + 2, beat * 2):
        i0 = int(bt * SR)
        ln2 = min(int(0.5 * SR), n - i0)
        if ln2 <= 0:
            break
        tt = np.arange(ln2) / SR
        freq = 52 + 40 * np.exp(-tt * 30)
        kick = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-tt * 9) * 0.22
        L[i0:i0 + ln2] += kick
        R[i0:i0 + ln2] += kick
    L = _reverb(L, mix=0.4, seed=seed)
    R = _reverb(R, mix=0.4, seed=seed + 1)
    out = np.stack([L, R], 1)[: int(duration * SR)]
    fade = int(2.5 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    out[: int(0.5 * SR)] *= np.linspace(0, 1, int(0.5 * SR))[:, None]
    return out / (np.abs(out).max() + 1e-9) * 0.7


# ------------------------------------------------------------------ effects

def whoosh(dur=0.7, direction=1, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    noise = rng.standard_normal(n)
    lowband = _fft_filter(noise, lo=250, hi=1400)
    highband = _fft_filter(noise, lo=1400, hi=6000)
    env = np.sin(np.pi * t ** 0.8) ** 2.2
    sweep = np.clip(t * 1.4, 0, 1)
    x = (lowband * (1 - sweep) + highband * sweep * 0.7) * env
    x /= np.abs(x).max() + 1e-9
    pan = t if direction > 0 else 1 - t
    return np.stack([x * (1 - pan * 0.7), x * (0.3 + pan * 0.7)], 1) * 0.5


def impact(dur=1.8, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = 38 + 60 * np.exp(-t * 18)
    boom = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 2.6)
    click = _fft_filter(rng.standard_normal(n), hi=2500) * np.exp(-t * 40) * 0.5
    x = _reverb(boom + click, 2.0, 0.3, seed)
    x /= np.abs(x).max() + 1e-9
    return np.stack([x, x], 1) * 0.6


def riser(dur=1.2, seed=0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.linspace(0, 1, n)
    x = _fft_filter(rng.standard_normal(n), lo=800, hi=9000) * t ** 2.5
    tone = np.sin(2 * np.pi * np.cumsum(300 + 900 * t ** 2) / SR) * t ** 3 * 0.25
    x = x / (np.abs(x).max() + 1e-9) + tone
    x *= np.minimum(1, (1 - t) * 30)
    return np.stack([x, x], 1) * 0.3


def pop(seed=0):
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    f = 520 + 380 * np.minimum(1, t * 25)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28)
    return np.stack([x, x], 1) * 0.35


def tick():
    n = int(0.03 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 220)
    return np.stack([x, x], 1) * 0.25


def sfx_track(shots, duration):
    """Places effects on the timeline from the shot list."""
    n = int((duration + 2) * SR)
    out = np.zeros((n, 2))
    events = []

    def put(clip, at, gain=1.0):
        i = int(max(0, at) * SR)
        j = min(n, i + len(clip))
        if j > i:
            out[i:j] += clip[: j - i] * gain
        events.append(round(at, 2))

    put(impact(seed=1), 0.05, 0.9)
    for k, s in enumerate(shots):
        st = s["start"]
        if k > 0:
            if s.get("transition") == "fly":
                put(whoosh(1.0, s.get("dir", 1), seed=k), st - 0.1, 0.55)
            else:
                put(whoosh(0.6, s.get("dir", 1), seed=k), st - 0.32, 0.7)
        if s["type"] == "map" and s.get("role") == "opening":
            put(riser(1.4, seed=k), st + 0.4, 0.6)
        if s["type"] == "portrait":
            put(impact(1.4, seed=k + 5), st + 0.15, 0.55)
            put(pop(), st + 0.3, 0.5)
        if s["type"] == "gallery":
            for tt in s.get("times", []):
                put(pop(seed=k), tt, 0.6)
        for stat in s.get("stats", []):
            for q in range(7):
                put(tick(), stat["t"] + q * 0.12, 0.7)
            put(impact(1.2, seed=k + 9), stat["t"] + 0.9, 0.45)
    return out[: int(duration * SR)], events


def sfx_from_events(events, duration):
    """Effects from a (kind, time) list (used by the fast style)."""
    n = int((duration + 2) * SR)
    out = np.zeros((n, 2))
    clips = {}

    def put(clip, at, gain):
        i = int(max(0, at) * SR)
        j = min(n, i + len(clip))
        if j > i:
            out[i:j] += clip[: j - i] * gain
    for k, (kind, t) in enumerate(events):
        if kind == "impact":
            put(impact(seed=1), t, 0.9)
        elif kind == "riser":
            put(whoosh(0.9, 1, seed=3), t, 0.6)
        elif kind == "whoosh_long":
            put(whoosh(1.1, 1 if k % 2 else -1, seed=k), t, 0.7)
        elif kind == "whoosh":
            put(clips.setdefault(("w", k % 4), whoosh(0.35, 1 if k % 2 else -1, seed=k % 4)), t, 0.35)
        elif kind == "pop":
            put(clips.setdefault("pop", pop()), t, 0.55)
        elif kind == "ticks":
            for q in range(6):
                put(clips.setdefault("tick", tick()), t + q * 0.1, 0.6)
    return out[: int(duration * SR)]


def mix(voice_path, out_path, shots, duration, work, music_path=None, music_db=-17.0, events=None):
    """Voice + ducked music + effects -> AAC-ready WAV/M4A at -14 LUFS."""
    sfx = sfx_from_events(events, duration) if events is not None else sfx_track(shots, duration)[0]
    sfx_path = work + "/sfx.wav"
    _write_wav(sfx_path, sfx * 0.6)
    if not music_path:
        music_path = work + "/music.wav"
        _write_wav(music_path, music(duration))
    filt = (
        f"[0:a]aformat=sample_rates={SR}:channel_layouts=stereo,asplit=2[v][key];"
        f"[1:a]aformat=sample_rates={SR}:channel_layouts=stereo,aloop=loop=-1:size=2e9,"
        f"atrim=0:{duration:.3f},volume={music_db}dB[m];"
        "[m][key]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[md];"
        f"[2:a]aformat=sample_rates={SR}:channel_layouts=stereo,volume=-7dB[fx];"
        "[v][md][fx]amix=inputs=3:normalize=0:duration=first,"
        "loudnorm=I=-14:TP=-1.5:LRA=11[out]"
    )
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", voice_path, "-i", music_path, "-i", sfx_path,
                    "-filter_complex", filt, "-map", "[out]", "-ar", str(SR), "-c:a", "aac", "-b:a", "192k",
                    out_path], check=True)
    return out_path
