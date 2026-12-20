"""Synthesises original (royalty-free) music bed and SFX for the video.
Usage: python3 synth_audio.py <out_dir> <duration_sec>"""
import numpy as np, sys, wave, os
SR=48000
out=sys.argv[1]; DUR=float(sys.argv[2]); os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(7)
def save(name,x):
    x=np.asarray(x,dtype=np.float64)
    if x.ndim==1: x=np.stack([x,x],1)
    x=x/ (np.max(np.abs(x))+1e-9)*0.89
    with wave.open(os.path.join(out,name),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR)
        w.writeframes((x*32767).astype(np.int16).tobytes())
def lp(x,a):  # one-pole lowpass, a in (0,1)
    y=np.empty_like(x);s=0.0
    # vectorised approx via ffmpeg-like IIR in chunks
    from scipy.signal import lfilter
    return lfilter([a],[1,-(1-a)],x)
def note(f): return 440*2**((f-69)/12)
# ---- music bed: slow dark pads, chord every 8s ----
t=np.arange(int(DUR*SR))/SR
chords=[[38,45,50,53],[34,41,46,50],[41,48,53,57],[36,43,48,52],[38,45,50,55],[33,40,45,48]]
pad=np.zeros((len(t),2))
seg=8.0
for i in range(int(DUR/seg)+1):
    a=int(i*seg*SR); b=min(len(t),int((i*seg+seg+2)*SR))
    if a>=len(t): break
    tt=np.arange(b-a)/SR
    env=np.minimum(1,tt/2.5)*np.minimum(1,np.maximum(0,(seg+2-tt)/2.5))
    for k,m in enumerate(chords[i%len(chords)]):
        for d,ch in ((-0.11,0),(0.13,1)):
            f=note(m)*(1+d/100)
            ph=rng.random()*6.28
            w=np.sin(2*np.pi*f*tt+ph)+0.35*np.sin(4*np.pi*f*tt+ph)+0.15*np.sin(6*np.pi*f*tt)
            pad[a:b,ch]+=w*env*(0.5 if k==0 else 0.28)
sub=np.sin(2*np.pi*note(26)*t)*0.25*(0.6+0.4*np.sin(2*np.pi*t/16))
pulse=np.zeros_like(t)
beat=60/70
for k in np.arange(0,DUR,beat*2):
    i=int(k*SR); n=min(len(t)-i,int(0.6*SR))
    if n<=0: continue
    tt=np.arange(n)/SR
    pulse[i:i+n]+=np.sin(2*np.pi*(55*np.exp(-tt*6)+40)*tt)*np.exp(-tt*5)*0.5
air=lp(rng.standard_normal(len(t)),0.02)*0.25
mus=pad*0.55+np.stack([sub+pulse+air]*2,1)
mus=np.stack([lp(mus[:,0],0.15),lp(mus[:,1],0.15)],1)
fade=np.minimum(1,t/3)*np.minimum(1,(DUR-t)/4); mus*=fade[:,None]
save('music.wav',mus)
# ---- SFX ----
def whoosh(d=0.9,up=True):
    n=int(d*SR);tt=np.arange(n)/SR;x=rng.standard_normal(n)
    from scipy.signal import butter,lfilter
    y=np.zeros(n);steps=40
    for s in range(steps):
        a=s*n//steps;b=(s+1)*n//steps
        fr=(s/steps if up else 1-s/steps)
        fc=300+fr*4000
        bb,aa=butter(2,[fc*0.6/(SR/2),min(0.99,fc*1.4/(SR/2))],'band')
        y[a:b]=lfilter(bb,aa,x[a:b])
    env=np.sin(np.pi*tt/d)**2
    L=y*env*(0.5+0.5*tt/d);R=y*env*(1-0.5*tt/d)
    return np.stack([L,R],1)
save('whoosh1.wav',whoosh(0.8,True))
save('whoosh2.wav',whoosh(1.1,False))
n=int(2.2*SR);tt=np.arange(n)/SR
imp=np.sin(2*np.pi*(45+80*np.exp(-tt*9))*tt)*np.exp(-tt*2.2)+lp(rng.standard_normal(n),0.08)*np.exp(-tt*10)*0.8
save('impact.wav',imp)
n=int(3.0*SR);tt=np.arange(n)/SR
ris=lp(rng.standard_normal(n),0.25)*(tt/3)**2+np.sin(2*np.pi*(200+600*(tt/3)**2)*tt)*(tt/3)**2*0.3
save('riser.wav',ris)
n=int(0.25*SR);tt=np.arange(n)/SR
save('tick.wav',np.sin(2*np.pi*1800*tt)*np.exp(-tt*40))
print('ok')
