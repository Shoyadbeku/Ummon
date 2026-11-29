"""Audio: ovozni tozalash + original sintez musiqa + SFX + nat sound + ducking + loudness.
Ishga tushirish: python3 audio.py VOICE.wav OUT.wav
Musiqa va effektlar shu skriptning o'zida numpy bilan sintez qilinadi (litsenziya muammosi yo'q)."""
import os
import subprocess
import sys

import numpy as np

SR = 48000
TOTAL = 283.5
MEDIA = os.environ.get("MEDIA_DIR", "media")
rng = np.random.default_rng(7)
N = int(TOTAL * SR)


def t_arr(dur):
    return np.arange(int(dur * SR)) / SR


def note(n):  # MIDI -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    # vektorlashtirilgan IIR o'rniga scipy yo'q — lfilter analogini qo'lda
    from numpy import frompyfunc  # noqa
    for i in range(0, len(x), 4096):
        seg = x[i:i + 4096]
        out = np.empty_like(seg)
        for j, v in enumerate(seg):
            acc = (1 - a) * v + a * acc
            out[j] = acc
        y[i:i + 4096] = out
    return y


try:
    from scipy.signal import butter, lfilter

    def lp(x, fc, order=2):
        b, a = butter(order, fc / (SR / 2), "low")
        return lfilter(b, a, x)

    def hp(x, fc, order=2):
        b, a = butter(order, fc / (SR / 2), "high")
        return lfilter(b, a, x)

    def bp(x, lo, hi, order=2):
        b, a = butter(order, [lo / (SR / 2), hi / (SR / 2)], "band")
        return lfilter(b, a, x)
except ImportError:  # pragma: no cover
    def lp(x, fc, order=2):
        return lowpass(x, fc)

    def hp(x, fc, order=2):
        return x - lowpass(x, fc)

    def bp(x, lo, hi, order=2):
        return lowpass(x - lowpass(x, lo), hi)


def saw(f, t, harmonics=12):
    out = np.zeros_like(t)
    for k in range(1, harmonics + 1):
        out += ((-1) ** (k + 1)) * np.sin(2 * np.pi * f * k * t) / k
    return out * 0.6


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.2):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = min(na, n)
    e[:na] = np.linspace(0, 1, na)
    if na + nd < n:
        e[na:na + nd] = np.linspace(1, s, nd)
    if nr < n:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def put(buf, x, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    x = x[:len(buf) - i]
    buf[i:i + len(x)] += x * gain


# ---------- cholg'ular ----------
def kick(g=1.0):
    t = t_arr(0.45)
    f = 45 + 90 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7) * g


def hat(g=1.0, dec=40):
    t = t_arr(0.08)
    return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t * dec) * 0.3 * g


def snare(g=1.0):
    t = t_arr(0.25)
    n = bp(rng.standard_normal(len(t)), 1200, 6000) * np.exp(-t * 18)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25)
    return (n * 0.5 + tone * 0.4) * g


def bass_note(m, dur, g=1.0):
    t = t_arr(dur)
    x = saw(note(m), t, 8)
    x = lp(x, 380)
    return x * env_adsr(len(t), 0.005, 0.08, 0.6, 0.06) * g


def pad_chord(ms, dur, g=1.0, bright=1600):
    t = t_arr(dur)
    x = np.zeros_like(t)
    for m in ms:
        for det in (-0.12, 0.0, 0.11):
            x += saw(note(m) * 2 ** (det / 12), t, 10)
    x = lp(x, bright)
    return x * env_adsr(len(t), min(0.6, dur / 3), 0.2, 0.9, min(0.8, dur / 3)) * g / (len(ms) * 3)


def pluck(m, dur=0.35, g=1.0):
    t = t_arr(dur)
    x = saw(note(m), t, 6) * np.exp(-t * 9)
    return lp(x, 2500) * g


def impact(g=1.0):
    t = t_arr(2.5)
    boom = np.sin(2 * np.pi * (38 + 60 * np.exp(-t * 9)) * t) * np.exp(-t * 2.2)
    n = lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 4) * 0.35
    return (boom + n) * g


def whoosh(dur=0.6, g=1.0, up=True):
    t = t_arr(dur)
    n = rng.standard_normal(len(t))
    out = np.zeros_like(t)
    seg = 8
    L = len(t) // seg
    for k in range(seg):
        p = k / (seg - 1) if up else 1 - k / (seg - 1)
        lo = 300 + 3500 * p
        out[k * L:(k + 1) * L] = bp(n[k * L:(k + 1) * L], lo, lo * 2.2)
    e = np.sin(np.pi * np.linspace(0, 1, len(t))) ** 2
    return out * e * 0.6 * g


def riser(dur, g=1.0):
    t = t_arr(dur)
    p = t / dur
    n = rng.standard_normal(len(t))
    out = np.zeros_like(t)
    seg = 40
    L = len(t) // seg
    for k in range(seg):
        lo = 200 + 5000 * (k / seg) ** 2
        out[k * L:(k + 1) * L] = bp(n[k * L:(k + 1) * L], lo, lo * 1.8)
    tone = np.sin(2 * np.pi * np.cumsum(110 + 330 * p ** 2) / SR) * 0.25
    return (out * 0.5 + tone) * p ** 2 * g


def tick(g=1.0):
    t = t_arr(0.03)
    return hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 300) * g


def heartbeat(g=1.0):
    k1 = kick(0.8)
    out = np.zeros(int(0.5 * SR))
    out[:len(k1)] += k1
    k2 = kick(0.55)
    i = int(0.18 * SR)
    out[i:i + len(k2)] += k2[:len(out) - i]
    return lp(out, 150) * g


# ---------- musiqa kompozitsiyasi ----------
BPM = 100
BEAT = 60 / BPM
BAR = BEAT * 4
MINOR = [(45, [57, 60, 64]), (41, [57, 60, 65]), (48, [55, 60, 64]), (43, [55, 59, 62])]  # Am F C G
MAJOR = [(41, [57, 60, 65]), (43, [55, 59, 62]), (45, [57, 60, 64]), (48, [55, 60, 64])]  # F G Am C


def section(buf, t0, t1, prog, groove="full", g=1.0, bright=1600, arp=False):
    t = t0
    bar_i = 0
    while t < t1 - 0.05:
        root, ch = prog[bar_i % len(prog)]
        bar_dur = min(BAR * 2, t1 - t)
        put(buf, pad_chord(ch, bar_dur + 0.4, 0.55 * g, bright), t)
        if groove in ("full", "pulse", "tension"):
            n8 = int(bar_dur / (BEAT / 2))
            for k in range(n8):
                acc = 1.0 if k % 2 == 0 else 0.7
                put(buf, bass_note(root, BEAT / 2 * 0.9, 0.5 * acc * g), t + k * BEAT / 2)
        if groove in ("full", "tension"):
            nb = int(bar_dur / BEAT)
            for k in range(nb):
                if k % 2 == 0:
                    put(buf, kick(0.9 * g), t + k * BEAT)
                else:
                    put(buf, snare(0.45 * g), t + k * BEAT)
            n16 = int(bar_dur / (BEAT / 4)) if groove == "tension" else int(bar_dur / (BEAT / 2))
            step = BEAT / 4 if groove == "tension" else BEAT / 2
            for k in range(n16):
                put(buf, hat(0.5 * g * (1.0 if k % 2 == 0 else 0.6)), t + k * step)
        if arp:
            notes = ch + [ch[0] + 12]
            n16 = int(bar_dur / (BEAT / 2))
            for k in range(n16):
                put(buf, pluck(notes[k % len(notes)] + 12, 0.3, 0.16 * g), t + k * BEAT / 2)
        t += bar_dur
        bar_i += 1


def build_music():
    m = np.zeros(N + SR * 3)
    # HOOK: drone + soat + riser
    put(m, pad_chord([33, 45, 52], 10.9, 0.9, 700), 0.0)
    for k in range(int(10.9 / 0.5)):
        put(m, tick(0.5), k * 0.5)
    for k in range(int(10.9 / (BEAT))):
        put(m, heartbeat(0.7), k * BEAT * 1.0)
    put(m, riser(2.0, 0.6), 8.9)
    put(m, impact(1.0), 10.9)
    section(m, 12.4, 15.3, [(45, [57, 61, 64])], "pulse", 0.8, 2400)
    # INTRO
    put(m, whoosh(0.7, 0.7), 14.9)
    section(m, 15.3, 37.1, MINOR, "full", 0.75, 1800, arp=True)
    # KONTEKST
    section(m, 37.1, 65.8, MINOR, "pulse", 0.6, 1400)
    # O'YIN: taranglik
    section(m, 65.8, 101.6, MINOR, "tension", 0.7, 1500)
    # QO'SHIMCHA VAQT: faqat yurak urishi + soat + riser
    put(m, pad_chord([33, 45, 52, 55], 26.3, 0.8, 600), 101.6)
    for k in range(int((127.9 - 101.6) / 0.9)):
        put(m, heartbeat(0.8 + 0.4 * k / 30), 101.6 + k * 0.9)
    for k in range(8):
        put(m, tick(0.8), 101.6 + k * 0.5)
    put(m, riser(14.0, 0.8), 113.9)
    # 2:2 — portlash
    put(m, impact(1.3), 129.4)
    put(m, whoosh(0.8, 0.8), 128.6)
    section(m, 129.4, 150.0, MAJOR, "full", 0.85, 2600, arp=True)
    section(m, 150.0, 181.6, MAJOR, "pulse", 0.62, 2000, arp=True)
    section(m, 181.6, 210.4, MINOR, "pulse", 0.6, 1600, arp=True)
    section(m, 210.4, 224.9, MAJOR, "full", 0.72, 2400)
    section(m, 224.9, 239.9, MINOR, "tension", 0.6, 1400)
    section(m, 239.9, 246.7, MAJOR, "full", 0.7, 2200)
    section(m, 246.7, 258.4, MAJOR, "full", 0.85, 2800, arp=True)
    put(m, impact(0.8), 258.4)
    section(m, 258.4, TOTAL - 0.5, MAJOR, "pulse", 0.55, 1500, arp=True)
    put(m, pad_chord([45, 57, 60, 64], 3.5, 0.8, 1200), TOTAL - 3.0)
    m = m[:N]
    # yakuniy fade
    m[-int(2.5 * SR):] *= np.linspace(1, 0, int(2.5 * SR))
    return m


def build_sfx():
    s = np.zeros(N + SR * 3)
    cut_whooshes = [15.3, 37.1, 44.7, 48.6, 65.8, 101.6, 131.4, 141.6, 150.0, 175.9, 181.6, 216.9,
                    224.9, 229.6, 239.9, 246.7, 269.9]
    for t in cut_whooshes:
        put(s, whoosh(0.55, 0.55), t - 0.35)
    for t in [12.4, 72.3, 74.0, 98.0, 146.6]:
        put(s, impact(0.45), t)
    return s[:N]


def ffmpeg_read(path, ss=None, dur=None, filt=None):
    cmd = ["ffmpeg", "-loglevel", "error"]
    if ss is not None:
        cmd += ["-ss", str(ss)]
    cmd += ["-i", path]
    if dur is not None:
        cmd += ["-t", str(dur)]
    if filt:
        cmd += ["-af", filt]
    cmd += ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)


NAT = [  # (fayl, manba_boshi, timeline_boshi, davomiylik, gain_dB)
    ("championatasia_236563_v1", 25.0, 4.8, 4.1, -20),
    ("championatasia_236613_v1", 1.0, 10.9, 4.4, -13),
    ("championatasia_236613_v1", 3.0, 129.3, 4.5, -9),
    ("championatasia_236616_v1", 0.0, 210.4, 4.1, -17),
    ("championatasia_236613_v2", 0.5, 214.5, 2.4, -17),
]


def build_nat():
    s = np.zeros(N + SR * 3)
    for f, src, t0, dur, db in NAT:
        x = ffmpeg_read(os.path.join(MEDIA, "tg", f + ".mp4"), src, dur)
        if not len(x):
            continue
        fade = int(0.4 * SR)
        e = np.ones(len(x))
        e[:fade] = np.linspace(0, 1, min(fade, len(x)))
        e[-fade:] = np.linspace(1, 0, fade)
        put(s, x * e, t0, 10 ** (db / 20))
    return s[:N]


def write_wav(path, x):
    x = np.clip(x, -4, 4).astype(np.float32)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ac", "1", "-ar", str(SR),
                          "-i", "-", "-c:a", "pcm_f32le", path], stdin=subprocess.PIPE)
    p.stdin.write(x.tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    voice_in, out = sys.argv[1], sys.argv[2]
    work = os.path.dirname(os.path.abspath(out))
    # 1) ovoz: tozalash, EQ, kompressiya
    vf = ("highpass=f=75,afftdn=nf=-30:nr=10,equalizer=f=220:t=q:w=1.2:g=-2.5,"
          "equalizer=f=3200:t=q:w=1.0:g=2.5,equalizer=f=9000:t=q:w=1.5:g=1.0,"
          "acompressor=threshold=-22dB:ratio=3.5:attack=4:release=90:makeup=5,"
          "alimiter=limit=0.89")
    voice = ffmpeg_read(voice_in, filt=vf)
    v = np.zeros(N)
    v[:min(N, len(voice))] = voice[:N]
    music = build_music() * 0.45
    sfx = build_sfx() * 0.5
    nat = build_nat()
    bed = music + sfx + nat
    write_wav(os.path.join(work, "voice_clean.wav"), v)
    write_wav(os.path.join(work, "bed.wav"), bed)
    # 2) ducking (ovoz kelganda fon pasayadi) + loudness -14 LUFS (YouTube)
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-y",
        "-i", os.path.join(work, "voice_clean.wav"), "-i", os.path.join(work, "bed.wav"),
        "-filter_complex",
        "[0:a]asplit=2[v][key];"
        "[1:a][key]sidechaincompress=threshold=0.04:ratio=5:attack=25:release=450:makeup=1[bed];"
        "[v][bed]amix=inputs=2:normalize=0:weights=1 0.9,alimiter=limit=0.95:level=disabled,"
        "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[out]",
        "-map", "[out]", "-ac", "2", "-ar", "48000", out], check=True)
    print("audio ok:", out)
