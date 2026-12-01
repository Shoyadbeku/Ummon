# Original synthesized news-documentary music bed + SFX. No samples used.
import numpy as np, wave, sys
SR=48000; DUR=300.0; BPM=96; beat=60/BPM
N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(7)
def note(m): return 440*2**((m-69)/12)
def saw(f,tt,det=0.0):
    out=np.zeros_like(tt)
    for d in (-det,0,det):
        ph=(tt*f*(1+d))%1.0; out+=2*ph-1
    return out/3
def lp(x,a):  # one-pole lowpass
    y=np.empty_like(x); acc=0.0
    import numpy as _n
    # vectorized via lfilter-like recursion in chunks
    from itertools import accumulate
    b=1-a
    y=np.frombuffer(np.array(list(accumulate(x*b, lambda p,v: p*a+v)),dtype=np.float64).tobytes())
    return y
try:
    from scipy.signal import lfilter
    def lp(x,a): return lfilter([1-a],[1,-a],x)
except Exception: pass
bar=4*beat
# chord progression (minor, tense): Am, F, C, G  / Dm, Am, E, E
prog=[[57,60,64],[53,57,60],[48,55,60],[55,59,62],[50,53,57],[57,60,64],[52,56,59],[52,56,59]]
pad=np.zeros(N); bass=np.zeros(N)
nb=int(DUR/bar)+1
for i in range(nb):
    s=int(i*bar*SR); e=min(N,int((i+1)*bar*SR))
    if s>=N: break
    tt=t[s:e]-t[s]; ch=prog[i%len(prog)]
    env=np.minimum(1,tt/0.8)*np.minimum(1,(bar-tt)/0.4)
    for m in ch: pad[s:e]+=saw(note(m),tt,0.004)*env*0.22
    # bass 8th pulses
    for k in range(8):
        ss=s+int(k*beat/2*SR); ee=min(e,ss+int(beat/2*SR))
        if ss>=e: break
        t2=t[ss:ee]-t[ss]; f=note(ch[0]-12)
        bass[ss:ee]+=(np.sin(2*np.pi*f*t2)+0.3*saw(f,t2))*np.exp(-t2*6)*0.5
pad=lp(pad,0.985)
# ticking percussion (news clock feel): 16th ticks
tick=np.zeros(N)
nt=int(DUR/(beat/4))
for k in range(nt):
    s=int(k*beat/4*SR); 
    if s+2000>=N: break
    amp=0.10 if k%4==0 else 0.04
    tick[s:s+2000]+=rng.standard_normal(2000)*np.exp(-np.arange(2000)/150)*amp
tick=tick-lp(tick,0.9)  # highpass
# kick on beats 1,3
kick=np.zeros(N)
for k in range(int(DUR/beat)):
    if k%2: continue
    s=int(k*beat*SR); L=int(0.35*SR)
    if s+L>=N: break
    tt=np.arange(L)/SR; f=50+90*np.exp(-tt*30)
    kick[s:s+L]+=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9)*0.55
mix=pad+bass*0.8+tick+kick*0.7
# arrangement: intensity envelope (sections)
def seg(a,b,v): 
    m=(t>=a)&(t<b); return m*v
inten=np.full(N,0.55)
for a,b,v in [(0,13.5,1.0),(13.5,38,0.6),(38,61,0.7),(61,104,0.75),(104,146,0.6),(146,201,0.7),(201,265,0.6),(265,297,0.85)]:
    inten[(t>=a)&(t<b)]=v
inten=lp(inten,0.9995)
mix*=inten
fade=np.minimum(1,t/0.5)*np.clip((DUR-t)/4,0,1); mix*=fade
mix/=np.max(np.abs(mix))*1.12
def save(name,x):
    x=np.clip(x,-1,1); d=(x*32767).astype(np.int16)
    w=wave.open(name,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close()
save('audio/music.wav',mix)
# SFX
L=int(1.2*SR); tt=np.arange(L)/SR; n=rng.standard_normal(L)
# whoosh: noise through sweeping lowpass
a=0.995-0.2*np.sin(np.pi*tt/1.2)**2
y=np.zeros(L); acc=0
for i in range(L): acc=a[i]*acc+(1-a[i])*n[i]; y[i]=acc
y*=np.sin(np.pi*tt/1.2)**2; save('audio/whoosh.wav',y/np.max(abs(y))*0.8)
# impact: sub drop + noise burst
L=int(2.0*SR); tt=np.arange(L)/SR; f=40+120*np.exp(-tt*12)
y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.2)+lp(rng.standard_normal(L),0.7)*np.exp(-tt*14)*0.6
save('audio/impact.wav',y/np.max(abs(y))*0.9)
# tick/blip for numbers
L=int(0.12*SR); tt=np.arange(L)/SR; y=np.sin(2*np.pi*1800*tt)*np.exp(-tt*60)
save('audio/blip.wav',y*0.6)
print('ok')
