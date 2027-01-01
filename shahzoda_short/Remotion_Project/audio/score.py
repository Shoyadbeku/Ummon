"""Original musiqa + SFX noldan sintez qilinadi (mualliflik huquqi muammosiz), so'ng ovoz bilan miks.
python3 score.py <voice.mp3> <chiqish.wav>"""
import numpy as np,subprocess,sys,json,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=92.533;N=int(D*SR);R=np.random.default_rng(33)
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
# ---- musiqa: 100 bpm, re minor
B=60/100;BAR=4*B
PR=[[50,57,62,65],[46,58,62,65],[41,57,60,65],[48,55,60,64]]
SEC=[(0,3.6,'hook'),(3.6,7.2,'full'),(7.2,9.5,'low'),(9.5,17.3,'grow'),(17.3,22.88,'low'),(22.88,28.6,'grow'),(28.6,36.7,'low'),(36.7,45.76,'grow'),(45.76,50.0,'low'),(50.0,55.9,'hook'),(55.9,62.4,'low'),(62.4,66.2,'grow'),(66.2,79.9,'full'),(79.9,84.56,'grow'),(84.56,88.5,'low'),(88.5,92.6,'end')]
sec=lambda t:next((s[2] for s in SEC if s[0]<=t<s[1]),'end')
MEL=[74,None,77,81,82,None,81,77,79,None,77,72,76,None,79,None]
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
            add(mus,bass(c[0]-12,B*.9),q,.26)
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
def tune(d):  # radio to'lqin qidirishi: shovqin + sirpanuvchi ton
    t=tt(d);f=700+500*np.sin(2*np.pi*1.7*t)+900*t/d;return(flt(R.normal(size=len(t)),[700,4200],'band')*.55+np.sin(2*np.pi*np.cumsum(f)/SR)*.18*(np.sin(2*np.pi*9*t)>-.3))*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.05)
def ring():  # eski telefon jiringi
    t=tt(.34);return(np.sin(2*np.pi*1250*t)+np.sin(2*np.pi*1540*t))*(.6+.4*np.sign(np.sin(2*np.pi*22*t)))*np.minimum(1,t/.01)*np.minimum(1,(.34-t)/.06)
def haha():
    x=np.zeros(int(.9*SR))
    for i in range(5):
        t=tt(.11);c=flt(R.normal(size=len(t)),[700,2400],'band')*np.sin(np.pi*t/.11)**2;p=int(i*.15*SR);x[p:p+len(c)]+=c*(1-i*.12)
    return x
def ticks(t0,d,n,f=1900,g=.1):
    for i in range(n):A(tick(f+i*45),t0+(i/n)**1.5*d,g)
# HOOK: radio buraladi
A(impact(1.8,40),0,.8,0,.3);A(tune(.88),.02,.34);A(tick(700),.9,.9);A(impact(1.5,42),.9,.9,0,.35);A(ding(81),.92,.14,0,.5);A(riser(.6),1.0,.16)
A(impact(1.3,46),1.62,.5,0,.3)
# yirtilish
A(paper(),4.1,.7);A(paper(),4.16,.8,.3);A(paper(),4.24,.6,-.3);A(impact(1.6,40),4.1,.7,0,.35);A(impact(1.4,50),4.6,.5,0,.3)
for i in range(8):A(popp(420+i*50),7.33+i*.08,.16,-.6+i*.17)
A(impact(2,36),8.1,.75,0,.5)
# taxtacha harflar
for i in range(14):A(tick(1100+(i%3)*260),10.88+i*.055,.4,-.5+i*.07)
for i in range(12):A(tick(1000+(i%3)*260),11.3+i*.05,.3,.5-i*.07)
A(stamp(),11.42,.5);A(ding(79),11.88,.14,0,.5)
ticks(12.76,.8,20);A(whoosh(.5,1800),14.0,.3);
for i in range(9):A(paper(),14.39+i*.063,.32,.2)
A(stamp(),14.96,.8);A(popp(520),16.34,.4);A(ding(74),16.36,.14,0,.5);A(impact(1.2,48),16.45,.4,0,.3)
# tort, chamadon, parvoz
A(spark(.7),17.45,.25,0,.4);A(flame(),18.9,.45);A(popp(700),18.1,.22)
for t in(20.05,20.2,20.38):A(stamp(),t,.28,-.4+(t-20)*2)
A(stamp(),20.72,.85);A(tick(1500),20.78,.6);A(tick(1500),20.84,.6)
A(plane(1.7),21.05,.4);A(ding(81),22.12,.14,-.4,.5);A(popp(540),22.12,.3,-.4)
for i in range(6):A(tick(1300+i*120),23.15+(i+1)*.178,.4);A(popp(420+i*60),23.15+(i+1)*.178,.15)
ticks(25.48,.7,16);A(plane(1.5),25.3,.25,.3)
# til
for i,t in enumerate((29.93,30.33,30.8)):A(popp(540+i*130),t,.4,(-.4,.4,-.3)[i])
A(ding(76),32.2,.08,0,.4)
for i in range(22):A(flt(R.normal(size=int(.04*SR)),[2500,7000],'band')*np.hanning(int(.04*SR)),34.37+i*.085,.14,-.3+i*.03)
for i in range(7):A(stamp(),37.74+(9+i*5.2)/30,.38+.03*i,-.15 if i%2 else .15)
A(paper(),40.0,.5);A(paper(),40.1,.4);A(spark(.9),40.42,.35,0,.5);A(impact(1.3,46),40.45,.4,0,.3)
A(paper(),42.12,.5,-.3);A(stamp(),42.25,.3,-.3);A(paper(),42.5,.5,.3);A(stamp(),42.63,.3,.3);A(shutter(),42.66,.3)
A(crowd(1.5),44.2,.14,0,.3)
# kasseta, shovqin
A(tune(1.1),45.8,.18);A(reel(1.1),45.8,.22);A(scratch(),46.62,.36)
A(flt(R.normal(size=int(.5*SR)),1500,'high')*np.linspace(1,0,int(.5*SR)),46.98,.16);A(impact(2,36),46.98,.8,0,.5);A(glitch(),47.65,.12);A(impact(1.2,44),47.53,.4,0,.3)
# radio efiri
A(hum(1.0),48.9,.05);A(tick(600),48.9,.8);A(ding(69),48.93,.12,0,.4);A(tune(.35),49.95,.22);A(crowd(1.1),50.05,.06)
A(whoosh(.6,1600),51.5,.4,.4);A(impact(1.5,42),52.36,.5,0,.4);A(hum(1.4),52.5,.03)
for i in range(4):A(popp(480+i*80),53.96+i*.13,.3,-.5+i*.33)
A(riser(1.5),54.45,.26)
# SHOK
A(glass(),55.97,1.0,0,.4);A(impact(2.2,34),55.97,1.0,0,.6)
for t in(57.38,57.92,58.46):A(ring(),t,.10,.1,.2)
A(impact(1.4,44),58.0,.55,0,.35)
A(haha(),59.1,.34,-.4,.25);A(haha(),59.3,.34,.4,.25)
for i,t in enumerate((59.21,59.37,59.54)):A(popp(520+i*120),t,.3,-.4+i*.4)
for t in(60.0,60.13,60.27,60.45):A(tick(3000),t,.35);A(hum(.1),t,.10)
A(hum(1.8),60.55,.05);A(impact(1.2,52),60.55,.35,0,.4)
# parda
A(riser(1.3),62.45,.2);A(whoosh(1.3,1500),62.6,.45);A(crowd(2.6),63.3,.28,0,.35);A(impact(1.8,38),64.12,.7,0,.45);A(impact(1.3,44),65.14,.5,0,.3)
ticks(66.25,.55,16);A(crowd(1.6),66.3,.12);A(scratch(),68.1,.16);A(ding(74),68.5,.1,0,.4);A(impact(1.2,48),68.1,.4)
A(impact(1.7,40),69.42,.8,0,.4);A(spark(1.0),69.45,.42,0,.5);A(crowd(1.5),69.4,.34,0,.35)
A(riser(1.1),70.95,.15);A(spark(.8),72.05,.3,0,.5)
for t in(8,17,27,38):A(shutter(),72.02+t/30,.36,.5 if t%2 else -.5)
A(impact(1.3,42),73.3,.6,0,.35)
# xarita
A(ding(69),74.9,.12,0,.5);A(popp(460),75.8,.25);A(impact(1.8,38),76.57,.75,0,.5)
for i in range(4):A(popp(500+i*90),76.72+i*.167,.36,(.1,.5,.4,-.4)[i]);A(ding(74+[0,3,7,10][i]),76.72+i*.167,.09,0,.5)
A(crowd(1.5),78.5,.36,0,.3)
# oxirgi qo'shiq
A(tick(900),82.41,.9);A(stamp(),82.41,.4);ticks(82.76,.55,16);A(impact(1.8,36),84.6,.4,0,.6)
A(whoosh(1.5,1300),86.3,.3,0,.5);A(spark(1.2),86.5,.16,0,.6);A(impact(1.6,38),87.2,.4,0,.5);A(hum(2.1),86.3,.025)
# savol
for i in range(6):A(tick(900 if i%2 else 1250),89.8+i*.29,.55,-.4 if i%2 else .4)
A(impact(1.4,42),90.29,.6,0,.35);A(popp(640),91.2,.45)
for i in range(13):A(tick(1700+R.random()*500),91.3+i*.05,.11)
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
for a,b in((7.95,8.1),(46.6,46.98),(55.72,55.97),(62.0,62.42),(86.2,87.1)):stop*=1-np.clip((T-a)/.05,0,1)*np.clip((b-T)/.25,0,1)*.94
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
