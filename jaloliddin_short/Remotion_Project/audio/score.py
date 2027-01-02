"""Original musiqa + SFX noldan sintez qilinadi (mualliflik huquqi muammosiz), so'ng ovoz bilan miks.
python3 score.py <voice.mp3> <chiqish.wav>"""
import numpy as np,subprocess,sys,json,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=93.73;N=int(D*SR);R=np.random.default_rng(7)
here=os.path.dirname(os.path.abspath(__file__))
sh=json.load(open(os.path.join(here,'../src/data/shots.json')))
def flt(x,f,t,o=2):return sosfilt(butter(o,np.array(f)/(SR/2),t,output='sos'),x)
def tt(d):return np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
mus=np.zeros((N,2));sfx=np.zeros((N,2));rev=np.zeros((N,2))
def add(b,x,t,g=1,p=0,send=0):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];l,r=np.cos((p+1)*np.pi/4),np.sin((p+1)*np.pi/4)
    s=np.stack([x*l,x*r],1)*g;b[i:i+len(x)]+=s
    if send:rev[i:i+len(x)]+=s*send
# ---- asboblar
def piano(m,d=2.6,v=1):
    t=tt(d);f=hz(m);x=sum((.62**k)*np.sin(2*np.pi*f*(k+1)*np.sqrt(1+.0004*(k+1)**2)*t)*np.exp(-t*(1.5+k*1.1)) for k in range(7))
    x+=flt(R.normal(size=len(t)),2500,'low')*np.exp(-t*90)*.25;return x*v*np.minimum(1,t/.003)*np.minimum(1,(d-t)/.1)
def pad(ms,d):
    t=tt(d);x=np.zeros(len(t))
    for m in ms:
        for dt in(-.07,.0,.08):
            f=hz(m+dt);ph=R.random()*6.28;x+=sum(np.sin(2*np.pi*f*k*t+ph*k)/k**1.4 for k in range(1,8))
    e=np.minimum(1,t/.7)*np.minimum(1,(d-t)/.7);return flt(x,1100,'low')*np.clip(e,0,1)/len(ms)/3
def bass(m,d):
    t=tt(d);f=hz(m);x=np.tanh(1.8*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)));return x*np.minimum(1,t/.006)*np.exp(-t*2.6)*np.minimum(1,(d-t)/.03)
def kick():
    t=tt(.42);return np.sin(2*np.pi*(46*t+22*(1-np.exp(-t*28))/6))*np.exp(-t*9)+R.normal(size=len(t))*np.exp(-t*400)*.15
def hat(d=.06):
    t=tt(d);return flt(R.normal(size=len(t)),7500,'high')*np.exp(-t*75)
def clap():
    t=tt(.24);x=flt(R.normal(size=len(t)),[900,5200],'band');return x*(np.exp(-t*24)+.6*np.exp(-np.abs(t-.012)*300))
def pluck(m):
    t=tt(.55);f=hz(m);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+3*k))/k for k in range(1,6))*np.minimum(1,t/.002)
# doira (o'zbek frame drum) — milliy ohang
def doum():
    t=tt(.5);return np.sin(2*np.pi*(92*t+5*(1-np.exp(-t*30))/3))*np.exp(-t*8)+flt(R.normal(size=len(t)),900,'low')*np.exp(-t*40)*.6
def tak():
    t=tt(.16);return flt(R.normal(size=len(t)),[1800,6500],'band')*np.exp(-t*42)+np.sin(2*np.pi*410*t)*np.exp(-t*40)*.4
_g={}
def gtr(m,d=2.2):  # akustik gitara: Karplus-Strong
    if (m,d) in _g:return _g[m,d]
    n=int(d*SR);P=max(2,int(SR/hz(m)));x=np.zeros(n);b=flt(R.uniform(-1,1,P),4200,'low');x[:P]=b
    for k in range(P,n,P-1):
        e=min(n,k+P-1);y=x[k-P:e-P];z=np.concatenate([[x[k-P-1] if k>P else 0],y[:-1]]);x[k:e]=.4985*(y+z)
    x=x-.45*np.concatenate([np.zeros(P//5),x])[:n];x=x+.5*flt(x,[90,260],'band');x*=np.minimum(1,(d-tt(d)[:n])/.15);_g[m,d]=x/np.abs(x).max();return _g[m,d]
# ---- musiqa: 100 bpm, re minor, gitara arpedjiosi yetakchi
B=.6;BAR=2.4
PR=[[50,57,62,65],[46,53,58,62],[41,53,57,60],[48,55,60,64]]
SEC=[(0,6.34,'hook'),(6.34,10.45,'full'),(10.45,24.3,'grow'),(24.3,35.62,'full'),(35.62,48.7,'low'),(48.7,62.7,'warm'),(62.7,75.1,'full'),(75.1,84.7,'warm'),(84.7,86.7,'grow'),(86.7,88.85,'low'),(88.85,93.73,'end')]
sec=lambda t:next((s[2] for s in SEC if s[0]<=t<s[1]),'end')
MEL=[74,77,76,74,72,74,69,None,70,74,77,76,74,72,74,None]
nb=int(D/BAR)+1
for b in range(nb):
    t=b*BAR;c=PR[b%4];s=sec(t+.3)
    add(mus,pad([x+12 for x in c],BAR+.8),t-.05,.30,0,.35)
    for i in range(8):
        q=t+i*B/2;s=sec(q)
        if s in('grow','full','hook','warm','end') or (s=='low' and i%4==0):add(mus,gtr(c[[0,2,3,1,2,3,2,1][i]]+(12 if s!='warm' or i%3==2 else 0)),q,.26 if s=='warm' else .2,(-.45 if i%2 else .45),.35)
    for i in(0,2,4,6):
        m=MEL[(b*4+i//2)%16];q=t+i*B/2
        if m and sec(q)in('low','end'):add(mus,piano(m),q,.13,.15,.6)
        if m and sec(q)in('full','grow','warm'):add(mus,gtr(m+(12 if b%4==3 else 0)),q,.11,-.15,.5)
    for i in range(4):
        q=t+i*B;s=sec(q)
        if s in('hook','full','end'):
            if i in(0,2):add(mus,kick(),q,.62)
            if i in(1,3):add(mus,clap(),q,.16,0,.25)
            for h in(0,.5):add(mus,hat(),q+h*B,.05,.3)
        if s in('grow','full','hook'):
            add(mus,bass(c[0]-12 if c[0]>43 else c[0],B*.9),q,.26)
        if s in('grow','full'):  # usul: dum - tak-tak dum tak
            for off,k in((0,'d'),(.5,'t'),(.75,'t')) if i%2==0 else((0,'t'),(.5,'d')):
                add(mus,doum()if k=='d'else tak(),q+off*B,.20 if k=='d' else .075,-.2,.2)
        if s=='low' and i==0:add(mus,doum(),q,.24,0,.4)
# ---- SFX
def whoosh(d=.42,hi=5200,up=True):
    n=int(d*SR);x=R.normal(size=n);t=np.linspace(0,1,n);o=np.zeros(n);K=14
    for k in range(K):
        a,b=k*n//K,(k+1)*n//K+400;f=300+(hi-300)*np.sin(np.pi*(k+.5)/K)**1.4;y=flt(x,[f*.55,min(f*1.5,20000)],'band');w=np.zeros(n);w[a:b]=1;w=np.convolve(w,np.hanning(801)/400,'same');o+=y*w
    return o*np.sin(np.pi*t**.75)**2
def impact(d=1.5,f=44):
    t=tt(d);x=np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*16))/5))*np.exp(-t*3.4);return np.tanh(1.6*(x+flt(R.normal(size=len(t)),1700,'low')*np.exp(-t*17)*.8))
def riser(d):
    t=tt(d);k=t/d;x=flt(R.normal(size=len(t)),1500,'high')*k**2.6*.5;f=180*2**(k*2.2);return x+np.sin(2*np.pi*np.cumsum(f)/SR)*k**3*.22
def tick(f=2300):
    t=tt(.035);return np.sin(2*np.pi*f*t)*np.exp(-t*170)
def popp(f=620):
    t=tt(.12);return np.sin(2*np.pi*(f*t+900*t*t))*np.exp(-t*34)
def ding(m=86):
    t=tt(1.2);f=hz(m);return(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*6))*np.exp(-t*4.2)
def glitch():
    t=tt(.2);x=np.sign(np.sin(2*np.pi*(180+900*(np.floor(t*45)%5))*t))*.4+R.normal(size=len(t))*.3;return flt(x*(np.floor(t*60)%3>0),6000,'low')
def crowd(d):
    t=tt(d);x=flt(R.normal(size=len(t)),[450,2800],'band');return x*(1+.25*np.sin(2*np.pi*3.1*t))*np.minimum(1,t/.12)*np.minimum(1,(d-t)/.5)
def shutter():
    x=np.zeros(int(.12*SR));a=flt(R.normal(size=int(.02*SR)),2500,'high')*np.exp(-tt(.02)*160);x[:len(a)]+=a;x[2600:2600+len(a)]+=a*.8;return x
def plane(d):
    t=tt(d);return flt(R.normal(size=len(t)),[90,900],'band')*np.sin(np.pi*t/d)**1.2
sw=1
for s in sh:
    t=s['s']/30;k=s['tr'];sw=-sw
    if k.startswith('whip'):add(sfx,whoosh(.36),t-.17,.42,sw*.45)
    elif k in('zoom','star','door'):add(sfx,whoosh(.5,3600),t-.26,.44)
    elif k=='flash':add(sfx,impact(1.2),t,.40,0,.25);add(sfx,shutter(),t-.01,.22)
    elif k=='leak':add(sfx,whoosh(.8,2300),t-.3,.26,sw*.3,.4)
    elif k=='glitch':add(sfx,glitch(),t-.03,.16)

def scratch():  # plastinka "tirnalishi": hamma narsa to'xtaydi
    t=tt(.45);f=900*np.sin(np.pi*t/.45)**2+120;return flt(R.normal(size=len(t))*.5+np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.4,[300,4000],'band')*np.minimum(1,(.45-t)/.05)
def hum(d):
    t=tt(d);return(np.sin(2*np.pi*100*t)+.4*np.sin(2*np.pi*300*t)+flt(R.normal(size=len(t)),[90,500],'band')*.6)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.1)
def clink(f=2900):
    t=tt(.5);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(9+6*k)) for k in(1,1.48,2.31))
def glass():
    x=impact(.9,70)[:int(.9*SR)]*.6
    for i in range(16):
        c=clink(2200+R.random()*5200)*R.random()*.35;a=int(R.random()**2*.3*SR);n=min(len(c),len(x)-a);x[a:a+n]+=c[:n]
    return x
def paper():
    t=tt(.13);return flt(R.normal(size=len(t)),[1500,9000],'band')*np.exp(-((t-.05)/.03)**2)
def stamp():
    t=tt(.3);return np.sin(2*np.pi*95*t)*np.exp(-t*22)+flt(R.normal(size=len(t)),2600,'low')*np.exp(-t*60)
def flame():
    t=tt(.3);return flt(R.normal(size=len(t)),[500,3500],'band')*np.sin(np.pi*t/.3)**2
def spark(d=.8):
    x=np.zeros(int((d+.6)*SR))
    for i in range(14):
        c=ding(84+int(R.integers(0,5))*3)[:int(.5*SR)]*.2;a=int(i/14*d*SR);n=min(len(c),len(x)-a);x[a:a+n]+=c[:n]*(1-i/18)
    return x
def chalk(d=.35):
    t=tt(d);return flt(R.normal(size=len(t)),[2200,7500],'band')*(np.abs(np.sin(t*40))**3)*np.minimum(1,(d-t)/.05)
def bell(d=1.1):  # maktab qo'ng'irog'i
    t=tt(d);return sum(np.sin(2*np.pi*f*t)/k for k,f in((1,1240),(1.5,2480),(2,3310)))*(.55+.45*np.sign(np.sin(2*np.pi*17*t)))*np.minimum(1,(d-t)/.35)
def printer(d=.2):
    t=tt(d);return flt(np.sign(np.sin(2*np.pi*88*t))*.5+R.normal(size=len(t))*.4,[500,5200],'band')*np.minimum(1,(d-t)/.03)
def laugh(d=1.4,p=1):  # buzilgan "ha-ha" sintezi
    t=tt(d);e=np.maximum(0,np.sin(2*np.pi*4.6*t))**2;f=(190-30*t)*p;x=np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.06*e))/SR))*.3+R.normal(size=len(t))*.35
    return (flt(x,[650,1150],'band')+.6*flt(x,[1700,2600],'band'))*e*np.minimum(1,(d-t)/.3)
def snap():  # sim uzilishi
    t=tt(1.6);f=330*np.exp(-t*1.1)+60;x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*5)*.35;x+=np.sin(2*np.pi*1900*t)*np.exp(-t*16)*.6;x[:400]+=R.normal(size=400);return x
def blow():
    t=tt(.7);return flt(R.normal(size=len(t)),[300,2400],'band')*np.sin(np.pi*np.minimum(1,t/.7)**.5)**2
def fire(d):
    t=tt(d);x=flt(R.normal(size=len(t)),[120,1400],'band')*.5;
    for i in range(int(d*26)):a=int(R.random()*(len(t)-400));x[a:a+200]+=R.normal(size=200)*np.exp(-np.arange(200)/40)*R.random()*1.3
    return x*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.25)
# --- HOOK
add(sfx,impact(1.8,40),0,.75,0,.3);add(sfx,chalk(.45),0,.5,-.2);add(sfx,impact(1,52),.42,.6,0,.2);add(sfx,chalk(.3),.95,.5)
add(sfx,bell(1.0),1.38,.13,.3,.3)
for i in range(6):add(sfx,tick(1800),1.5+i*.16,.22,.4)
add(sfx,stamp(),2.74,.95,0,.2);add(sfx,impact(.9,58),2.74,.4);add(sfx,chalk(.2),4.0,.5)
add(sfx,chalk(.28),4.45,.5);add(sfx,spark(.7),4.86,.35,0,.4);add(sfx,impact(1.1,50),5.3,.5,0,.3);add(sfx,riser(.8),5.5,.2)
add(sfx,crowd(4.2),6.3,.24,0,.2);add(sfx,impact(1.6,42),6.36,.6,0,.4)
for i in range(22):add(sfx,tick(1900+i*40),8.22+(i/22)**1.6*1.0,.10,.1)
add(sfx,ding(84),9.25,.2,0,.5)
for i in range(7):add(sfx,popp(560+i*70),9.42+i*.11,.16,-.5+i/6)
add(sfx,impact(1.1,48),10.72,.5,0,.3);add(sfx,glitch(),11.5,.10);add(sfx,popp(),12.5,.25)
for i in range(4):add(sfx,chalk(.16),13.55+i*.2,.45,-.4+i*.25)
add(sfx,popp(700),13.84,.3);add(sfx,popp(900),15.1,.25)
add(sfx,paper(),15.62,.6);add(sfx,chalk(.5),16.5,.5,.2)
for i in range(5):add(sfx,stamp(),17.45+i*4/30,.38,-.1+i*.15)
for i in range(6):add(sfx,whoosh(.4,3800),18.4+[0,.07,.27,.47,.67,.83][i],.22,-.7+i*.28)
for k in(19.9,20.1,20.43,20.77,21.58):add(sfx,printer(),k,.24,-.1)
add(sfx,ding(88),21.95,.16,0,.4);add(sfx,impact(1,50),23.36,.45,0,.3)
# --- YO'L
add(sfx,crowd(1.4),24.4,.12,0,.5);add(sfx,impact(1.3,46),26.72,.7,0,.3);add(sfx,stamp(),26.76,.6)
add(sfx,impact(1,52),28.7,.3,0,.3);add(sfx,clink(1500),29.72,.3,.1,.3)
for q in(30.52,30.97,31.37):add(sfx,clink(1100+q*9),q,.26,0,.3);add(sfx,stamp(),q,.4)
add(sfx,riser(.7),31.1,.24);add(sfx,crowd(1.9),31.75,.22);add(sfx,impact(1.5,42),32.34,.6,0,.4);add(sfx,spark(),32.4,.25,0,.4)
for i in range(10):add(sfx,gtr(50+[0,2,3,5,7,9,10,12,14,15][i]+12,1.2),33.75+(i/10)**.85*1.45,.22,-.3+i*.06,.4)
add(sfx,spark(),35.25,.4,0,.5)
# --- TAN OLMADI
add(sfx,scratch(),35.62,.42);add(sfx,impact(2,34),35.78,.55,0,.6);add(sfx,hum(2.6),35.9,.05)
for i in range(8):add(sfx,stamp(),37.24+i*.1,.13,-.7+i*.2)
add(sfx,impact(1.2,44),37.86,.55,0,.4)
for i in range(7):add(sfx,clink(1700+R.random()*900),38.7+i*.16,.06,R.random()-.5,.5)
add(sfx,stamp(),40.14,1.1,0,.4);add(sfx,impact(1.2,48),40.14,.6,0,.4)
for q in(41,41.25,41.5,42.3,42.5,42.7):add(sfx,popp(480+R.random()*300),q,.3,R.random()-.5)
add(sfx,impact(.9,60),41.78,.4);add(sfx,popp(360),41.78,.45)
for i in range(10):add(sfx,tick(700+i*60),43.8+i*.05,.16,-.4+i*.08)
add(sfx,impact(1,50),43.88,.4,0,.3)
for i,(q,p,pn) in enumerate(((44.95,1,-.6),(45.15,1.5,.6),(45.4,.75,0))):add(sfx,laugh(1.3,p),q,.36,pn,.5)
add(sfx,impact(1.1,46),45.3,.6,0,.3)
for q in(47.17,47.62,48.12):add(sfx,impact(1.5,36),q,.85,0,.4);add(sfx,stamp(),q,.7)
# --- JAVOB
add(sfx,paper(),48.75,.6,0,.4);add(sfx,riser(1.2),49.15,.18,0,.4);add(sfx,spark(1.1),50.36,.4,0,.6);add(sfx,impact(1.6,40),50.36,.5,0,.4)
add(sfx,chalk(1.2),51.4,.18)
for q,d in((53.28,.7),(54.3,.33),(54.9,.9),(56.05,.45)):add(sfx,chalk(d),q,.34,.2)
add(sfx,stamp(),56.38,.9,.3,.3);add(sfx,ding(81),56.42,.16,.2,.5)
add(sfx,impact(1,54),57.3,.35,0,.3);add(sfx,riser(.8),60.3,.24,0,.3);add(sfx,whoosh(.6,3000),60.75,.45);add(sfx,impact(2,38),61.44,.75,0,.6)
# --- MASHHUR
for q in(63.72,65.32):add(sfx,whoosh(.34),q,.4,.2);add(sfx,stamp(),q+.15,.3)
add(sfx,crowd(3),66.9,.22,0,.3);add(sfx,impact(1.5,44),67.86,.65,0,.4)
add(sfx,stamp(),69.4,.5)
for i in range(4):add(sfx,whoosh(.26,4200),70.8+i*.1,.28,-.6+i*.4);add(sfx,stamp(),70.98+i*.1,.35,-.6+i*.4)
add(sfx,stamp(),71.92,.8,0,.2);add(sfx,ding(79),71.92,.16,0,.5)
add(sfx,crowd(2.1),73.1,.26,0,.3);add(sfx,impact(1.3,46),73.84,.5,0,.3)
add(sfx,plane(2),75.1,.45,0,.3);add(sfx,impact(1.4,42),75.97,.4,0,.5);add(sfx,hum(2.6),77.0,.03)
add(sfx,popp(400),78.68,.3,-.3)
# --- SIM
add(sfx,whoosh(.35,2200),79.98,.35,.5);add(sfx,clink(700),80.1,.25);add(sfx,popp(),80.3,.2);add(sfx,popp(700),80.75,.2)
add(sfx,snap(),81.78,.85,.1,.7);add(sfx,impact(1,56),81.78,.35)
add(sfx,fire(2.0),82.85,.5,0,.2);add(sfx,impact(1.4,44),83.62,.5,0,.4)
for i,q in enumerate((84.95,85.45,85.85)):add(sfx,ding(76+i*3),q,.18,-.3+i*.3,.3);add(sfx,stamp(),q-.2,.35)
add(sfx,blow(),87.85,.7);add(sfx,impact(2.2,32),88.27,.7,0,.7)
# --- SAVOL
add(sfx,impact(1.1,48),88.87,.45);add(sfx,impact(1.2,46),91.48,.65,0,.3);add(sfx,popp(520),91.2,.3,-.5);add(sfx,popp(760),91.5,.3,.5)
for i in range(13):add(sfx,tick(1700+R.random()*500),92.32+i/.62/30,.10)
# reverb
ir=R.normal(size=(int(1.9*SR),2))*np.exp(-tt(1.9)*3.4)[:,None];ir=np.stack([flt(ir[:,i],[250,5200],'band')for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(rev[:,i],ir[:,i])[:N]for i in(0,1)],1)
# ---- ovoz: tozalash, EQ, de-esser, kompressor (tembr saqlanadi)
VF='afftdn=nr=6:nf=-55,highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.2,equalizer=f=3200:t=q:w=1:g=1.6,equalizer=f=11000:t=h:w=4000:g=1.2,deesser=i=0.25,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=120:makeup=3dB,loudnorm=I=-15.5:TP=-2:LRA=9'
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-af',VF,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
v=v[1200:] # filtr kechikishi 25 ms
v=np.pad(v,(0,max(0,N-len(v))))[:N]
env=np.sqrt(np.maximum(1e-9,sosfilt(butter(1,5/(SR/2),output='sos'),v**2)));duck=1-.56*np.clip(env/.07,0,1);duck=sosfilt(butter(1,4/(SR/2),output='sos'),duck-1)+1
mus*=.62/np.abs(mus).max();bed=mus+wet*.26
T=np.arange(N)/SR;stop=np.ones(N)
for a,b in((35.6,36.6),(45.0,46.9),(81.75,82.9),(88.1,88.85)):stop*=1-np.clip((T-a)/.05,0,1)*np.clip((b-T)/.25,0,1)*.94
bed=bed*stop[:,None]
fade=np.minimum(1,(D-np.arange(N)/SR)/.7)[:,None]
# ovoz diapazonida musiqaga joy ochish
bed=bed-.35*np.stack([flt(bed[:,i],[1500,4200],'band')for i in(0,1)],1)
sfd=(1-.28*np.clip(env/.07,0,1))[:,None]
m=(bed*duck[:,None]*.95+sfx*.55*sfd)*fade+np.stack([v,v],1)
m=np.tanh(m*1.02)/np.tanh(1.02)*.98
for n,x in(('m_only',bed*duck[:,None]*.95),('s_only',sfx*.55*sfd),('v_only',np.stack([v,v],1))):print(n,'RMS dB',round(20*np.log10(np.sqrt((x**2).mean())),1),'peak',round(np.abs(x).max(),2))
wavfile.write('/tmp/_mix.wav' if len(sys.argv)<3 else sys.argv[2]+'.raw.wav',SR,(m*32767/max(1,np.abs(m).max())).astype(np.int16))
subprocess.run(['ffmpeg','-v','error','-y','-i',sys.argv[2]+'.raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=8:print_format=summary','-ar',str(SR),sys.argv[2]],check=True);os.remove(sys.argv[2]+'.raw.wav')
