"""Voice clean-up, original score and sound design (all synthesised here, no third-party audio).
usage: audio.py VOICE.mp3 OUT.wav"""
import sys,subprocess,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; DUR=1982/30; N=int(DUR*SR); rng=np.random.default_rng(7)
voice,out=sys.argv[1:3]
subprocess.run(["ffmpeg","-v","error","-y","-i",voice,"-af",
 "highpass=f=75,afftdn=nr=8:nf=-55,equalizer=f=220:t=q:w=1.1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=10500:t=h:w=1:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=3,loudnorm=I=-15:TP=-2:LRA=7",
 "-ar",str(SR),"-ac","1","/tmp/voice_clean.wav"],check=True)
v,_=sf.read("/tmp/voice_clean.wav"); v=np.pad(v,(0,max(0,N-len(v))))[:N]
def flt(x,kind,fc,o=2): return sosfilt(butter(o,fc,kind,fs=SR,output="sos"),x)
def T(d): return np.arange(int(d*SR))/SR
music=np.zeros((N,2)); fx=np.zeros((N,2)); send=np.zeros(N)
def put(bus,x,t,g=1,pan=0,rev=0):
    i=int(t*SR); 
    if i>=N: return
    x=x[:N-i]; bus[i:i+len(x),0]+=x*g*min(1,1-pan); bus[i:i+len(x),1]+=x*g*min(1,1+pan)
    if rev: send[i:i+len(x)]+=x*g*rev
hz=lambda m:440*2**((m-69)/12)
def pad(ms,d,cut=900):
    t=T(d); x=sum(np.sin(2*np.pi*hz(m)*k*(1+dt)*t+rng.random()*6)/k**1.4 for m in ms for k in(1,2,3,4) for dt in(-.0025,.0025))
    return flt(x/len(ms)/4,"low",cut)*np.minimum(1,np.minimum(t/1.0,(d-t)/1.0).clip(0))
def piano(m,d=2.4):
    t=T(d); return sum(np.sin(2*np.pi*hz(m)*k*(1+.0004*k*k)*t)*np.exp(-t*(1.6+k*.9))/k**1.3 for k in range(1,8))*np.minimum(1,t/.004)
def pluck(m,d=.5):
    t=T(d); return sum(np.sin(2*np.pi*hz(m)*k*t)*np.exp(-t*(7+3*k))/k for k in range(1,6))*np.minimum(1,t/.002)
def bass(m,d=.32):
    t=T(d); return np.tanh(1.6*(np.sin(2*np.pi*hz(m)*t)+.35*np.sin(4*np.pi*hz(m)*t)))*np.exp(-t*5)*np.minimum(1,t/.005)*np.minimum(1,(d-t)/.03)
def kick(): t=T(.38); return np.sin(2*np.pi*(46*t+ 110/28*(1-np.exp(-t*28))))*np.exp(-t*9)
def clap(): t=T(.25); return flt(rng.normal(size=len(t)),"band",[1100,5200])*np.exp(-t*20)*.6
def hat(): t=T(.06); return flt(rng.normal(size=len(t)),"high",8000)*np.exp(-t*70)*.4
def whoosh(d=.5,lo=300,hi=5000):
    n=int(d*SR); x=rng.normal(size=n); p=np.linspace(0,1,n); o=np.zeros(n); e=np.sin(np.pi*p**1.5)**2
    for i,(a,b) in enumerate(zip(np.geomspace(lo,hi,7)[:-1],np.geomspace(lo,hi,7)[1:])): o+=flt(x,"band",[a,b])*np.exp(-((p-(i+.5)/6)/.22)**2)
    return o*e
def impact(big=1):
    t=T(1.6); return np.tanh(2*np.sin(2*np.pi*(38*t+ 90/18*(1-np.exp(-t*18)))))*np.exp(-t*3.2)*big+flt(rng.normal(size=len(t)),"low",2600)*np.exp(-t*22)*.8
def riser(d):
    t=T(d); p=t/d; return (flt(rng.normal(size=len(t)),"band",[700,7000])*.5+np.sin(2*np.pi*(180*t+260*t*t/d))*.25)*p**2.6*np.minimum(1,(d-t)/.02)
def pop(f=620): t=T(.12); return np.sin(2*np.pi*(f*t+ f*2.2*t*t))*np.exp(-t*34)
def tick(): t=T(.03); return flt(rng.normal(size=len(t)),"band",[2200,6000])*np.exp(-t*190)
def ding(m): t=T(.9); return (np.sin(2*np.pi*hz(m)*t)+.4*np.sin(2*np.pi*hz(m)*2.76*t))*np.exp(-t*7)
def shutter(): return np.concatenate([tick()*1.5,np.zeros(int(.045*SR)),tick()])
def amb(d,kind,fc): t=T(d); x=flt(rng.normal(size=len(t)),kind,fc); return x*np.minimum(1,np.minimum(t/.25,(d-t)/.25).clip(0))
B=60/96 # beat, 96 bpm
# --- score: cold minor (Moscow) -> prayer -> bright (today) -> reflection
put(music,pad([26,38,45],5.2,500),0,.5)
for i in range(int(4.3/(B/2))): put(music,tick(),i*B/2,.5,pan=.3*(-1)**i,rev=.2)
prog=[[38,53,57,62],[34,53,58,62],[41,53,57,60],[36,52,55,60]]
for b in range(7): 
    t0=4.5+b*4*B; c=prog[b%4]
    if t0>20.8: break
    put(music,pad(c[1:],4*B+.9,1000),t0,.42,rev=.2)
    for k in range(8):
        if t0+k*B/2<21: put(music,bass(c[0]),t0+k*B/2,.34 if k%2==0 else .2)
    for k,n in enumerate([c[3],c[2],c[3]+3 if b%2 else c[3]+5,c[2]]): 
        if t0+k*B<21: put(music,piano(n+12),t0+k*B,.10,pan=.2,rev=.6)
for t0,c in((21,[38,50,57,65]),(24.0,[41,53,60,69]),(26.9,[38,50,53,57]),(31.2,[34,50,53,58])): put(music,pad(c,4.6,800),t0,.5,rev=.4)
for i in range(int(7.2/B)): put(music,tick(),27+i*B,.55,pan=.25*(-1)**i,rev=.3); put(music,bass(26 if i<7 else 34,.5),27+i*B,.3)
for t0,c in((35.8,[38,57,62,65]),(38.3,[34,58,62,65]),(40.6,[41,57,60,69])): put(music,pad(c,3.6,1500),t0,.6,rev=.8); [put(music,piano(m+12,3),t0+.35*k,.12,pan=.3*(k-1),rev=1) for k,m in enumerate(c[1:])]
bright=[[41,57,60,65],[36,55,60,64],[38,57,62,65],[34,58,62,65]]
def groove(t0,t1,g=1,drums=True):
    b=0
    while t0+b*B/2<t1-.05:
        t=t0+b*B/2; c=bright[(b//8)%4]
        if b%8==0: put(music,pad(c[1:],4*B+.6,2200),t,.42*g,rev=.3)
        put(music,bass(c[0]),t,(.36 if b%2==0 else .22)*g); put(music,pluck(c[1+[0,2,1,2,0,1,2,1][b%8]]+12),t,.12*g,pan=.4*(-1)**b,rev=.5)
        if drums:
            if b%4==0: put(music,kick(),t,.55*g)
            if b%4==2: put(music,clap(),t,.3*g,rev=.3)
            put(music,hat(),t+B/4,.18*g)
        b+=1
groove(42.85,54.45)
for t0,c in((54.45,[38,57,62,65]),(57.3,[34,58,62,65]),(59.4,[36,55,60,64])): put(music,pad(c,3.4,1200),t0,.5,rev=.5); [put(music,piano(m+12,3),t0+.45*k,.12,rev=.9) for k,m in enumerate(c[1:])]
groove(60.85,66.0,.8)
# --- sound design, on the picture cuts
W=lambda t,g=.5,p=0:put(fx,whoosh(),t-.28,g,p,.15)
I=lambda t,g=.6:put(fx,impact(),t,g,0,.25)
I(0,.55)
for t in(.2,1.72): put(fx,pop(),t,.42,.3,.2)
W(1.6,.55,.3);W(1.95,.35); I(3.06,.75); W(4.85,.5,-.3); I(5.2,.4); W(7.4,.45); W(7.95,.5); put(fx,ding(74),8.3,.13,0,.5); W(9.3,.45,.3); I(9.42,.5)
for i,t in enumerate((10.57,10.77,10.9)): put(fx,pop(480+90*i),t,.32,0,.2)
W(12.1,.4,-.3)
for i in range(4): put(fx,pop(420+i*50),12.2+i/3,.26); put(fx,whoosh(.28,400,2500)[::-1],12.36+i/3,.16)
W(13.95,.45); put(fx,shutter(),14.03,.4); W(15.95,.6,.3)
put(fx,amb(1.5,"band",[60,900])*np.linspace(.4,1.4,int(1.5*SR)),15.75,.5) # train arriving
I(17.27,.75); put(fx,shutter(),17.12,.5); put(fx,amb(3.9,"band",[1800,5200]),17.15,.022)
for t in(17.98,18.4,18.8): put(fx,ding(88),t,.05)
I(19.57,.5); I(20.06,.75)
put(fx,amb(2.6,"low",420),20.95,.16)
W(23.4,.4); put(fx,whoosh(1.5,200,3000),23.5,.35,.2,.3); put(fx,ding(77),24.0,.12,0,.5)
put(fx,amb(1.0,"band",[120,2200])*np.linspace(.5,1.2,SR),24.45,.42); W(24.6,.4); I(25.43,.35); I(25.9,.3)
W(26.95,.4)
for i in range(5): put(fx,tick(),27.2+i*.27,.4,.2)
put(fx,pop(520),28.76,.5,-.3,.2); put(fx,amb(3,"band",[60,500]),28.4,.12)
W(31.25,.5,.3); put(fx,riser(1.1),31.42,.22); I(32.52,.85); I(33.08,.5); W(34.25,.45); put(fx,riser(1.4),34.4,.16)
put(fx,whoosh(1.8,150,1500),35.9,.3,0,.6); put(fx,riser(1.9),40.95,.34); I(42.87,.7); I(43.18,.55)
W(44.1,.5)
for i in range(9): put(fx,ding(79+[0,4,7][i%3]),44.37+i/6+.35,.075,.3*(-1)**i,.4)
W(45.95,.45); put(fx,ding(84),46.15,.14,0,.5); W(47.05,.45,-.3); W(49.75,.5); I(50.0,.4); W(50.75,.55); I(50.8,.6)
W(52.0,.55,.3); I(52.1,.5); put(fx,amb(2.4,"band",[50,260]),52.0,.4); W(52.95,.45); W(53.7,.45,-.3)
put(fx,whoosh(1.4,150,2000),54.45,.25,0,.5)
for i in range(6): put(fx,pop(500+60*i),54.68+[.1,.52,.7,.87,1.05,1.4][i],.16)
I(58.12,.4); put(fx,riser(1.6),59.3,.26); I(61.11,.85); I(61.5,.45); W(62.35,.5); I(63.35,.3)
W(64.8,.45); 
for i in range(16): put(fx,tick(),64.98+i*.065,.28,rng.random()*.4-.2)
# reverb, ducking, master
t=T(2.6); ir=np.stack([rng.normal(size=len(t))*np.exp(-t*2.6) for _ in(0,1)],1); ir=np.stack([flt(flt(ir[:,k],"low",5200),"high",180) for k in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(send,ir[:,k])[:N] for k in(0,1)],1)
env=np.sqrt(flt(v**2,"low",5,1).clip(0)); duck=1/(1+(env/.05)**1.2*.75); duck=np.minimum(1,flt(duck,"low",6,1).clip(0))
rms=lambda x:np.sqrt((x**2).mean())
music+=wet*.9; music*=(rms(v)*.34)/rms(music); fx*=.20/ .6
mix=v[:,None]*1.0+music*duck[:,None]*1.25+fx*(.55+.45*duck[:,None])
fade=np.minimum(1,(DUR-np.arange(N)/SR)/.35).clip(0); mix*=fade[:,None]
sf.write("/tmp/premix.wav",mix/max(1,np.abs(mix).max()/.98),SR,subtype="PCM_24")
print("voice rms",20*np.log10(rms(v)),"music(ducked)",20*np.log10(rms(music*duck[:,None]*1.25)),"fx",20*np.log10(rms(fx)))
subprocess.run(["ffmpeg","-v","error","-y","-i","/tmp/premix.wav","-af","loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000,alimiter=limit=0.88:level=false","-ar","48000","-c:a","pcm_s16le",out],check=True)
