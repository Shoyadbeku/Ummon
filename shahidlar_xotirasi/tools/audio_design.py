"""Procedural sound design: ambient music bed + SFX, mixed under the untouched narration.
Usage: python audio_design.py narration.mp3 scene_timeline.json out_dir
"""
import sys, json, os, subprocess
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 48000
rng = np.random.default_rng(1937)

def t_(d): return np.arange(int(d * SR)) / SR

def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x, axis=0)

def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x, axis=0)

def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0)

def reverb_ir(d=3.5, decay=2.6):
    t = t_(d)
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t * decay)[:, None]
    ir = lp(ir, 6000)
    ir[:int(0.01 * SR)] *= np.linspace(0, 1, int(0.01 * SR))[:, None]
    return ir / np.abs(ir).sum(0).max() * 6

IR = reverb_ir()

def verb(x, wet=0.35):
    if x.ndim == 1: x = np.stack([x, x], 1)
    w = np.stack([fftconvolve(x[:, c], IR[:, c])[:len(x)] for c in range(2)], 1)
    return x * (1 - wet) + w * wet

def midi(n): return 440 * 2 ** ((n - 69) / 12)

def pad_voice(freq, dur):
    t = t_(dur)
    s = np.zeros_like(t)
    for det in (-0.12, 0.0, 0.11):
        f = freq * 2 ** (det / 12)
        ph = rng.uniform(0, 2 * np.pi)
        for h in range(1, 7):
            s += np.sin(2 * np.pi * f * h * t + ph * h) / h ** 1.6
    return s

def music(duration):
    # D minor, slow: Dm - Bb - F - C/A ... 12 s per chord
    chords = [[50, 57, 62, 65], [46, 53, 58, 62], [41, 53, 57, 60], [45, 52, 57, 61],
              [50, 57, 62, 65], [43, 50, 55, 58], [46, 53, 58, 65], [45, 52, 57, 64]]
    seg = 12.0
    n = int(duration * SR) + SR
    out = np.zeros((n, 2))
    i = 0; pos = 0.0
    while pos < duration:
        ch = chords[i % len(chords)]
        d = seg + 4
        env_t = t_(d)
        env = np.minimum(1, env_t / 3.5) * np.minimum(1, (d - env_t) / 3.5)
        v = sum(pad_voice(midi(m), d) for m in ch) * env
        v = lp(v, 900 + 300 * np.sin(i))
        pan = 0.5 + 0.25 * np.sin(i * 1.7)
        s0 = int(pos * SR)
        L = min(len(v), n - s0)
        out[s0:s0 + L, 0] += v[:L] * (1 - pan)
        out[s0:s0 + L, 1] += v[:L] * pan
        pos += seg; i += 1
    # sub drone on D
    t = t_(n / SR)
    sub = np.sin(2 * np.pi * midi(38) * t) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 23))
    out += sub[:, None] * 0.9
    # sparse piano-like motif (D minor pentatonic), soft
    notes = [62, 65, 67, 69, 72, 74, 77]
    tt = 6.0
    while tt < duration - 4:
        m = notes[rng.integers(len(notes))]
        d = 3.5
        nt = t_(d)
        tone = (np.sin(2 * np.pi * midi(m) * nt) + 0.35 * np.sin(4 * np.pi * midi(m) * nt) + 0.1 * np.sin(6 * np.pi * midi(m) * nt))
        tone *= np.exp(-nt * 1.6) * np.minimum(1, nt / 0.005)
        s0 = int(tt * SR); L = min(len(tone), n - s0)
        p = rng.uniform(0.3, 0.7)
        out[s0:s0 + L, 0] += tone[:L] * 0.9 * (1 - p)
        out[s0:s0 + L, 1] += tone[:L] * 0.9 * p
        tt += rng.choice([2.0, 3.0, 4.0, 6.0])
    out = verb(out, 0.45)
    out = out[:int(duration * SR)]
    out /= np.abs(out).max()
    fade = int(3 * SR)
    out[:int(1.2 * SR)] *= np.linspace(0, 1, int(1.2 * SR))[:, None]
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    return out

# ---------------- SFX ----------------
def whoosh(d=0.9, up=True):
    t = t_(d)
    nz = rng.standard_normal(len(t))
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2
    out = np.zeros(len(t))
    steps = 24
    for k in range(steps):
        a, b = int(k * len(t) / steps), int((k + 1) * len(t) / steps)
        fr = k / steps if up else 1 - k / steps
        fc = 300 + 3500 * fr
        out[a:b] = bp(nz, fc * 0.6, min(fc * 1.6, 20000))[a:b]
    out *= env
    x = np.stack([out * np.linspace(1, 0.4, len(t)), out * np.linspace(0.4, 1, len(t))], 1)
    return verb(x, 0.3)

def impact(d=3.0):
    t = t_(d)
    f = 70 * np.exp(-t * 3) + 38
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 2.2)
    nz = lp(rng.standard_normal(len(t)), 1800) * np.exp(-t * 18) * 0.8
    return verb(np.tanh((body + nz) * 1.6), 0.4)

def riser(d=2.5):
    t = t_(d)
    nz = rng.standard_normal(len(t))
    fc = np.linspace(200, 5000, len(t))
    out = np.zeros(len(t)); steps = 30
    for k in range(steps):
        a, b = int(k * len(t) / steps), int((k + 1) * len(t) / steps)
        out[a:b] = bp(nz, fc[a] * 0.7, fc[a] * 1.4)[a:b]
    tone = np.sin(2 * np.pi * np.cumsum(np.linspace(110, 440, len(t))) / SR) * 0.3
    return verb((out + tone) * (t / d) ** 2, 0.4)

def knock():
    d = 2.6
    out = np.zeros(int(d * SR))
    for k, at in enumerate([0.0, 0.32, 0.64]):
        t = t_(0.35)
        thud = np.sin(2 * np.pi * (120 * np.exp(-t * 20) + 70) * t) * np.exp(-t * 25)
        thud += lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 60) * 0.6
        s0 = int(at * SR); out[s0:s0 + len(t)] += thud
    return verb(out, 0.35)

def engine(d=4.0):
    t = t_(d)
    f = 34 + 4 * np.sin(2 * np.pi * 0.7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sign(np.sin(ph)) * 0.5 + np.sin(2 * ph) * 0.3
    s = lp(s, 380) + lp(rng.standard_normal(len(t)), 300) * 0.4
    env = np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / 1.2)
    return verb(s * env, 0.3)

def heartbeat(d=1.2):
    t = t_(d)
    out = np.zeros(len(t))
    for at, a in [(0, 1.0), (0.28, 0.7)]:
        tt = t_(0.25)
        b = np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 22) * a
        s0 = int(at * SR); out[s0:s0 + len(tt)] += b
    return verb(np.tanh(out * 2), 0.2)

def tick(d=0.12):
    t = t_(d)
    s = hp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 120) + np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 90) * 0.5
    return verb(s, 0.15)

def stamp():
    t = t_(1.2)
    s = np.sin(2 * np.pi * (90 * np.exp(-t * 30) + 60) * t) * np.exp(-t * 18)
    s += lp(rng.standard_normal(len(t)), 3000) * np.exp(-t * 50)
    return verb(np.tanh(s * 2), 0.25)

def shimmer(d=3.0):
    t = t_(d)
    s = np.zeros(len(t))
    for m in (74, 78, 81, 86):
        s += np.sin(2 * np.pi * midi(m) * t) * np.exp(-t * 1.2)
    s *= np.minimum(1, t / 0.4)
    return verb(s, 0.6)

def typekeys(d=1.2, n=8):
    out = np.zeros(int(d * SR))
    for k in range(n):
        tk = tick(0.08) * 0.6
        s0 = int(rng.uniform(0, d - 0.1) * SR); out[s0:s0 + len(tk)] += tk[:, 0]
    return np.stack([out, out], 1)

SFX = {'whoosh': lambda: whoosh(0.9, True), 'whoosh_down': lambda: whoosh(1.1, False),
       'impact': impact, 'riser': riser, 'knock': knock, 'engine': engine,
       'heartbeat': heartbeat, 'tick': lambda: np.stack([tick()[:, 0]] * 2, 1), 'stamp': stamp,
       'shimmer': shimmer, 'type': typekeys}
GAIN = {'whoosh': 0.16, 'whoosh_down': 0.14, 'impact': 0.33, 'riser': 0.10, 'knock': 0.42, 'engine': 0.22,
        'heartbeat': 0.40, 'tick': 0.14, 'stamp': 0.30, 'shimmer': 0.10, 'type': 0.10}

def write_wav(path, x):
    x = np.clip(x, -1, 1)
    pcm = (x * 32767).astype('<i2')
    import wave
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

def main():
    narr, timeline, outdir = sys.argv[1:4]
    os.makedirs(outdir, exist_ok=True)
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', narr]))
    tl = json.load(open(timeline))
    m = music(dur)
    write_wav(os.path.join(outdir, 'music.wav'), m * 0.9)
    sfx = np.zeros((int(dur * SR) + SR * 4, 2))
    cache = {}
    for sc in tl['scenes']:
        for cue in sc.get('sfx', []):
            name, at = cue['type'], cue['at']
            if name not in cache: cache[name] = SFX[name]()
            x = cache[name]
            if x.ndim == 1: x = np.stack([x, x], 1)
            s0 = int(at * SR)
            sfx[s0:s0 + len(x)] += x * GAIN[name]
    sfx = sfx[:int(dur * SR)]
    write_wav(os.path.join(outdir, 'sfx.wav'), sfx)
    # Mix: narration untouched (gain 1.0), music ducked via sidechain from the narration.
    narr_wav = os.path.join(outdir, 'narration_48k.wav')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', narr, '-ar', str(SR), '-ac', '2', narr_wav])
    fc = ('[1:a]volume=0.14[m];[0:a]asplit=2[v][sc];'
          '[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=600:makeup=1[md];'
          '[2:a]volume=1.0[s];'
          '[v][md][s]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.97[out]')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', narr_wav, '-i', os.path.join(outdir, 'music.wav'),
                           '-i', os.path.join(outdir, 'sfx.wav'), '-filter_complex', fc, '-map', '[out]',
                           '-ar', str(SR), os.path.join(outdir, 'mix.wav')])
    print('done', dur)

if __name__ == '__main__':
    main()
