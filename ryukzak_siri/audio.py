"""Musiqa + effektlar + ovoz. Ishlatish: python3 audio.py <ovoz.wav> <mix.wav>
Ovoz faqat doimiy koeffitsiyentga ko'paytiriladi (EQ/kompressiya/kesish yo'q); musiqa va effektlar nutq ostida pasayadi."""
import sys, subprocess, wave, numpy as np
SR, DUR = 48000, 1068 / 30
N = int(round(DUR * SR)); rng = np.random.default_rng(11); F = lambda f: f / 30
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
v0 = np.frombuffer(raw, np.float32); assert len(v0) <= N, 'ovoz videodan uzun'
voice = np.zeros(N); voice[:len(v0)] = v0
T = lambda d: np.arange(int(d * SR)) / SR
noise = lambda d: rng.standard_normal(int(d * SR))
def filt(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X * (1 - 1 / (1 + (f / lo) ** 4))
    return np.fft.irfft(X, len(x))
def put(buf, s, t, g=1.0):
    i = max(0, int(t * SR)); j = min(N, i + len(s))
    if j > i: buf[i:j] += s[:j - i] * g
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
fm = lambda f: 2 * np.pi * np.cumsum(f) / SR
def marimba(f, d=0.5): t = T(d); return (np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*4*f*t)*np.exp(-t*22) + 0.12*np.sin(2*np.pi*10*f*t)*np.exp(-t*45)) * np.exp(-t*8) * np.minimum(1, t/0.002)
def uke(f, d=0.5): t = T(d); return sum(0.62**k*np.sin(2*np.pi*f*(k+1)*t)*np.exp(-t*(6+2.5*k)) for k in range(7)) * np.minimum(1, t/0.003)
def bass(f, d=0.4): t = T(d); return (np.sin(2*np.pi*f*t) + 0.3*np.sin(4*np.pi*f*t)) * np.exp(-t*5) * np.minimum(1, t/0.005)
def whistle(f, d): t = T(d); return np.sin(fm(f*(1+0.006*np.sin(2*np.pi*5.5*t)))) * np.minimum(1, t/0.04) * np.clip((d-t)/0.06, 0, 1)
def kick(): t = T(0.3); return np.sin(fm(48+90*np.exp(-t*32)))*np.exp(-t*11)
def shaker(): t = T(0.07); return filt(noise(0.07), 5000)*np.sin(np.pi*t/0.07)**2
def clap(): t = T(0.16); return filt(noise(0.16), 900, 5500)*np.exp(-t*30)
def thunk(f0=90, d=0.3): t = T(d); return np.sin(2*np.pi*f0*t*(1+0.6*np.exp(-t*40)))*np.exp(-t*14) + filt(noise(d), None, 1200)*np.exp(-t*30)*0.5
def pop(): t = T(0.12); return np.sin(fm(900*np.exp(-t*25)+300))*np.exp(-t*35)
def whoosh(d=0.4): t = T(d); return filt(noise(d), 250, 1700)*np.sin(np.pi*t/d)**2
def dink(f, d=0.5): t = T(d); return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*8))*np.exp(-t*8)
def ting(): t = T(1.1); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f, k in ((2093, 4), (3136, 6), (4186, 8)))*0.4
def slide(d, a, b): t = T(d); return np.sin(fm(a*(b/a)**(t/d)))*np.minimum(1, t/0.03)*np.clip((d-t)/0.06, 0, 1)
def snip(): t = T(0.14); return filt(noise(0.14), 2500)*(np.exp(-t*60)+1.2*np.exp(-np.abs(t-0.07)*90))
def scratch(d): t = T(d); return filt(noise(d), 1800, 6000)*(0.5+0.5*np.sin(2*np.pi*11*t))*np.sin(np.pi*t/d)
def zap(d): t = T(d); return filt(np.sign(np.sin(2*np.pi*100*t))*rng.random(len(t))*(rng.random(len(t)//480+1).repeat(480)[:len(t)] > 0.4), 400, 7000)*np.clip((d-t)/0.1, 0, 1)
def oink(d=0.22): t = T(d); p = (np.mod(np.cumsum(95+70*np.sin(np.pi*t/d))/SR, 1) < 0.3)*1.0; return filt(p+0.5*noise(d)*p, 350, 1900)*np.sin(np.pi*t/d)**0.7*2
def laugh(d=1.0, f0=260):
    s = np.zeros(int(d*SR))
    for k in range(int(d/0.17)):
        t = T(0.12); g = filt((np.mod(np.cumsum(f0*(1-0.03*k)*(1+0.12*np.exp(-t*20)))/SR, 1) < 0.35)+0.2*noise(0.12), 300, 1700)*np.sin(np.pi*t/0.12)**2; i = int(k*0.17*SR); s[i:i+len(g)] += g[:len(s)-i]
    return s
def cheer(d): t = T(d); return filt(noise(d), 500, 2600)*(0.7+0.3*np.sin(2*np.pi*7*t))*np.minimum(1, t/0.1)*np.clip((d-t)/0.5, 0, 1)
def drip(f=900): t = T(0.12); return np.sin(fm(f+900*t/0.12))*np.exp(-t*32)
def rain(d): t = T(d); return (filt(noise(d), 900, 7000)*0.5+filt(noise(d), None, 500)*0.6)*np.minimum(1, t/0.3)*np.clip((d-t)/0.35, 0, 1)
def creak(d, f0): t = T(d); p = (np.mod(np.cumsum(f0*(1+0.4*t/d))/SR, 1) < 0.08)*1.0; return filt(p, 250, 2400)*np.sin(np.pi*t/d)*2.2
def boing(): t = T(0.5); return np.sin(fm(170+110*np.sin(2*np.pi*9*t)*np.exp(-t*4)+120*t))*np.exp(-t*5)
def brass(ms, d): t = T(d); return filt(sum(np.sin((k+1)*2*np.pi*mid(m)*t)/(k+1)**1.3 for m in ms for k in range(7)), None, 1900)*np.minimum(1, t/0.03)*np.clip((d-t)/0.2, 0, 1)/len(ms)

music, sfx = np.zeros(N), np.zeros(N)
# ---- musiqa: ukulele + marimba, 112 bpm; kulgili/sirli/sayohat bo'limlari
beat = 60 / 112; PROG = [(48, (60, 64, 67)), (55, (59, 62, 67)), (57, (60, 64, 69)), (53, (60, 65, 69))]; MEL = [76, None, 79, 76, 74, None, 71, 74, 72, None, 76, 72, 69, 72, 77, None]
for b in range(int(DUR / beat) + 1):
    t = b * beat; f = t * 30; root, ch = PROG[(b // 4) % 4]
    sly = 450 <= f < 563; trek = f >= 563 and not 934 <= f < 1024; soft = 934 <= f < 1024
    if 527 <= f < 548: continue
    if sly: put(music, bass(mid([45, 48, 47, 44][b % 4])), t, 0.5); put(music, marimba(mid([69, 72, 71, 68][b % 4])), t + beat / 2, 0.16); continue
    put(music, bass(mid(root - 12 + (7 if b % 2 else 0) + (12 if root < 50 else 0))), t, 0.42)
    for k, off in enumerate((0, 0.5, 0.75)): [put(music, uke(mid(m + 0)), t + off * beat + 0.008 * i, (0.13, 0.1, 0.07)[k]) for i, m in enumerate(ch)]
    m = MEL[b % 16]
    if m: put(music, marimba(mid(m)), t, 0.2); put(music, marimba(mid(ch[b % 3] + 12)), t + beat / 2, 0.1)
    if not soft:
        if b % 2 == 0: put(music, kick(), t, 0.4)
        else: put(music, clap(), t, 0.13)
        put(music, shaker(), t + beat / 2, 0.1)
    if trek and m: put(music, whistle(mid(m), beat * 0.9), t, 0.055)
# ---- effektlar
S = lambda s, f, g: put(sfx, s, F(f), g)
for f in (34, 78, 102, 132, 166, 194, 221, 250, 298, 357, 409, 450, 494, 563, 629, 662, 688, 764, 807, 825, 844, 871, 894, 934, 1024, 1047): S(whoosh(), f - 5, 0.5)
S(slide(0.28, 1300, 420), 0, 0.28); S(thunk(75, 0.4), 8, 1.2); S(boing(), 9, 0.35); S(brass((60, 64, 67, 72), 0.5), 9, 0.3); S(ting(), 16, 0.3)
for f in (38, 48, 56, 64, 70): S(ting(), f, 0.16)
for f in range(40, 76, 8): S(scratch(0.2), f, 0.12)
S(scratch(0.3), 82, 0.3); S(pop(), 89, 0.5)
for f in (102, 115): S(thunk(110, 0.3), f, 1.2); S(dink(1500, 0.25), f, 0.25)
for f in (134, 139, 144, 149): S(snip(), f, 0.45)
S(slide(0.3, 500, 1500), 149, 0.14); S(ting(), 152, 0.4); S(ting(), 182, 0.2)
S(thunk(140, 0.25), 197, 1.0)
for i, f in enumerate(range(200, 217, 2)): S(pop(), f, 0.25); S(dink(700 * 2 ** (i / 12), 0.15), f, 0.1)
for f in range(222, 250, 6): S(thunk(210, 0.1), f, 0.25)
for f in range(258, 298, 5): S(dink(1900 if (f // 5) % 2 else 1500, 0.08), f, 0.18)
for i, f in enumerate((328, 335, 342)): S(pop(), f, 0.6); S(dink(880 * 2 ** (i * 4 / 12), 0.5), f, 0.2)
S(slide(0.15, 250, 700), 366, 0.25); S(boing(), 369, 0.35)
for f in (374, 380, 396, 402): S(oink(), f, 0.42)
S(laugh(1.1, 230), 411, 0.3); S(laugh(1.0, 330), 416, 0.22); S(pop(), 421, 0.7); S(oink(), 424, 0.4)
for f in (466, 474): S(slide(0.25, 420, 300), f, 0.16)
for f in range(510, 526, 6): S(thunk(260, 0.1), f, 0.4)
S(zap(0.45), 527, 0.55); S(thunk(60, 0.4), 527, 0.9); S(slide(0.5, 600, 180), 543, 0.16)
S(whoosh(0.9), 582, 0.8)
for f in range(566, 628, 9): S(thunk(190, 0.1), f, 0.25)
for f in (633, 645, 656): S(thunk(240, 0.12), f, 0.35); S(dink(2300, 0.2), f, 0.14)
S(ting(), 670, 0.45); S(pop(), 670, 0.5)
S(dink(1319, 0.5), 709, 0.25); S(dink(1568, 0.5), 714, 0.25); S(scratch(0.8), 717, 0.3); S(creak(0.25, 160), 750, 0.25); S(thunk(130, 0.25), 757, 0.8)
for f in (772, 782): S(thunk(80, 0.35), f, 1.1); S(creak(0.25, 120), f + 1, 0.35)
S(boing(), 790, 0.45); S(pop(), 790, 0.8); S(slide(0.4, 350, 1100), 791, 0.14)
for f, n in ((809, 1047), (828, 1175), (875, 1319)): S(thunk(160, 0.2), f, 0.7); S(dink(2600, 0.25), f, 0.22); S(dink(n, 0.5), f, 0.2)
S(rain(F(1024 - 844)), 844, 0.16)
for f in range(848, 932, 7): S(drip(700 + (f * 37) % 500), f, 0.16)
for f in range(896, 932, 9): S(filt(noise(0.15), 500, 3000) * np.exp(-T(0.15) * 25), f, 0.3)
for i, f in enumerate((980, 986, 992, 1000, 1008)): S(dink(1047 * 2 ** ((0, 4, 7, 12, 16)[i] / 12), 0.6), f, 0.17)
S(pop(), 1033, 0.8); S(brass((60, 64, 67, 72), 0.7), 1033, 0.32); S(cheer(1.1), 1033, 0.25); S(ting(), 1036, 0.3)
put(music, brass((48, 60, 64, 67), 0.55), DUR - 0.6, 0.3)
# ---- miks
def envl(x, w): k = int(w * SR); c = np.cumsum(np.concatenate([[0], x * x])); i = np.arange(len(x)); a = np.clip(i - k // 2, 0, len(x)); b = np.clip(i + k // 2, 0, len(x)); return np.sqrt((c[b] - c[a]) / k)
g = 0.88 / np.abs(voice).max(); voice *= g
ve = envl(voice, 0.25); act = ve > 0.12 * ve.max(); rms = lambda x: np.sqrt(np.mean(x[act] ** 2))
duck = 1 - 0.5 * np.clip(ve / (0.3 * ve.max()), 0, 1)
music *= duck; music *= rms(voice) * 10 ** (-16 / 20) / rms(music)
sfx *= 1 - 0.35 * np.clip(ve / (0.3 * ve.max()), 0, 1); sfx *= 0.30 * (rms(voice) / 0.15)
bed = music + sfx; lim = 0.17; bed = np.tanh(bed / lim) * lim
bed[-int(0.06 * SR):] *= np.linspace(1, 0, int(0.06 * SR))
mix = voice + bed
print('gain %.3f  peak %.3f  nutq/fon %.1f dB  nutq/musiqa %.1f dB  sfx %.1f dB' % (g, np.abs(mix).max(), *(20 * np.log10(rms(voice) / rms(x)) for x in (bed, music, sfx))))
w = ve[::480] > 0; W = envl(bed, 0.25); bad = [round(i / SR * 30) for i in range(0, N, SR // 10) if act[i] and W[i] > ve[i] * 0.7]; print('fon ovozga yaqin kadrlar:', bad)
assert np.abs(mix).max() < 1
with wave.open(sys.argv[2], 'wb') as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes(np.repeat((mix * 0.83 * 32767).astype(np.int16), 2).tobytes())  # stereo, taxminan -14 LUFS
