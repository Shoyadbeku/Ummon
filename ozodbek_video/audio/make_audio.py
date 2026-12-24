"""Ovoz + original musiqa + SFX -> public/audio/mix.wav  (hammasi sintez, sempllar yo'q)
python audio/make_audio.py"""
import json,subprocess,os,re
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; R=np.random.default_rng(5); H=os.path.dirname(os.path.abspath(__file__)); W=H+"/work"; os.makedirs(W,exist_ok=True)
DUR=84.44; N=int(DUR*SR)
def ff(*a): return subprocess.run(["ffmpeg","-hide_banner","-y",*a],check=True,capture_output=True,text=True).stderr
# ---- ovoz: yumshoq shovqin tozalash, EQ, de-ess, kompressiya
ff("-i",H+"/original_ovoz.mp3","-af","aresample=48000:resampler=soxr,highpass=f=75,afftdn=nr=6:nf=-55:tn=1,equalizer=f=240:t=q:w=1.1:g=-1.8,equalizer=f=3400:t=q:w=1:g=2,equalizer=f=11000:t=h:w=1:g=1.2,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-22dB:ratio=2.4:attack=8:release=120:makeup=2,acompressor=threshold=-11dB:ratio=4:attack=2:release=60","-ac","1",W+"/voice.wav")
v,_=sf.read(W+"/voice.wav"); v=np.pad(v,(0,max(0,N-len(v))))[:N]
f=lambda t,ty,fc:sosfilt(butter(2,fc,ty,fs=SR,output="sos"),t)
hz=lambda m:440*2**((m-69)/12)
mus=np.zeros((2,N)); sfx=np.zeros((2,N))
def add(b,x,t,g=1,pan=0):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n<=0:return
    b[0,i:i+n]+=x[:n]*g*np.cos((pan+1)*np.pi/4)*1.41; b[1,i:i+n]+=x[:n]*g*np.sin((pan+1)*np.pi/4)*1.41
T=lambda d:np.arange(int(d*SR))/SR
# ---- asboblar
def pluck(m,d=1.6,br=.5):              # dutor (Karplus-Strong, juft tor)
    out=np.zeros(int(d*SR))
    for det in(0,.06):
        fr=hz(m+det);p=int(SR/fr);b=f(R.uniform(-1,1,p),"low",2500+4500*br);n=len(out);y=np.zeros(n);y[:p]=b
        k=p
        while k<n:                      # blokli KS
            e=min(p,n-k);s=y[k-p:k-p+e];s1=np.concatenate([[y[k-p-1] if k-p>0 else 0],s[:-1]]);y[k:k+e]=.996*(.5*s+.5*s1);k+=e
        out+=y
    return out*np.minimum(1,(len(out)-np.arange(len(out)))/2400)*.5
def pad(ns,d,br=900):
    t=T(d);o=0
    for m in ns:
        for det in(-.08,.0,.09):
            ph=R.uniform(0,6.28);o=o+sum(np.sin(h*2*np.pi*hz(m+det)*t+ph*h)/h for h in range(1,7))
    o=f(o/len(ns)/3,"low",br);e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6);return o*e
def kick(g=1):
    t=T(.45);return np.sin(2*np.pi*(46*t+95*(1-np.exp(-t*32))/32))*np.exp(-t*8)*g+f(R.normal(0,1,len(t)),"high",3000)*np.exp(-t*240)*.12
def doira(hi=False):                    # doira zarbi
    t=T(.35);fr=210 if hi else 105
    return np.sin(2*np.pi*fr*t*(1+.12*np.exp(-t*40)))*np.exp(-t*(20 if hi else 11))*.7+f(R.normal(0,1,len(t)),"band" if 0 else "high",4500)*np.exp(-t*(38 if hi else 60))*.22
def clap():
    t=T(.3);return f(R.normal(0,1,len(t)),"high",1300)*np.exp(-t*17)*.4
def hat(): t=T(.07);return f(R.normal(0,1,len(t)),"high",8000)*np.exp(-t*70)*.3
def bass(m,d):
    t=T(d);x=np.sin(2*np.pi*hz(m)*t)+.35*np.sin(4*np.pi*hz(m)*t);return np.tanh(1.5*x)*np.minimum(1,t/.01)*np.minimum(1,(d-t)/.05)*.5
# ---- musiqa: 100 BPM, D frigiy/minor. bo'limlar ovozdagi mazmunga mos
B=60/100; prog=[[50,53,57],[46,50,53],[43,50,55],[45,49,52]]; warm=[[46,50,53],[41,48,53],[48,52,55],[50,53,57]]
SEC=[(0,3.5,"hook"),(3.6,15.6,"drive"),(15.6,33.8,"warm"),(33.8,42.3,"dark"),(42.3,55.1,"drive"),(55.1,69,"lift"),(69,79.5,"lift"),(79.5,DUR,"end")]
riff=[62,None,65,62,69,None,67,65,63,None,62,65,62,60,57,None]
for a,b,mood in SEC:
    P=warm if mood in("warm","lift","end") else prog;t=a;i=0
    while t<b-.05:
        c=P[(i//16)%4];s=i%16
        if s==0:
            d=min(16*B/2,b-t)+.4;add(mus,pad(c+[c[0]-12],d,1300 if mood=="lift" else 750),t,.34)
        if mood!="dark" and mood!="hook":
            if s%8==0:add(mus,kick(),t,.55)
            if s%8 in(3,6) :add(mus,doira(),t,.34,-.2)
            if s%4==2:add(mus,doira(True),t,.3,.25)
            if s%8==4 and mood!="warm":add(mus,clap(),t,.3)
            if mood!="warm":add(mus,hat(),t+B/4,.35,.4)
            if s%4==0:add(mus,bass(c[0]-12,B*1.6),t,.36)
        if mood=="dark" and s%8==0:add(mus,kick(),t,.5);add(mus,kick(),t+.22,.3)
        n=riff[s]
        if n and mood not in("dark",):
            q=min((x+12*o for x in c+[c[0]+7] for o in(0,1,2)),key=lambda x:abs(x-n)) if mood in("warm","lift","end") else n
            add(mus,pluck(q,1.3,.6 if mood=="lift" else .4),t+(R.uniform(0,.006)),.42,.15)
        t+=B/2;i+=1
t=T(1.6);
# ---- sfx
def whoosh(d=.55,up=True):
    n=int(d*SR);x=R.normal(0,1,n);o=np.zeros(n);k=np.linspace(0,1,n);env=np.sin(np.pi*k**(1.6 if up else .7))**2
    for lo,c in((350,.25),(900,.5),(2400,.75)):o+=f(f(x,"high",lo),"low",lo*2.6)*np.exp(-((k-c)*3.2)**2)
    return o*env*.9
def impact():
    t=T(1.5);return np.tanh(2.2*np.sin(2*np.pi*(36*t+70*(1-np.exp(-t*18))/18))*np.exp(-t*3.2))*.8+f(R.normal(0,1,len(t)),"low",2600)*np.exp(-t*26)*.7
def riser(d):
    n=int(d*SR);k=np.linspace(0,1,n);x=f(R.normal(0,1,n),"high",1200)*.35;p=np.cumsum(180*2**(k*2.2))/SR;return (x+.25*np.sin(2*np.pi*p))*k**2.6*.8
def tick(): t=T(.04);return np.sin(2*np.pi*2300*t)*np.exp(-t*150)*.5
def pop(): t=T(.12);return np.sin(2*np.pi*(420*t+500*t*t*4))*np.exp(-t*34)*.6
def glitch(d=.35):
    n=int(d*SR);x=np.sign(np.sin(2*np.pi*np.repeat(R.uniform(80,1800,n//1400+1),1400)[:n]*np.arange(n)/SR))*np.repeat(R.integers(0,2,n//900+1),900)[:n];return f(x,"low",5000)*.3
def scratch():
    t=T(.45);fr=700+900*np.sin(2*np.pi*3.4*t);return f(np.sign(np.sin(2*np.pi*np.cumsum(fr)/SR))*.3+R.normal(0,1,len(t))*.35,"band" if 0 else "low",3800)*np.exp(-t*3)*np.minimum(1,(.45-t)/.05)
def stamp(): t=T(.5);return np.sin(2*np.pi*72*t)*np.exp(-t*14)*1.1+f(R.normal(0,1,len(t)),"low",1700)*np.exp(-t*48)*1.3
def shimmer():
    t=T(1.6);return sum(np.sin(2*np.pi*hz(m)*t+i)*np.exp(-t*(2.2+i*.4)) for i,m in enumerate((86,89,93,98)))*.12*np.minimum(1,t/.01)
FX=dict(whoosh=whoosh,impact=impact,tick=tick,pop=pop,glitch=glitch,scratch=scratch,stamp=stamp,shimmer=shimmer)
for e in json.load(open(H+"/sfx.json")):
    x=riser(e["d"]) if e["s"]=="riser" else FX[e["s"]]();add(sfx,x,e["t"]-(e["d"] if e["s"]=="riser" else .28 if e["s"]=="whoosh" else 0),e.get("g",.5),e.get("p",0))
ir=f(R.normal(0,1,int(1.8*SR))*np.exp(-T(1.8)*3.8),"low",5200);ir/=np.sqrt((ir**2).sum())
rv=lambda b,w:np.stack([b[c]+w*fftconvolve(b[c],ir)[:N] for c in(0,1)])
mus=rv(mus,.28);sfx=rv(sfx,.16);mus/=np.abs(mus).max();mus*=np.minimum(1,(DUR-np.arange(N)/SR)/1.0)
# ovoz ostida musiqani pasaytirish (sidechain)
e=np.sqrt(np.convolve(v**2,np.ones(2400)/2400,"same"));e=np.clip(e/.05,0,1);k=1200;e=np.convolve(np.pad(e[::48],k//10,mode="edge"),np.hanning(240)/np.hanning(240).sum(),"same")[k//10:-(k//10)]
e=np.interp(np.arange(N),np.arange(len(e))*48,e)
mus*=.46*(1-.60*e)
rms=lambda x:20*np.log10(np.sqrt((x[...,v_on]**2).mean())+1e-9)
v_on=np.abs(e)>.8; v*=10**((-17-rms(v))/20)
print("ovoz %.1f dB | musiqa %.1f dB | sfx %.1f dB (nutq paytida RMS)"%(rms(v),rms(mus),rms(sfx)))
mix=v[None]+mus+sfx*.5
sf.write(W+"/pre.wav",mix.T,SR,subtype="FLOAT")
j=json.loads(re.search(r"\{[^{}]*\}",ff("-i",W+"/pre.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"),re.S)[0])
g=-14-float(j["input_i"]);OUT=H+"/../public/audio/mix.wav"
ff("-i",W+"/pre.wav","-af",f"volume={g}dB,aresample=192000,alimiter=limit=0.80:attack=2:release=60:level=false,aresample=48000",OUT)
print(re.findall(r"I:\s+\S+ LUFS|Peak:\s+\S+ dBFS",ff("-i",OUT,"-af","ebur128=peak=true","-f","null","-"))[-2:])
