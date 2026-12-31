"""Original musiqa + SFX noldan sintez qilinadi (mualliflik huquqi muammosiz), so'ng ovoz bilan miks.
python3 score.py <voice.mp3> <chiqish.wav>"""
import numpy as np,subprocess,sys,json,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=102.4;N=int(D*SR);R=np.random.default_rng(77)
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
def ep(m,d=1.5,v=1):  # elektr pianino (FM)
    t=tt(d);f=hz(m);x=np.sin(2*np.pi*f*t+1.5*np.exp(-t*5)*np.sin(2*np.pi*f*2*t))+.12*np.sin(2*np.pi*f*7*t)*np.exp(-t*22);return x*np.exp(-t*2.1)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.1)*v*(1+.12*np.sin(2*np.pi*4.6*t))
def sub(m,d,m2=None):  # 808
    t=tt(d);f=hz(m)*np.ones(len(t))
    if m2:f=hz(m)*(hz(m2)/hz(m))**np.clip((t-d*.55)/(d*.3),0,1)
    f=f*(1+1.2*np.exp(-t*45));return np.tanh(2.1*np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*1.5)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.05)
def snap():
    t=tt(.13);return flt(R.normal(size=len(t)),[1500,4200],'band')*np.exp(-t*55)
# ---- musiqa: 98 bpm, lya minor, elektr pianino + 808 (garmonik minor — "qimmat" kayfiyat)
B=60/98;BAR=B*4
PR=[[57,60,64,71],[53,57,60,64],[50,57,60,65],[52,56,59,62]]
SEC=[(0,1.3,'low'),(1.3,13.0,'full'),(13.0,14.4,'grow'),(14.4,21.9,'full'),(21.9,28.0,'grow'),(28.0,39.8,'full'),(39.8,50.6,'low'),(50.6,56.4,'grow'),(56.4,59.3,'full'),(59.3,64.0,'grow'),(64.0,79.15,'full'),(79.15,88.0,'soft'),(88.0,92.4,'low'),(92.4,96.2,'full'),(96.2,98.3,'grow'),(98.3,102.4,'full')]
sec=lambda t:next((s[2] for s in SEC if s[0]<=t<s[1]),'full')
MEL=[76,None,72,71,69,None,71,72,77,None,76,74,71,None,68,None]
for b in range(int(D/BAR)+1):
    t=b*BAR;c=PR[b%4]
    add(mus,pad([x+12 for x in c],BAR+.8),t-.05,.30,0,.35)
    for k,o in enumerate((0,1.5,2.5)):
        for m in c:add(mus,ep(m+12),t+o*B+R.random()*.008,.075 if k else .1,(m%5-2)*.2,.4)
    for i in range(16):
        q=t+i*B/4;s=sec(q)
        if s in('grow','full') and i%2==0:add(mus,pluck(c[[0,2,3,1,2,3,2,1][i//2]]+24),q,.06,.5 if i%4 else -.5,.5)
        if s=='full':
            if i in(0,7,10):add(mus,kick(),q,.6)
            if i in(4,12):add(mus,clap(),q,.17,0,.25);add(mus,snap(),q,.12)
            if i%2==0 or (b%2 and i in(13,15)):add(mus,hat(),q,.05+.02*(i%4==0),.3)
            if b%4==3 and i>=14:
                for h in range(3):add(mus,hat(.04),q+h*B/12,.035,-.3)
            if i==0:add(mus,sub(c[0]-24 if c[0]>50 else c[0]-12,B*2.4),q,.34)
            if i==10:add(mus,sub(c[0]-24 if c[0]>50 else c[0]-12,B*1.4,c[0]-19),q,.28)
        if s=='grow' and i in(4,12):add(mus,snap(),q,.13,0,.4)
        if s in('grow','low') and i==0:add(mus,sub(c[0]-12,B*3),q,.2)
    for i in range(4):
        m=MEL[(b*4+i)%16];q=t+i*B;s=sec(q)
        if m and s in('low','soft','grow'):add(mus,piano(m+(12 if s=='soft' else 0)),q,.12,.15,.7)
        elif m and b%2:add(mus,piano(m),q,.09,-.15,.5)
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
def cloth(d=.55):
    t=tt(d);return flt(R.normal(size=len(t)),[700,6500],'band')*np.sin(np.pi*t/d)**1.6*(1+.5*np.sin(2*np.pi*17*t))
sw=1
for s in sh:
    t=s['s']/30;k=s['tr'];sw=-sw
    if k.startswith('whip'):add(sfx,whoosh(.36),t-.17,.42,sw*.45)
    elif k in('zoom','star','door'):add(sfx,whoosh(.5,3600),t-.26,.44)
    elif k=='flash':add(sfx,impact(1.2),t,.40,0,.25);add(sfx,shutter(),t-.01,.22)
    elif k=='cloth':add(sfx,cloth(.6),t-.3,.42,sw*.3,.2);add(sfx,impact(1,50),t,.3)
    elif k=='none':pass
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
def wheel(d):  # charx va dastgoh
    t=tt(d);g=np.abs(np.sin(2*np.pi*4.2*t))**12;return flt(R.normal(size=len(t)),[300,2400],'band')*(.25+g)*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.1)
def loomk():
    t=tt(.16);return flt(R.normal(size=len(t)),[250,1900],'band')*np.exp(-t*48)+np.sin(2*np.pi*150*t)*np.exp(-t*34)*.6
def ring(d):
    t=tt(d);return(np.sin(2*np.pi*1150*t)+np.sin(2*np.pi*1420*t))*(np.sin(2*np.pi*19*t)>0)*.4*np.minimum(1,(d-t)/.1)
def rain(d):
    t=tt(d);return flt(R.normal(size=len(t)),[1800,9000],'band')*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.4)
def cash():
    return np.concatenate([paper(),paper()[:3000]*.6])
def seq(fn,t0,n,dt,g,p=0,send=0):
    for i in range(n):add(sfx,fn(),t0+i*dt,g,p,send)
A=lambda x,t,g,p=0,send=0:add(sfx,x,t,g,p,send)
def engine(d,f0=48,f1=150,g=1):  # dvigatel
    t=tt(d);f=f0+(f1-f0)*(t/d)**.8;p=2*np.pi*np.cumsum(f)/SR;x=np.tanh(2*(np.sin(p)+.6*np.sin(2*p+.4)+.35*np.sin(3.02*p)))+flt(R.normal(size=len(t)),700,'low')*.5
    return flt(x,1400,'low')*np.minimum(1,t/.04)*np.minimum(1,(d-t)/.12)*g
def tune(d=.22):  # radio to'lqini
    t=tt(d);return(flt(R.normal(size=len(t)),[700,5500],'band')*.7+np.sin(2*np.pi*np.cumsum(600+1500*np.sin(np.pi*t/d)*np.sin(40*t))/SR)*.35)*np.sin(np.pi*t/d)
def ticks(t0,n,d,f=1700,st=40,g=.1,pw=1.5):
    for i in range(n):A(tick(f+i*st),t0+(i/n)**pw*d,g)
def rew(d):
    t=tt(d);return flt(np.sin(2*np.pi*np.cumsum(900+700*np.sin(2*np.pi*11*t)+1300*t/d)/SR)*.5+R.normal(size=len(t))*.4,[500,5000],'band')*np.minimum(1,t/.04)*np.minimum(1,(d-t)/.1)
T0={s['id']:s['s']/30 for s in sh}
A(impact(1.8,40),0,.95,0,.3);A(engine(1.35,42,170),0,.34);A(cloth(.5),.22,.5,.4);A(stamp(),.42,.5)
A(engine(.8,150,95),1.3,.28,-.3);A(whoosh(.5,2400),1.45,.3,.5)
A(impact(1.5,42),2.2,1.0,0,.3);A(glass(),2.21,.12)
ticks(3.45,25,.75,1500,30,.13);A(ding(84),4.84,.25,0,.6);A(impact(1.2,48),4.3,.45,0,.3)
A(engine(2,55,210),5.15,.26);ticks(5.25,34,1.45,1400,35,.11,1);A(impact(1.8,40),6.7,1.0,0,.5);A(spark(1),6.72,.5,0,.6);A(ding(88),6.7,.25,0,.6)
for i in range(6):A(cash(),6.2+i*.11,.35,-.6+i*.24)
A(impact(1.2,48),8.53,.4,0,.4);A(whoosh(.4,3000),8.95,.3)
ticks(9.9,20,.6,1700,40,.12);ticks(11.5,10,.35,1500,60,.14);A(stamp(),11.94,.5);A(ding(79),12.25,.18,0,.5)
for k in('s1','s2','s3','s4','s5'):A(tune(),T0[k]-.1,.42);A(stamp(),T0[k]+.08,.3);A(tick(900),T0[k]+.1,.35)
for i in range(5):A(paper(),20.33+i*.067,.45,-.5+i*.25)
A(crowd(1.6),20.4,.18,0,.3)
for i in range(5):A(popp(460+i*75),22.06+i*.134,.42,(-.5,.5)[i%2]);A(ding(74+[0,3,5,7,10][i]),22.06+i*.134,.07,0,.4)
A(clink(1400),23.75,.16,-.4,.4);A(clink(1700),24.05,.12,.4,.4);A(stamp(),24.32,1.1,0,.3);A(impact(1.3,46),24.32,.5,0,.3)
A(crowd(1.6),25.1,.14)
A(scratch(),27.95,.3);A(plane(1.5),28.55,.3,.3,.3);A(ding(83),29.5,.18,0,.6)
A(impact(1.4,44),30.0,.4,0,.4)
for i in range(6):A(paper()*.5,31.3+i*.13,.2,.2)
A(stamp(),32.14,1.1,.2,.3)
A(ding(81),33.05,.16,0,.6);A(ding(81),33.2,.12,0,.6);A(spark(.8),35.95,.25,0,.6)
for i in range(9):A(tick(1200+i*110),37.65+i*.08,.2,R.random()-.5)
A(clink(2600),38.5,.3,0,.5);A(clink(3100),38.62,.25,.2,.5);A(ding(86),38.7,.2,0,.6)
A(rew(1.6),39.85,.32);A(impact(1.8,36),41.3,.5,0,.5)
A(crowd(.9),42.2,.2);A(paper(),43.1,.7);A(cash(),43.25,.5);A(impact(1.2,46),43.15,.5,0,.3)
for i in range(4):A(whoosh(.35,2600),45.05+i*.2,.3,(-.6,.6)[i%2]);A(cash(),45.1+i*.2,.35)
A(impact(2.2,34),46.1,1.0,0,.6);A(hum(1.2),46.4,.03)
for i in range(10):A(popp(420+i*45),48.2+i*.1,.36,-.5+(i%4)*.33)
for i in range(10):A(clink(2100+i*120),49.75+i*.034,.1,R.random()-.5,.3)
A(tune(.5),50.5,.22);A(cloth(.8),50.6,.25,0,.4);A(shutter(),51.95,.3);A(impact(1.4,44),52.8,.5,0,.4)
for i in range(4):A(shutter(),54.32+i*.12,.4,-.6+i*.4)
A(ding(74),54.4,.15,0,.7);A(riser(1.1),55.2,.16)
A(impact(1.8,38),56.4,.85,0,.5);A(spark(.8),56.45,.3,0,.6)
for i in range(8):A(ding(76+[0,3,5,7,10,12,15,17][i]),59.45+i*.13,.08,-.5+i*.14,.5)
for i in range(9):A(clink(2300+R.random()*900),60.7+i*.15,.13,R.random()-.5,.3)
A(riser(1.5),62.5,.24,0,.3);A(impact(2,38),64.2,1.1,0,.6);A(ding(88),64.2,.25,0,.6);A(crowd(1.6),64.25,.28,0,.4);A(spark(1),64.6,.35,0,.6)
A(cloth(.9),66.1,.3,0,.4);ticks(66.35,14,.5,1700,45,.11);A(impact(1.4,44),68.0,.6,0,.4)
for i in range(6):A(cash(),68.05+i*.1,.3,-.5+i*.2)
A(crowd(3),69.5,.24,0,.4);A(spark(1),69.7,.3,0,.6)
for i in range(9):A(tick(2600),72.72+i*.055,.18)
A(stamp(),73.5,1.2,0,.4);A(impact(1.5,42),73.5,.6,0,.4)
A(cloth(.9),74.3,.35,0,.5);A(spark(.8),76.3,.25,0,.6)
A(paper(),77.9,.6);A(popp(300),78.1,.5);A(impact(1.2,46),78.1,.5,0,.3)
ticks(79.5,23,1.25,1200,25,.13,1);A(ding(84),81.2,.25,0,.7);A(impact(1.4,44),81.15,.5,0,.5)
A(spark(1.2),82.9,.3,0,.7)
for i in range(6):A(popp(480+i*70),84.75+i*.09,.3,-.5+i*.2)
A(ding(88),85.06,.2,0,.7);A(crowd(.8),85.1,.14)
A(impact(1.2,48),88.05,.6,0,.3);A(whoosh(.4,3800),89.2,.4,-.5);A(whoosh(.4,3800),90.55,.4,.5)
A(scratch(),90.9,.35);A(stamp(),91.0,1.2,0,.3);A(impact(2,34),91.0,.9,0,.6)
for i in range(4):A(shutter(),92.5+i*.134,.4,(-.5,.5)[i%2])
A(impact(1.5,44),93.32,.5,0,.4);A(impact(2,38),94.07,.9,0,.5);A(spark(1.2),94.1,.4,0,.6)
A(riser(1.9),96.4,.2,0,.3);A(engine(1.6,50,190),98.35,.24);ticks(98.45,20,1.1,1400,40,.1,1);A(impact(1.8,38),99.3,.9,0,.5);A(spark(1),99.4,.35,0,.6)
A(popp(620),101.1,.5);
for i in range(14):A(tick(1700+R.random()*500),101.3+i*.05,.1)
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
for a,b in((27.95,28.5),(39.8,40.6),(46.0,47.2),(63.7,64.2),(88.0,88.7),(90.85,91.6)):stop*=1-np.clip((T-a)/.05,0,1)*np.clip((b-T)/.25,0,1)*.94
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
