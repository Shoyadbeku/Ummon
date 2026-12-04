# Original synthesized news-documentary bed + SFX (no third-party samples).
import numpy as np, wave, sys
SR=48000
def save(fn,x):
    x=np.clip(x,-1,1); y=(x*32767).astype(np.int16)
    if y.ndim==1: y=np.stack([y,y],1)
    w=wave.open(fn,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
def env(n,a,r):
    e=np.ones(n); a=int(a*SR); r=int(r*SR)
    if a: e[:a]=np.linspace(0,1,a)
    if r: e[-r:]*=np.linspace(1,0,r)
    return e
rng=np.random.default_rng(7)
def lp(x,a):  # one-pole lowpass
    y=np.empty_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def lpf(x,cut):
    # FFT lowpass (fast)
    X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/SR)
    X[f>cut]=0; return np.fft.irfft(X,len(x),axis=0)
def hpf(x,cut):
    X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/SR)
    X[f<cut]=0; return np.fft.irfft(X,len(x),axis=0)
dur=float(sys.argv[1]); N=int(dur*SR); t=np.arange(N)/SR
bpm=96; beat=60/bpm; bar=4*beat
# chord progression (A minor news feel): Am F C G  -> root freqs
prog=[(220.0,[0,3,7]),(174.61,[0,4,7]),(261.63,[0,4,7]),(196.0,[0,4,7])]
pad=np.zeros((N,2))
for i in range(int(dur/(bar*2))+1):
    root,iv=prog[i%4]; s=int(i*bar*2*SR); e=min(N,int((i+1)*bar*2*SR)+SR)
    if s>=N: break
    tt=np.arange(e-s)/SR
    sig=np.zeros(e-s)
    for k,semi in enumerate(iv):
        f=root*2**(semi/12)/2
        for det in (-0.12,0.12):
            sig+=np.sign(np.sin(2*np.pi*(f+det)*tt))*0.5+np.sin(2*np.pi*f*2*tt)*0.3
    sig=sig/12*env(e-s,1.2,1.2)
    pad[s:e,0]+=sig; pad[s:e,1]+=np.roll(sig,240)
pad=lpf(pad,1400)*0.55
# pulse: ticking 16th hi-hat + kick on beats, bass
perc=np.zeros(N); bass=np.zeros(N)
nb=int(dur/beat)
kick_t=np.arange(int(0.25*SR))/SR
kick=np.sin(2*np.pi*(50+90*np.exp(-kick_t*30))*kick_t)*np.exp(-kick_t*12)
hat=rng.standard_normal(int(0.04*SR))*np.exp(-np.arange(int(0.04*SR))/SR*120)
hat=hpf(hat,7000)
for b in range(nb):
    s=int(b*beat*SR)
    if s+len(kick)<N and b%2==0: perc[s:s+len(kick)]+=kick*0.8
    for q in range(4):
        ss=int((b*beat+q*beat/4)*SR)
        if ss+len(hat)<N: perc[ss:ss+len(hat)]+=hat*(0.35 if q%2 else 0.18)
    root,_=prog[(b//8)%4]; f=root/4
    bt=np.arange(int(beat*0.9*SR))/SR
    if s+len(bt)<N: bass[s:s+len(bt)]+=np.sin(2*np.pi*f*bt)*np.exp(-bt*3)*0.5
# ticking clock / news pulse (high blip on every beat)
blip=np.zeros(N); bt=np.arange(int(0.05*SR))/SR
bl=np.sin(2*np.pi*1760*bt)*np.exp(-bt*80)*0.12
for b in range(nb):
    s=int(b*beat*SR)
    if s+len(bl)<N: blip[s:s+len(bl)]+=bl
mono=perc+bass+blip
mix=pad+np.stack([mono,mono],1)
mix*=env(N,2.0,4.0)[:,None]
mix/=np.max(np.abs(mix))+1e-9
save(sys.argv[2],mix*0.8)
# SFX
n=int(1.2*SR); tt=np.arange(n)/SR
wh=rng.standard_normal(n); wh=lpf(wh*np.sin(np.pi*tt/1.2)**3,3000)
wh=hpf(wh,200); save(sys.argv[3]+'/whoosh.wav',wh/np.max(np.abs(wh))*0.7)
n=int(2.5*SR); tt=np.arange(n)/SR
im=np.sin(2*np.pi*(38+60*np.exp(-tt*8))*tt)*np.exp(-tt*2.2)
im+=lpf(rng.standard_normal(n)*np.exp(-tt*6),900)*0.6
save(sys.argv[3]+'/impact.wav',im/np.max(np.abs(im))*0.9)
n=int(3*SR); tt=np.arange(n)/SR
rise=rng.standard_normal(n)*(tt/3)**2; rise=hpf(lpf(rise,6000),400)
rise+=np.sin(2*np.pi*(200+600*(tt/3)**2)*tt)*(tt/3)**2*0.3
save(sys.argv[3]+'/riser.wav',rise/np.max(np.abs(rise))*0.6)
n=int(0.25*SR); tt=np.arange(n)/SR
tk=np.sin(2*np.pi*2400*tt)*np.exp(-tt*60)+np.sin(2*np.pi*1200*tt)*np.exp(-tt*40)*0.5
save(sys.argv[3]+'/tick.wav',tk/np.max(np.abs(tk))*0.5)
