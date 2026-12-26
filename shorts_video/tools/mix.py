"""Ovoz tozalash + original (sintez) musiqa + SFX. Ishlatish: python3 tools/mix.py voice.mp3 public/mix.wav
Musiqa va effektlar shu faylda sintez qilinadi, mualliflik huquqi muammosi yo'q."""
import sys, json, subprocess, os, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve
SR=48000; src,out=sys.argv[1:3]
here=os.path.dirname(os.path.abspath(__file__)); cfg=json.load(open(here+'/../src/sfx.json'))
D=cfg['duration']; N=int(D*SR); rng=np.random.default_rng(7)
# --- ovoz: shovqin, EQ, de-esser, kompressor
af=("highpass=f=75,afftdn=nr=8:nf=-55,equalizer=f=250:t=q:w=1.1:g=-1.8,equalizer=f=3500:t=q:w=1:g=2,"
    "highshelf=f=10000:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-20dB:ratio=2.6:attack=6:release=120:makeup=1.6")
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-af',af,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
v=np.frombuffer(raw,np.float32).astype(float); voice=np.zeros(N); n=min(N,len(v)); voice[:n]=v[:n]
voice*=0.10/np.sqrt(np.mean(voice[np.abs(voice)>.01]**2))
def filt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def saw(f,t): return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9))
music=np.zeros((N,2)); fx=np.zeros((N,2))
def add(b,t,x,g=1,p=0):
    i=int(t*SR); 
    if i<0 or i>=N: return
    x=x[:N-i]; b[i:i+len(x),0]+=x*g*(1-max(0,p)); b[i:i+len(x),1]+=x*g*(1+min(0,p))
# --- musiqa: 100 BPM, Am-F-C-G; qismlar bo'yicha zichlik o'zgaradi
B=60/100; bar=4*B; chords=[(57,60,64),(53,57,60),(48,55,64),(55,59,62)]; hz=lambda m:440*2**((m-69)/12)
def kick(): t=np.arange(int(.3*SR))/SR; return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))))*np.exp(-t*11)
def hat(): return filt(rng.standard_normal(int(.06*SR)),7500,'high')*env(int(.06*SR),.001,.014)
def clap(): return filt(rng.standard_normal(int(.18*SR)),[900,4500],'band')*env(int(.18*SR),.002,.045)
K,H,C=kick(),hat(),clap()
def level(t):
    for a,b,l in cfg['music']:
        if a<=t<b: return l
    return 0
for i in range(int(D/bar)+1):
    t0=i*bar; ch=chords[i%4]; L=level(t0)
    n=int((bar+.5)*SR); t=np.arange(n)/SR
    pad=sum(saw(hz(m)*d,t) for m in ch for d in (.997,1.004)); pad=filt(pad,900 if L<2 else 1500,'low')
    e=np.minimum(1,t/.35)*np.minimum(1,np.maximum(0,(bar+.5-t)/.5))
    add(music,t0,pad*e,.030); 
    for b in range(4):
        tb=t0+b*B; l=level(tb)
        for s in range(2):   # pluck arpejjio
            m=ch[(b*2+s)%3]+12; tt=np.arange(int(.4*SR))/SR
            if l>=1: add(music,tb+s*B/2,(np.sin(2*np.pi*hz(m)*tt)+.35*np.sin(4*np.pi*hz(m)*tt))*np.exp(-tt*9),.085,.35 if s else -.35)
        if l>=1: 
            tt=np.arange(int(B*.9*SR))/SR; add(music,tb,np.tanh(1.6*np.sin(2*np.pi*hz(ch[0]-24)*tt))*np.exp(-tt*3.2),.16)
        if l>=2:
            add(music,tb,K,.5 if b%2==0 else .28)
            if b%2==1: add(music,tb,C,.22)
            for s in range(2): add(music,tb+s*B/2,H,.10,.25 if s else -.25)
# --- SFX
def whoosh(d=.45):
    n=int(d*SR); t=np.linspace(0,1,n); x=rng.standard_normal(n); lo=filt(x,[250,1400],'band'); hi=filt(x,[1500,7000],'band')
    return (lo*(1-t)+hi*t)*np.sin(np.pi*t)**2
def impact():
    n=int(1.3*SR); t=np.arange(n)/SR
    return np.tanh(2*np.sin(2*np.pi*(38*t+7*(1-np.exp(-t*18))))*np.exp(-t*4))+.35*filt(rng.standard_normal(n),2500,'low')*np.exp(-t*22)
def riser(d=1.1):
    n=int(d*SR); t=np.arange(n)/SR; return (filt(rng.standard_normal(n),[1200,8000],'band')*.6+.3*np.sin(2*np.pi*(180*t+260*t*t/d)))*(t/d)**2.4
def tick(): n=int(.05*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*1900*t)*np.exp(-t*110)
def pop(): n=int(.14*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(420*t+1500*t*t))*np.exp(-t*26)
def shutter(): n=int(.12*SR); x=filt(rng.standard_normal(n),[1800,9000],'band'); t=np.arange(n)/SR; return x*(np.exp(-t*90)+.8*np.where(t>.055,np.exp(-(t-.055)*120),0))
def ring():
    n=int(.9*SR); t=np.arange(n)/SR; g=(np.sin(2*np.pi*11*t)>-.2)*np.minimum(1,(.9-t)/.1); return filt((np.sin(2*np.pi*1050*t)+np.sin(2*np.pi*1320*t))*g,[500,4000],'band')
def ding(): n=int(.9*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*1318*t)+.5*np.sin(2*np.pi*1976*t))*np.exp(-t*6)
G=dict(whoosh=(whoosh,.42),impact=(impact,.42),riser=(riser,.20),tick=(tick,.11),pop=(pop,.24),shutter=(shutter,.34),ring=(ring,.09),ding=(ding,.10))
for t,k,*g in cfg['sfx']:
    f,b=G[k]; x=f(); s=x/np.max(np.abs(x)); start=t-(.22 if k=='whoosh' else 1.1 if k=='riser' else 0)
    if start<0: s=s[int(-start*SR):]; start=0
    add(fx,start,s,b*(g[0] if g else 1),rng.uniform(-.25,.25))
ir=rng.standard_normal((int(1.2*SR),2))*np.exp(-np.arange(int(1.2*SR))/SR*5)[:,None]; ir/=np.sqrt((ir**2).sum(0))
for b,w in ((music,.18),(fx,.14)):
    for c in (0,1): b[:,c]+=w*fftconvolve(b[:,c],ir[:,c])[:N]
# --- ducking: ovoz bor joyda musiqa pasayadi
e=np.sqrt(np.maximum(0,filt(voice**2,6,'low'))); duck=1-.62*np.clip(e/.06,0,1)
fade=np.minimum(1,np.minimum(np.arange(N)/SR/.05,(N-np.arange(N))/SR/.5))
music*=(duck*fade)[:,None]*.05/np.sqrt(np.mean(music**2))
mix=voice[:,None]+music+fx*(1-.3*np.clip(e/.06,0,1))[:,None]
tmp=out+'.tmp.wav'; wavfile.write(tmp,SR,(mix/np.max(np.abs(mix))*.9).astype(np.float32))
m=subprocess.run(['ffmpeg','-hide_banner','-i',tmp,'-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j=json.loads(m[m.rindex('{'):m.rindex('}')+1])
subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-af',f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']},alimiter=limit=0.84:level=0",'-ar',str(SR),out],check=True); os.remove(tmp)
sp=np.abs(voice)>.02; r=lambda x:20*np.log10(np.sqrt(np.mean(x[sp]**2)))
print('ovoz/musiqa farqi (nutq paytida): %.1f dB'%(r(voice)-r(music.mean(1))))
