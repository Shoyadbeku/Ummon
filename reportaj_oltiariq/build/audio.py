"""Ovoz, fon musiqasi va SFX. Musiqa va effektlar shu yerda noldan sintez qilinadi:
tashqi litsenziya talab qilinmaydi.
Ishga tushirish: python3 audio.py VOICE.mp3 OUTDIR TOTAL_SECONDS"""
import sys, os, subprocess, numpy as np, wave
SR = 48000
voice, out, TOTAL = sys.argv[1], sys.argv[2], float(sys.argv[3])
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(7)

def write(fn, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1: x = np.stack([x, x], 1)
    with wave.open(fn, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())

def lp(x, fc):  # one-pole low-pass
    a = np.exp(-2*np.pi*fc/SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1-a)*x[i] + a*s; y[i] = s
    return y

def lp_fast(x, fc, n=2):
    # FFT brick-ish low-pass (fast for long signals)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR)
    X *= 1/(1+(f/fc)**(2*n)); return np.fft.irfft(X, len(x))

def hp_fast(x, fc, n=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR)
    X *= 1/(1+(fc/np.maximum(f,1e-3))**(2*n)); return np.fft.irfft(X, len(x))

N = int(TOTAL*SR); t = np.arange(N)/SR

# ---------------- MUSIC: original dark news-documentary bed ----------------
BPM = 96; beat = 60/BPM
# chord roots (A minor - F - C - G pattern, 2 bars each)
prog = [(57,60,64),(53,57,60),(48,52,55),(55,59,62)]
def mtof(m): return 440*2**((m-69)/12)
pad = np.zeros(N)
bar = beat*4
for k in range(int(TOTAL/(bar*2))+1):
    ch = prog[k % 4]; s0 = int(k*bar*2*SR); s1 = min(N, int((k+1)*bar*2*SR)+SR//2)
    if s0 >= N: break
    tt = np.arange(s1-s0)/SR
    env = np.minimum(1, tt/1.2) * np.minimum(1, (tt[::-1])/0.6)
    for m in ch:
        for det in (-0.07, 0.07):
            f = mtof(m-12)*2**(det/12)
            pad[s0:s1] += env*0.05*(np.sin(2*np.pi*f*tt) + 0.35*np.sin(2*np.pi*2*f*tt+0.3))
sub = np.zeros(N)
for k in range(int(TOTAL/(bar*2))+1):
    s0 = int(k*bar*2*SR); s1 = min(N, int((k+1)*bar*2*SR))
    if s0 >= N: break
    tt = np.arange(s1-s0)/SR; f = mtof(prog[k%4][0]-24)
    sub[s0:s1] = 0.10*np.sin(2*np.pi*f*tt)*np.minimum(1, tt/0.3)
# pulsing 8th-note arpeggio (news "tension" pulse)
arp = np.zeros(N); step = beat/2
for i in range(int(TOTAL/step)):
    s0 = int(i*step*SR); L = int(0.16*SR)
    if s0+L >= N: break
    ch = prog[int(i*step/(bar*2)) % 4]; m = ch[i % 3] + (12 if i % 8 >= 6 else 0)
    tt = np.arange(L)/SR; f = mtof(m)
    arp[s0:s0+L] += 0.045*np.sign(np.sin(2*np.pi*f*tt))*np.exp(-tt*22)
arp = lp_fast(arp, 2600)
# clock-tick hi percussion
tick = np.zeros(N)
for i in range(int(TOTAL/step)):
    s0 = int(i*step*SR); L = int(0.03*SR)
    if s0+L >= N: break
    tick[s0:s0+L] += rng.standard_normal(L)*np.exp(-np.arange(L)/SR*180)*(0.03 if i%2 else 0.05)
tick = hp_fast(tick, 6000)
# soft kick on beats 1 & 3
kick = np.zeros(N)
for i in range(int(TOTAL/(beat*2))):
    s0 = int(i*beat*2*SR); L = int(0.35*SR)
    if s0+L >= N: break
    tt = np.arange(L)/SR; f = 45+70*np.exp(-tt*30)
    kick[s0:s0+L] += 0.22*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9)

# arrangement: intensity curve per section (0..1) for layers
def curve(points):
    xs, ys = zip(*points); return np.interp(t, xs, ys)
I_pulse = curve([(0,1),(13.8,1),(14.0,.6),(37.5,.6),(38.1,.8),(76,.8),(76.6,.5),(158,.5),(158.6,.3),(208,.4),(208.7,.8),(259,.8),(260,.4),(283,.5),(289,.8),(TOTAL-5,.8),(TOTAL,0)])
I_kick  = curve([(0,1),(12.2,1),(12.3,0),(14,0),(14.1,.7),(37.5,.7),(37.6,0),(38.1,.8),(76,.8),(76.2,0),(112.9,0),(113,.5),(158,.5),(158.2,0),(208.6,0),(208.7,.8),(259.5,.8),(259.6,0),(283.5,0),(283.6,.6),(TOTAL-4,.6),(TOTAL,0)])
I_pad   = curve([(0,.7),(30,.8),(158,1),(208,.8),(259,1),(TOTAL-6,1),(TOTAL,0)])
music = pad*I_pad + sub*I_pad + arp*I_pulse + tick*I_pulse + kick*I_kick
music = 0.55*music/np.max(np.abs(music))
L = music; R = np.roll(music, int(0.012*SR))  # slight width
write(f'{out}/music.wav', np.stack([L, R], 1))

# ---------------- SFX ----------------
sfx = np.zeros(N)
def add(at, x, g=1.0):
    s0 = int(at*SR); e = min(N, s0+len(x))
    if s0 < N: sfx[s0:e] += g*x[:e-s0]
def whoosh(d=0.7, up=True):
    L = int(d*SR); n = rng.standard_normal(L); tt = np.arange(L)/SR
    env = np.sin(np.pi*tt/d)**2
    # sweeping band via mixing two filtered versions
    lo = lp_fast(n, 600); hi = hp_fast(lp_fast(n, 6000), 1500)
    w = tt/d if up else 1-tt/d
    return 0.5*env*((1-w)*lo + w*hi)
def impact(g=1.0):
    L = int(1.6*SR); tt = np.arange(L)/SR
    f = 38+90*np.exp(-tt*12)
    boom = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*3.2)
    crack = lp_fast(rng.standard_normal(L), 3000)*np.exp(-tt*28)
    return g*(0.9*boom + 0.5*crack)
def riser(d=2.0):
    L = int(d*SR); tt = np.arange(L)/SR; n = rng.standard_normal(L)
    return 0.25*hp_fast(n, 2000)*(tt/d)**2 + 0.15*np.sin(2*np.pi*(200+600*(tt/d)**2)*tt)*(tt/d)**2
def blip(f=1200, d=0.09):
    L = int(d*SR); tt = np.arange(L)/SR
    return 0.25*np.sin(2*np.pi*f*tt)*np.exp(-tt*40)
def glitch(d=0.35):
    L = int(d*SR); x = rng.standard_normal(L)*0.3
    x *= (np.sin(2*np.pi*31*np.arange(L)/SR) > 0)
    return hp_fast(x, 1200)*np.exp(-np.arange(L)/SR*6)
def shutter():
    L = int(0.12*SR); tt = np.arange(L)/SR
    return 0.4*hp_fast(rng.standard_normal(L), 2500)*(np.exp(-tt*80) + 0.6*np.exp(-np.maximum(tt-0.06, 0)*90)*(tt > 0.06))

import json
cues = json.load(open(os.path.join(os.path.dirname(__file__), 'sfx_cues.json')))
gen = dict(whoosh=lambda: whoosh(), whoosh_down=lambda: whoosh(up=False), impact=impact,
           riser=riser, blip=blip, blip_lo=lambda: blip(700), glitch=glitch, shutter=shutter)
for c in cues:
    x = gen[c['type']]()
    st = c['t'] - (len(x)/SR if c['type'] == 'riser' else 0)
    add(st, x, c.get('g', 1.0))
sfx = 0.6*sfx/np.max(np.abs(sfx))
write(f'{out}/sfx.wav', sfx)

# ---------------- VOICE chain + MIX (ffmpeg) ----------------
VOICE_CHAIN = ("highpass=f=75,lowpass=f=15000,afftdn=nf=-28:tn=1,"
               "equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.0:g=2.5,equalizer=f=8500:t=q:w=1:g=1,"
               "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3dB,"
               "alimiter=limit=0.89")
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',voice,'-af',VOICE_CHAIN+',aresample=48000','-ac','2',f'{out}/voice_clean.wav'], check=True)
fc = ("[0:a]apad=whole_dur=%.2f,asplit=2[v][sc];"
      "[1:a]volume=0.45[m];[m][sc]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=450:makeup=1[md];"
      "[2:a]volume=0.75[s];"
      "[v][md][s]amix=inputs=3:normalize=0:duration=longest,"
      "loudnorm=I=-14:TP=-1.5:LRA=11[o]") % TOTAL
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{out}/voice_clean.wav','-i',f'{out}/music.wav','-i',f'{out}/sfx.wav',
                '-filter_complex',fc,'-map','[o]','-t',str(TOTAL),'-ar','48000','-c:a','pcm_s16le',f'{out}/mix.wav'], check=True)
print('audio ok')
