import numpy as np, subprocess, json
SR=48000; END=299.6; N=int(END*SR)
def dec(path,ss=0,dur=None):
    a=["ffmpeg","-loglevel","error","-ss",str(ss),"-i",path]+(["-t",str(dur)] if dur else [])+["-ac","1","-ar",str(SR),"-f","f32le","-"]
    return np.frombuffer(subprocess.run(a,capture_output=True).stdout,dtype=np.float32).copy()
from build import C
shots=json.load(open("shots.json"))
nat=np.zeros(N,np.float32)
for t0,t1,src,ss,v in shots:
    if v<=0 or src.startswith("G:"): continue
    x=dec(f"clips/{C[src]}.mp4",ss,t1-t0)
    if len(x)==0: continue
    f=int(0.15*SR); env=np.ones(len(x)); env[:f]=np.linspace(0,1,f); env[-f:]=np.linspace(1,0,f)
    i=int(t0*SR); n=min(len(x),N-i); nat[i:i+n]+=x[:n]*env[:n]*v
# --- music: synthesized ambient news bed ---
t=np.arange(N)/SR
def note(f): return 440*2**((f-69)/12)
chords=[[45,52,57,60,64],[41,48,53,57,60],[48,55,60,64,67],[43,50,55,59,62]]  # Am F C G
mus=np.zeros(N,np.float32); seg=8.0
for k in range(int(END/seg)+1):
    s=int(k*seg*SR); e=min(N,int((k+1)*seg*SR)+int(2*SR))
    if s>=N: break
    tt=np.arange(e-s)/SR; env=np.minimum(1,tt/2.0)*np.minimum(1,np.maximum(0,(seg+2-tt)/2.0))
    for m in chords[k%4]:
        f=note(m); w=(np.sin(2*np.pi*f*tt)+0.5*np.sin(2*np.pi*f*1.003*tt)+0.25*np.sin(2*np.pi*2*f*tt))
        mus[s:e]+=(w*env*0.035).astype(np.float32)
# soft pulse: low thump every beat (96 bpm)
beat=60/96; kick_len=int(0.25*SR); kt=np.arange(kick_len)/SR
kick=np.sin(2*np.pi*(55+60*np.exp(-kt*30))*kt)*np.exp(-kt*12)
rng=np.random.default_rng(1); tick=rng.standard_normal(int(0.04*SR))*np.exp(-np.arange(int(0.04*SR))/SR*120)
b=0.0
while b<END-1:
    i=int(b*SR); amp=0.22 if b<23 else 0.12
    if i+kick_len<N: mus[i:i+kick_len]+=kick*amp
    j=int((b+beat/2)*SR)
    if j+len(tick)<N: mus[j:j+len(tick)]+=tick*0.03
    b+=beat
# fade music out at end, swell at hook
mus*=np.clip((END-t)/3,0,1).astype(np.float32)
# --- sfx ---
sfx=np.zeros(N,np.float32)
def whoosh(at,dur=0.7,amp=0.25):
    n=int(dur*SR); x=rng.standard_normal(n)
    # sweep via moving-average lowpass of varying width
    out=np.zeros(n); 
    for c in range(0,n,1024):
        w=int(2+60*(1-abs(c/n*2-1))); seg_=x[c:c+1024]
        out[c:c+1024]=np.convolve(seg_,np.ones(w)/w,mode="same")*(1-abs(c/n*2-1))**1.5
    i=int(at*SR); m=min(n,N-i); sfx[i:i+m]+=(out[:m]*amp*6).astype(np.float32)
def boom(at,amp=0.6):
    n=int(1.6*SR); tt=np.arange(n)/SR; x=np.sin(2*np.pi*(40+50*np.exp(-tt*6))*tt)*np.exp(-tt*2.5)
    i=int(at*SR); m=min(n,N-i); sfx[i:i+m]+=(x[:m]*amp).astype(np.float32)
boom(0.0); boom(12.7,0.45); boom(17.7,0.55); boom(71.6,0.45)
for a in [7.4,20.0,35.0,57.0,102.3,144.2,151.3,187.1,189.2,206.0,218.5,239.8,279.5,286.2,292.9]: whoosh(a)
for name,arr in [("nat",nat),("mus",mus),("sfx",sfx)]:
    arr.astype(np.float32).tofile(f"{name}.f32")
print("ok")
