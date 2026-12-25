"""Musiqa va SFX'ni noldan sintez qiladi (tashqi sempl yo'q) va original ovoz bilan mikslaydi.
Ishlatish: python make_audio.py voice.mp3 cues.json out_dir"""
import sys, json, subprocess, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
from pathlib import Path
SR = 48000; DUR = 81.6; N = int(SR * DUR)
voice_in, cues_path, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(exist_ok=True, parents=True)
rng = np.random.default_rng(7)

def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0)
def t_(d): return np.arange(int(d * SR)) / SR
def midi(n): return 440 * 2 ** ((n - 69) / 12)
def pan(x, p): return np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1)
def add(buf, x, at, g=1.0):
    i = int(at * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf) - i)
    if n > 0: buf[i:i + n] += x[:n] * g
def fade(x, a=.005, r=.02):
    n, m = int(a * SR), int(r * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n)[:, None] if x.ndim > 1 else np.linspace(0, 1, n)
    x[-m:] *= np.linspace(1, 0, m)[:, None] if x.ndim > 1 else np.linspace(1, 0, m); return x
def reverb_ir(d=2.6, lo=300, hi=6000):
    t = t_(d); ir = rng.standard_normal((len(t), 2)) * np.exp(-t * 3.0 / d * 1.9)[:, None]
    ir = filt(filt(ir, 'high', lo), 'low', hi); return ir / np.sqrt((ir ** 2).sum(0))
IR = reverb_ir()
def wet(x, g): return x * (1 - g * .4) + fftconvolve(x, IR, axes=0)[:len(x)] * g

# ---------- asboblar ----------
def piano(n, d, v):
    f = midi(n); t = t_(d); x = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk > 12000: break
        x += np.sin(2 * np.pi * fk * t + k) * v ** (k * .28) / k ** 1.35 * np.exp(-t * (.8 + .55 * k) * (f / 260) ** .4)
    x += filt(rng.standard_normal(len(t)), 'low', 1800) * np.exp(-t * 90) * .10
    return fade(x, .003, .08) * v * .5
def pad(notes, d):
    t = t_(d); L = np.zeros(len(t)); R = L.copy()
    for n in notes:
        for det in (-.07, 0, .06):
            f = midi(n + det); ph = rng.random() * 6.28
            s = sum(np.sin(2 * np.pi * f * k * t + ph * k) / k ** 1.6 for k in range(1, 8))
            L += s * (1 + det * 5); R += s * (1 - det * 5)
    e = np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 1.0); lfo = .8 + .2 * np.sin(2 * np.pi * .23 * t)
    return filt(np.stack([L, R], 1), 'low', 1500) * (e * lfo)[:, None] * .035
def sub(n, d):
    t = t_(d); f = midi(n); return fade(np.tanh(1.6 * np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * .9), .01, .1) * .32
def kick():
    t = t_(.5); return np.sin(2 * np.pi * (46 * t + 62 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 9) * .75
def tick(v=1):
    t = t_(.06); return filt(rng.standard_normal(len(t)), 'high', 7000) * np.exp(-t * 95) * .16 * v
def clap():
    t = t_(.25); e = sum(np.exp(-np.maximum(0, t - o) * 45) * (t >= o) for o in (0, .012, .024)); return filt(rng.standard_normal(len(t)), 'band', [900, 4200]) * e * .16
def dutar(n, d=1.2, v=1):  # Karplus-Strong, ikki torli dutorga o'xshash tembr
    outb = np.zeros(int(d * SR))
    for det in (0, .05):
        p = int(SR / midi(n + det)); b = filt(rng.standard_normal(p), 'low', 5200); y = np.zeros(len(outb)); y[:p] = b; prev = 0
        for i in range(p, len(y), p):
            m = min(p, len(y) - i); seg = y[i - p:i - p + m]; sh = np.concatenate([[prev], seg[:-1]]); y[i:i + m] = .4985 * (seg + sh) * .997; prev = seg[-1]
        outb += y
    return fade(outb, .002, .1) * .22 * v

# ---------- musiqa: 92 BPM, la minor ----------
BPM = 92; B = 60 / BPM; BAR = 4 * B
mus = {k: np.zeros((N, 2)) for k in ('keys', 'pad', 'low', 'perc', 'dut')}
CH = [(57, 60, 64), (53, 57, 60), (48 + 12, 64, 67), (55, 59, 62)]  # Am F C G
DARK = [(57, 60, 64), (57, 60, 65), (56, 59, 64), (57, 60, 64)]
ROOT = [33, 29, 36, 31]; DROOT = [33, 29, 28, 33]
# (boshlanish, kayfiyat, energiya 0..3)
SECT = [(0, 'n', 2), (13.6, 'n', 1), (23.5, 'd', 2), (31.0, 'n', 3), (45.0, 'n', 2), (52.9, 'n', 3), (70.2, 'd', 0), (71.8, 'd', 2), (76.1, 'n', 1)]
def sect(t): return [s for s in SECT if s[0] <= t + .05][-1]
bars = int(DUR / BAR) + 1; ARP = [0, 1, 2, 1, 3, 2, 1, 2]
for b in range(bars):
    T = b * BAR; _, mood, en = sect(T); ch = (DARK if mood == 'd' else CH)[b % 4]; rt = (DROOT if mood == 'd' else ROOT)[b % 4]
    add(mus['pad'], pad([c for c in ch] + [ch[0] - 12], BAR + 1.0), T - .2, 1 if en else 1.4)
    for s in range(8):
        ts = T + s * B / 2; _, m2, e2 = sect(ts)
        nn = (list(ch) + [ch[0] + 12])[ARP[s]] + 12
        if e2 >= 1: add(mus['keys'], pan(piano(nn, 1.6, .75 if s % 4 == 0 else .5), .35 * np.sin(s * 1.7)), ts + rng.normal(0, .004))
        if e2 >= 2 and m2 == 'n' and s in (0, 3, 6): add(mus['dut'], pan(dutar(nn - 12, 1.0, .8), -.3), ts)
        if e2 >= 2: add(mus['perc'], pan(tick(1 if s % 2 else .5), .3), ts); add(mus['perc'], pan(tick(.35), -.3), ts + B / 4)
        if e2 >= 2 and s in ((0, 3, 4) if e2 == 3 else (0, 4)): add(mus['perc'], pan(kick(), 0), ts)
        if e2 == 3 and s in (2, 6): add(mus['perc'], pan(clap(), .05), ts)
    if en >= 1: add(mus['low'], pan(sub(rt, BAR * .95), 0), T)
music = wet(mus['keys'], .35) + wet(mus['pad'], .3) + mus['low'] + wet(mus['perc'], .08) + wet(mus['dut'], .25)
music = filt(music, 'high', 32)
tt = np.arange(N) / SR
# diqqat uchun musiqa pauzalari: (boshi, oxiri, daraja)
for a, z, g in [(29.75, 31.0, .12), (70.25, 71.75, .30)]:
    env = np.interp(tt, [a - .12, a, z - .03, z], [1, g, g, 1]); music *= env[:, None]
music *= np.interp(tt, [0, .05, 80.2, 81.5], [0, 1, 1, 0])[:, None]
music /= np.abs(music).max()

# ---------- SFX ----------
def whoosh(d=.55, lo=400, hi=5200, rev=False):
    t = t_(d); n = rng.standard_normal((len(t), 2)); o = np.zeros_like(n); u = t / d; bands = np.geomspace(lo, hi, 9)
    for i, f in enumerate(bands):
        c = i / 8; e = np.exp(-((u - (.25 + .45 * c)) / .16) ** 2); o += filt(n, 'band', [f * .75, min(f * 1.35, 20000)]) * e[:, None]
    o *= np.stack([1 - u * .7, .3 + u * .7], 1); return (o[::-1] if rev else o) * .5
def impact(d=1.8):
    t = t_(d); x = np.sin(2 * np.pi * (38 * t + 70 * (1 - np.exp(-t * 18)) / 18)) * np.exp(-t * 3.2); c = filt(rng.standard_normal(len(t)), 'low', 2600) * np.exp(-t * 22) * .7
    return wet(pan(np.tanh((x + c) * 1.7), 0), .4) * .8
def bass(d=1.2): t = t_(d); return pan(np.tanh(2 * np.sin(2 * np.pi * (62 * t - 14 * t * t))) * np.exp(-t * 3), 0) * .6
def riser(d=1.5):
    t = t_(d); u = t / d; n = filt(rng.standard_normal((len(t), 2)), 'high', 900) * (u ** 3)[:, None] * .35
    s = np.sin(2 * np.pi * np.cumsum(180 * 2 ** (u * 2.2)) / SR) * u ** 2 * .16; return fade(n + pan(s, 0), .01, .015)
def pop(): t = t_(.12); return pan(np.sin(2 * np.pi * (520 * t + 1500 * t * t)) * np.exp(-t * 38), 0) * .45
def click(): t = t_(.05); return pan(filt(rng.standard_normal(len(t)), 'band', [1500, 6500]) * np.exp(-t * 150), 0) * .8
def ticks(d=1.2, n=10):
    b = np.zeros((int((d + .1) * SR), 2))
    for i in range(n): add(b, click(), d * (i / n) ** .8, .5 + .5 * i / n)
    return b
def chalk(d=1.2):
    t = t_(d); s = filt(rng.standard_normal(len(t)), 'band', [2200, 7800]); g = np.clip(np.sin(2 * np.pi * 4.3 * t + np.sin(t * 9)), 0, 1) ** .5 * (.6 + .4 * filt(rng.standard_normal(len(t)), 'low', 30) * 8)
    return pan(fade(s * g, .01, .05), .1) * .45
def roller(d=1.6):
    t = t_(d); s = filt(rng.standard_normal(len(t)), 'band', [250, 1900]); return pan(fade(s * (.55 + .45 * np.sin(2 * np.pi * 1.25 * t) ** 2), .08, .2), 0) * .8
def shimmer(d=2.0):
    b = np.zeros((int(d * SR), 2))
    for i, n in enumerate([81, 84, 88, 91, 93, 96]): add(b, pan(piano(n, 1.4, .5), -.6 + i * .24), i * .055)
    return wet(b, .7) * .9
def stamp(): t = t_(.4); return pan(np.tanh(2.2 * (np.sin(2 * np.pi * 95 * t) * np.exp(-t * 26) + filt(rng.standard_normal(len(t)), 'low', 3500) * np.exp(-t * 60))), 0) * .8
def crowd(d=3.0):
    t = t_(d); x = np.zeros((len(t), 2)); env = np.sin(np.pi * t / d) ** .7
    for _ in range(int(150 * d)): add(x, pan(filt(rng.standard_normal(700), 'band', [900, 3600]) * np.exp(-np.arange(700) / 130), rng.uniform(-1, 1)), rng.random() * (d - .05), .22)
    return wet((x + filt(rng.standard_normal((len(t), 2)), 'band', [400, 1500]) * .08) * env[:, None], .5)
def ring(d=1.1): t = t_(d); return pan(fade((np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * (np.sin(2 * np.pi * 20 * t) > -.2), .01, .05), 0) * .14
def powerdown(d=.8): t = t_(d); return pan(fade(np.sin(2 * np.pi * (700 * t - 380 * t * t)) * np.exp(-t * 2.5), .005, .1), 0) * .3
def shutter(): b = np.zeros((int(.25 * SR), 2)); add(b, click(), 0); add(b, click(), .07, .8); return b
def heart(): b = np.zeros((int(.8 * SR), 2)); add(b, pan(kick(), 0), 0, .9); add(b, pan(kick(), 0), .24, .65); return b
FX = dict(whoosh=whoosh, impact=impact, bass=bass, riser=riser, pop=pop, click=click, ticks=ticks, chalk=chalk, roller=roller, shimmer=shimmer, stamp=stamp, crowd=crowd, ring=ring, powerdown=powerdown, shutter=shutter, heart=heart)
sfx = np.zeros((N, 2))
for c in json.load(open(cues_path)):
    x = FX[c['fx']](**c.get('args', {}))
    add(sfx, x, c['t'] - (len(x) / SR if c['fx'] == 'riser' else 0), c.get('g', .5))   # riser "t" da tugaydi

# ---------- ovozni tozalash (tembr saqlanadi) ----------
VF = "highpass=f=75,afftdn=nr=8:nf=-52,equalizer=f=220:t=q:w=1.1:g=-1.8,equalizer=f=3400:t=q:w=1.2:g=2.2,treble=g=1.5:f=10000,deesser=i=0.25:m=0.4:f=0.5,acompressor=threshold=-24dB:ratio=2.8:attack=8:release=140:makeup=4,aresample=48000,alimiter=limit=0.8:level=false"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', voice_in, '-af', VF, '-ac', '1', '-c:a', 'pcm_s24le', str(out / 'voice_clean.wav')], check=True)
v, _ = sf.read(out / 'voice_clean.wav'); V = np.zeros(N); V[:min(N, len(v))] = v[:N]; V *= .10 / np.sqrt(np.mean(V[np.abs(V) > .01] ** 2))
# ducking
e = np.sqrt(np.maximum(filt(V ** 2, 'low', 4, 1), 0)); act = np.clip(e / .05, 0, 1); duck = 1 - .52 * act
mg = music * .30 * duck[:, None]; mg -= .35 * filt(mg, 'band', [1200, 3800], 1) * act[:, None]
sg = sfx * .42 * (1 - .22 * act)[:, None]
sf.write(out / 'stem_music.wav', mg, SR); sf.write(out / 'stem_sfx.wav', sg, SR)
sf.write(out / 'premix.wav', V[:, None] + mg + sg, SR, subtype='PCM_24')
r = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
m = act > .6; print('nutq paytida dB: ovoz %.1f musiqa %.1f sfx %.1f' % (r(V[m]), r(mg[m]), r(sg[m])))
def ln(extra=''): return ['ffmpeg', '-hide_banner', '-y', '-i', str(out / 'premix.wav'), '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json' + extra]
j = subprocess.run(ln() + ['-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(j[j.rindex('{'):])
subprocess.run(ln(f":measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true") + ['-ar', '48000', '-c:a', 'pcm_s16le', str(out / 'mix.wav')], check=True, capture_output=True)
