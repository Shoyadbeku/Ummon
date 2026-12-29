"""Original musiqa + SFX noldan sintez qilinadi (mualliflik huquqi muammosiz), so'ng ovoz bilan miks.
python3 score.py <voice.mp3> <chiqish.wav>"""
import numpy as np,subprocess,sys,json,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=73.4;N=int(D*SR);R=np.random.default_rng(21)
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
# ---- musiqa: 108 bpm, lya minor
B=60/108;BAR=4*B
PR=[[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62]]
SEC=[(0,3.24,'hook'),(3.24,12.1,'full'),(12.1,19.24,'grow'),(19.24,25.16,'low'),(25.16,30.5,'full'),(30.5,34.0,'low'),(34.0,41.2,'grow'),(41.2,50.0,'full'),(50.0,54.9,'low'),(54.9,59.3,'full'),(59.3,65.1,'grow'),(65.1,68.8,'low'),(68.8,73.4,'end')]
sec=lambda t:next((s[2] for s in SEC if s[0]<=t<s[1]),'end')
MEL=[76,None,79,81,77,None,76,72,79,None,76,79,74,None,71,None]
nb=int(D/BAR)+1
for b in range(nb):
    t=b*BAR;c=PR[b%4];s=sec(t+.3)
    add(mus,pad([x+12 for x in c],BAR+.8),t-.05,.30,0,.35)
    for i in range(8):
        q=t+i*B/2;s=sec(q)
        if s in('grow','full','hook') or (s=='low' and i%4==0):add(mus,pluck(c[[0,2,3,1,2,3,2,1][i]]+12+(12 if i%3==2 else 0)),q,.105,(-.5 if i%2 else .5),.4)
    for i in(0,2,4,6):
        m=MEL[(b*4+i//2)%16];q=t+i*B/2
        if m and sec(q)in('low','grow','end'):add(mus,piano(m),q,.13,.15,.6)
        if m and sec(q)=='full':add(mus,piano(m+(12 if b%4==3 else 0)),q,.11,-.15,.5)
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
def reel(d):  # kinoproyektor taqillashi
    x=np.zeros(int(d*SR))
    for i in range(int(d*22)):
        c=tick(700+R.random()*300);p=int(i/22*SR);x[p:p+len(c)]+=c[:len(x)-p]
    return x
def boing():
    t=tt(.5);return np.sin(2*np.pi*(260*t+30*np.sin(2*np.pi*7*t)*np.exp(-t*5)/3))*np.exp(-t*7)
A=lambda *a:add(sfx,*a)
# hook
A(impact(1.8,40),0,.85,0,.3);A(riser(1.3),.08,.16);A(shutter(),.16,.3,-.5);A(shutter(),.55,.3,.5)
for i in range(4):A(tick(1000),1.4+i*4/30,.5);A(ding(72),1.4+i*4/30,.06)
A(impact(1.5,42),1.79,.95,0,.35);A(ding(84),1.8,.14,0,.5);A(reel(.9),2.34,.25)
A(impact(1.4,46),3.3,.5,0,.3);A(crowd(1.2),3.3,.2,0,.3)
for i in range(13):A(ding(76+[0,3,5,7,10,12][i%6]),4.36+(9+i*1.1)/30,.07,-.6+i*.1,.4)
A(popp(500),4.7,.3);A(crowd(1.5),4.9,.12,0,.3)
A(impact(1.6,40),6.3,.6,0,.4);A(shutter(),6.62,.25,.4)
for i in range(18):A(tick(2000+i*45),7.62+(i/18)**1.5*.8,.09,.1)
for i in range(9):A(paper(),8.95+i*.055,.34,.2)
A(stamp(),9.48,.8);A(ding(79),9.5,.12,0,.4)
A(popp(560),11.3,.28)
# xlopushka
A(stamp(),12.25,.35);A(stamp(),12.62,.25,-.3);A(clap(),13.46,1.0,0,.4);A(impact(1.2,52),13.46,.7,0,.35);A(stamp(),13.46,.7)
A(reel(1.9),14.44,.32,0,.2);A(whoosh(1.5,1800),14.6,.25)
for t in(16.4,16.62,16.9):A(shutter(),t,.3,(-.5 if t<16.6 else .5))
A(spark(.9),17.26,.35,0,.4)
for t in(8,17,27,38,48):A(shutter(),17.24+t/30,.32,.5 if t%2 else -.5)
# O Maryam
for i in range(16):A(tick(1900+i*50),19.92+(i/16)**1.5*.7,.09)
A(riser(.9),20.3,.14,0,.2);A(impact(2,36),21.24,.75,0,.5);A(impact(1.2,48),22.12,.4,0,.4)
for i in range(7):A(popp(420+i*70),23.75+i*.12,.16,-.6+i*.2)
A(crowd(1.5),23.7,.16,0,.3)
# komediya / qo'shiq
A(boing(),25.2,.22);A(boing(),26.5,.25,.3);A(popp(700),26.66,.3,-.4);A(popp(820),26.8,.3,.4);A(impact(.9,55),26.88,.4)
A(tick(1800),27.8,.4);A(tick(1800),27.92,.4)
A(crowd(1.8),28.7,.26,0,.3);A(spark(.8),28.75,.2,0,.4)
# sir
A(scratch(),30.42,.42);A(impact(2.2,34),30.62,.7,0,.6);A(hum(2.3),30.7,.03);A(clink(2100),31.9,.2,0,.5);A(riser(.8),32.35,.2);A(stamp(),32.86,.4)
# Kiyev
A(plane(2.6),34.1,.32);A(ding(81),34.1,.1,-.5,.5);A(popp(500),35.7,.3,-.4);A(ding(84),35.72,.12,-.4,.5)
for i in range(4):A(tick(1500+i*200),34.87+(i+1)*.4,.35);A(popp(520+i*80),34.87+(i+1)*.4,.18)
A(impact(1.1,50),37.1,.4,0,.3);A(ding(81),38.3,.1,0,.5);A(popp(560),38.3,.25)
A(whoosh(.5,1500),39.4,.35);A(stamp(),39.62,.5);A(stamp(),40.45,.9);A(spark(.7),40.0,.24,0,.4)
# Indigo
for i in range(14):A(tick(2000+i*50),41.26+(i/14)**1.5*.55,.09)
A(impact(1,48),41.9,.35);A(hum(.5),43.4,.06);A(tick(900),43.38,.6);A(impact(1.2,46),43.6,.4,0,.3)
A(impact(1.4,42),45.56,.7,0,.35);A(spark(.8),45.6,.3,0,.4);A(crowd(1.3),45.55,.24,0,.3)
# javoblar
for i in range(3):A(popp(560+i*120),46.92+i*7/30,.36,(-.4 if i!=1 else .4))
A(impact(1.5,40),48.18,.6,0,.4);A(boing(),48.22,.14);A(impact(1,52),48.74,.45)
for i in range(5):A(whoosh(.2,2600),50.0+i*.08,.16,-.6+i*.3)
for t in(6,15,25,34):A(shutter(),50.02+t/30,.36,.5 if t%2 else -.5)
for i in range(15):A(tick(1300 if i%2 else 1600),51.42+i*7/30,.3,.3)
A(riser(1.4),53.4,.12)
# Gollivud
A(boing(),54.94,.16);A(popp(700),55.42,.3,-.4);A(popp(820),55.56,.3,.4)
A(plane(1.9),56.3,.36,.2);A(impact(1.8,38),56.88,.9,0,.45);A(spark(.8),56.92,.35,0,.5)
# shaxsiy hayot
for i in range(6):A(impact(.35,58),59.34+i*22/30/2,.34 if i%2==0 else .22)
A(clink(2600),59.75,.25,0,.4);A(tick(1200),60.75,.6);A(clink(3300),60.8,.22,0,.4)
A(popp(480),61.9,.3);A(ding(76),62.05,.1,0,.4);A(boing(),62.6,.16);A(popp(760),62.6,.25,.4)
A(ding(88),63.62,.13,0,.6);A(ding(83),63.86,.1,.3,.6);A(spark(.8),63.6,.2,0,.5)
for i in range(6):A(paper(),65.2+i*.12,.3,-.5+i*.2)
A(whoosh(.5,1800),65.9,.35,.4);A(stamp(),66.1,.9,.3);A(impact(1.5,42),66.1,.7,0,.35)
# savol
A(impact(1.2,48),67.7,.45,0,.3);A(whoosh(.8,1600),68.8,.35)
for i in range(13):A(tick(1700+R.random()*500),69.3+i/.8/30,.12)
A(spark(.7),69.8,.25,0,.4);A(riser(.9),69.95,.16);A(impact(1.6,40),70.84,.7,0,.35)
A(popp(500),70.9,.4,-.4);A(popp(640),71.02,.4,.4)
for i in range(15):A(tick(1700+R.random()*500),72.16+i/1.1/30,.10)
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
for a,b in((3.16,3.3),(30.4,31.9),(56.1,56.86)):stop*=1-np.clip((T-a)/.05,0,1)*np.clip((b-T)/.25,0,1)*.94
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
