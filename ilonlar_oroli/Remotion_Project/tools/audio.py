"""Voice clean-up (same words, same timing) + original synthesised score, sea ambience, SFX, ducking and mastering. usage: audio.py"""
import json, os, subprocess, wave, numpy as np
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR = 48000; END = 421.0; N = int(END*SR); A = "proj/public/audio"; os.makedirs(A, exist_ok=True); os.makedirs("aud", exist_ok=True)
VO = os.environ.get("VOICEOVER", "voiceover.mp3")   # the uploaded narration
rng = np.random.default_rng(11)
def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768; return x.reshape(-1, w.getnchannels())
def wr(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(p, "wb") as w: w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
CH = "highpass=f=75,afftdn=nr=10:nf=-52:tn=1,equalizer=f=240:t=q:w=1.1:g=-2,equalizer=f=3300:t=q:w=1.2:g=2.2,highshelf=f=9000:g=1.8,acompressor=threshold=-21dB:ratio=2.6:attack=8:release=140:makeup=1.6,deesser=i=0.35:m=0.5:f=0.5,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VO, "-af", CH, "-ac", "1", "aud/voice.wav"], check=True)
v = rd("aud/voice.wav")[:, 0]; V = np.zeros(N, np.float32); V[:min(N, len(v))] = v[:N]
nt = lambda m: 440*2**((m-69)/12)
# mood per section: (start, chords, pulse, bells)
MOOD = [(0, [[38, 45, 50, 53], [34, 41, 46, 53]], .8, 0), (43.5, [[38, 45, 52, 57], [43, 50, 55, 59], [40, 47, 52, 55], [36, 43, 52, 55]], .15, 1), (75, [[38, 45, 50, 53], [34, 46, 50, 53]], .55, .4),
        (95, [[36, 43, 48, 51], [32, 44, 48, 51], [39, 46, 51, 55], [34, 41, 46, 50]], .3, .9), (145.5, [[37, 44, 49, 52], [33, 40, 45, 52]], .9, .15), (200, [[38, 45, 50, 53], [36, 43, 48, 55]], .35, .5),
        (235.5, [[40, 47, 52, 55], [36, 43, 52, 55]], .1, .7), (252, [[38, 44, 50, 53], [37, 44, 49, 52]], .7, 0), (268.5, [[38, 45, 50, 57], [41, 48, 53, 57]], .35, .7), (297.5, [[40, 47, 52, 55], [38, 45, 50, 54]], .5, .5),
        (323.5, [[41, 48, 53, 57], [38, 45, 53, 57], [34, 46, 50, 53], [36, 43, 48, 52]], .15, 1), (375, [[41, 48, 53, 57], [43, 50, 55, 59], [36, 48, 52, 55], [38, 45, 53, 57]], .2, 1), (404, [[41, 48, 53, 60], [36, 43, 52, 55]], .3, 1)]
mus = np.zeros((N, 2), np.float32); seg = 7.5; t0 = 0.0
while t0 < END:
    j = max(i for i, m in enumerate(MOOD) if m[0] <= t0+0.01); st, chs, pul, bel = MOOD[j]; nx = MOOD[j+1][0] if j+1 < len(MOOD) else END
    d = seg if nx-t0 >= seg*1.5 else nx-t0; ch = chs[int(round((t0-st)/seg)) % len(chs)]
    a = int(t0*SR); b = min(N, int((t0+d+2.4)*SR)); tt = np.arange(b-a)/SR; env = np.minimum(1, tt/1.8)*np.clip((d+2.4-tt)/2.4, 0, 1)
    for k, m in enumerate(ch):
        for c, det in ((0, -.12), (1, .13)):
            fq = nt(m)*(1+det/100); ph = rng.random()*6.28
            mus[a:b, c] += ((np.sin(2*np.pi*fq*tt+ph)+.3*np.sin(4*np.pi*fq*tt+ph)*(0.6+.4*np.sin(tt*.8))+.12*np.sin(6*np.pi*fq*tt))*env*(.30 if k == 0 else .15)).astype(np.float32)
    if bel:   # soft struck-glass notes
        for q in range(int(d/1.25)):
            if rng.random() > .62: continue
            i = int((t0+q*1.25+(.02*rng.random()))*SR); n = min(N-i, 3*SR)
            if n < 1000: continue
            x = np.arange(n)/SR; m = nt(ch[1+rng.integers(3)]+24); s = (np.sin(2*np.pi*m*x)+.35*np.sin(2*np.pi*m*2.01*x)*np.exp(-x*3))*np.exp(-x*1.7)*np.minimum(1, x/.006)*.085*bel; p = rng.random()
            mus[i:i+n, 0] += (s*(.4+.6*p)).astype(np.float32); mus[i:i+n, 1] += (s*(1-.6*p)).astype(np.float32)
    if pul:   # low heartbeat
        for q in np.arange(0, d, 1.6):
            for o, g in ((0, 1), (.26, .6)):
                i = int((t0+q+o)*SR); n = min(N-i, int(.7*SR))
                if n > 0: x = np.arange(n)/SR; s = np.sin(2*np.pi*(44*x-(38/9)*np.exp(-x*9)))*np.exp(-x*6)*.42*pul*g; mus[i:i+n] += s[:, None].astype(np.float32)
    t0 += d
ir = (rng.standard_normal((int(2.6*SR), 2))*np.exp(-np.arange(int(2.6*SR))/SR*2.2)[:, None]).astype(np.float32); ir /= np.sqrt((ir**2).sum(0))
wet = np.stack([fftconvolve(mus[:, c], ir[:, c])[:N] for c in (0, 1)], 1); mus = mus*.75+wet*.45
mus = sosfilt(butter(2, 5200, fs=SR, output="sos"), mus, axis=0); mus *= .20/np.sqrt((mus**2).mean())/3
# sea ambience on island passages
no = rng.standard_normal((N, 2)); sea = sosfilt(butter(2, [180, 1900], "band", fs=SR, output="sos"), no, axis=0); T = np.arange(N)/SR
sea *= (.35+.65*(.5+.5*np.sin(2*np.pi*T/7.3+1.2*np.sin(T/11)))**2)[:, None]
g = np.zeros(N); 
for a, b, q in ((0, 17, 1), (28, 75, .55), (97, 106, .8), (214, 252, .55), (268, 276, .5), (323, 332, .6), (375, 404, .8), (404, 421, .5)): g[int(a*SR):int(b*SR)] = q
g = np.convolve(g[::480], np.ones(150)/150, "same"); g = np.interp(np.arange(N), np.arange(len(g))*480, g); sea = sea*g[:, None]*.05
# SFX
def bp(x, lo, hi): return sosfilt(butter(2, [lo, min(hi, SR*.45)], "band", fs=SR, output="sos"), x, axis=0)
def whoosh(d, up):
    n = int(d*SR); x = rng.standard_normal(n); o = np.zeros(n); f = np.arange(n)/n; f = f if up else 1-f
    for lo, c in ((250, 0), (600, .25), (1300, .5), (2600, .75), (4800, 1)): o += bp(x, lo, lo*2)*np.exp(-((f-c)/.22)**2)
    o *= np.sin(np.pi*np.arange(n)/n)**2; p = np.linspace(.25, .75, n) if up else np.linspace(.75, .25, n); return np.stack([o*(1-p), o*p], 1)*1.6
def impact():
    n = int(2.6*SR); x = np.arange(n)/SR; o = np.sin(2*np.pi*(42*x-(70/9)*np.exp(-x*9)))*np.exp(-x*2.3)+bp(rng.standard_normal(n), 60, 900)*np.exp(-x*13)*.9; return np.stack([o, o], 1)
def riser():
    n = int(2.6*SR); x = np.arange(n)/SR/2.6; o = bp(rng.standard_normal(n), 500, 5000)*x**2.5*.9+np.sin(2*np.pi*np.cumsum(140+420*x**2)/SR)*x**2*.18; o[-1200:] *= np.linspace(1, 0, 1200); return np.stack([o, o], 1)
nrm = lambda x: x/np.abs(x).max()
FX = dict(whoosh1=nrm(whoosh(.75, True)), whoosh2=nrm(whoosh(1.0, False)), impact=nrm(impact()), riser=nrm(riser())); GA = dict(whoosh1=.16, whoosh2=.17, impact=.42, riser=.16)
for k, x in FX.items(): wr(f"{A}/{k}.wav", x*.89)
sfx = np.zeros((N, 2)); S = json.load(open("proj/src/data/timeline.json"))["scenes"]
def add(name, t, q=1):
    x = FX[name]; i = max(0, int(t*SR)); n = min(N-i, len(x)); sfx[i:i+n] += x[:n]*GA[name]*q
for s in S:
    if s.get("sfx"): add(s["sfx"], s["s"]-{"riser": 2.45, "whoosh1": .3, "whoosh2": .4}.get(s["sfx"], 0) if s["s"] > .1 else 0)
    if s.get("stampAt"): add("impact", s["stampAt"], .8)
# ducking from the voice envelope
e = np.sqrt(np.convolve(V[::48]**2, np.ones(60)/60, "same")); act = (e > .012).astype(float); act = np.convolve(act, np.ones(500)/500, "same"); act = np.interp(np.arange(N), np.arange(len(act))*48, np.clip(act*1.6, 0, 1))
duck = (1-.58*act)[:, None]; fade = (np.clip(T/.05, 0, 1)*np.clip((END-T)/3.2, 0, 1))[:, None]
bed = (mus*duck+sea*(1-.45*act)[:, None])*fade; sfx *= (1-.30*act)[:, None]
wr(f"{A}/voice.wav", np.stack([V, V], 1)); wr(f"{A}/music.wav", bed); wr(f"{A}/sfx.wav", sfx)
wr("aud/mix.wav", (np.stack([V, V], 1)+bed+sfx)*.72)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", "aud/mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=8:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex("{"):])
gdb = -14-float(j["input_i"]); print("mix", j["input_i"], "LUFS; gain", round(gdb, 2))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "aud/mix.wav", "-af", f"volume={gdb}dB,alimiter=limit=0.82:attack=3:release=60:level=0", "-ar", "48000", f"{A}/mix.wav"], check=True)
rms = lambda x, m: 20*np.log10(np.sqrt((x[m]**2).mean())+1e-9)
sp = act > .9; print("voice/bed dB during speech:", round(rms(V, sp), 1), round(rms(bed[:, 0], sp), 1), " sfx", round(rms(sfx[:, 0], sp), 1))
