"""Original musiqa + SFX noldan sintez qilinadi (mualliflik huquqi muammosiz), so'ng ovoz bilan miks.
python3 score.py <voice.mp3> <chiqish.wav>"""
import numpy as np,subprocess,sys,json,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=87.07;N=int(D*SR);R=np.random.default_rng(21)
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
def dutar(m,v=1):  # dutor: qo'sh tor, qisqa rezonans
    t=tt(.7);x=0
    for det in(0,.06):
        f=hz(m+det);x=x+sum(np.sin(2*np.pi*f*k*t+k)*np.exp(-t*(5+2.2*k))/k**.8 for k in range(1,9))
    return flt(x,4200,'low')*np.minimum(1,t/.0015)*v*.5
# ---- musiqa: 104 bpm, mi minor, dutor + doira
B=60/104;BAR=B*4
PR=[[52,59,64,67],[48,55,60,64],[43,55,59,62],[50,57,62,66]]
SEC=[(0,8.97,'hook'),(8.97,23.66,'grow'),(23.66,36.3,'full'),(36.3,38.64,'low'),(38.64,52.88,'full'),(52.88,61.8,'low'),(61.8,67.16,'grow'),(67.16,74.97,'low'),(74.97,82.3,'grow'),(82.3,87.07,'end')]
sec=lambda t:next((s[2] for s in SEC if s[0]<=t<s[1]),'end')
MEL=[71,76,79,78,76,74,71,None,72,71,74,79,78,74,76,None]
nb=int(D/BAR)+1
for b in range(nb):
    t=b*BAR;c=PR[b%4];s=sec(t+.3)
    add(mus,pad([x+12 for x in c],BAR+.8),t-.05,.30,0,.35)
    for i in range(8):
        q=t+i*B/2;s=sec(q)
        if s in('grow','full','hook') or (s=='low' and i%4==0):add(mus,dutar(c[[0,2,3,1,2,3,2,1][i]]+12),q,.15,(-.5 if i%2 else .5),.4)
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
def cloth(d=.55):
    t=tt(d);return flt(R.normal(size=len(t)),[700,6500],'band')*np.sin(np.pi*t/d)**1.6*(1+.5*np.sin(2*np.pi*17*t))
sw=1
for s in sh:
    t=s['s']/30;k=s['tr'];sw=-sw
    if k.startswith('whip'):add(sfx,whoosh(.36),t-.17,.42,sw*.45)
    elif k in('zoom','star','door'):add(sfx,whoosh(.5,3600),t-.26,.44)
    elif k=='flash':add(sfx,impact(1.2),t,.40,0,.25);add(sfx,shutter(),t-.01,.22)
    elif k=='cloth':add(sfx,cloth(.6),t-.3,.42,sw*.3,.2);add(sfx,impact(1,50),t,.3)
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
A(impact(1.8,40),0,.85,0,.3);A(crowd(1.2),0,.14);A(riser(.9),.3,.13)
A(wheel(1),1.2,.4,-.3);A(impact(1,48),1.24,.5);seq(loomk,2.15,5,.21,.42,.2);A(stamp(),2.14,.45)
A(cloth(.9),3.3,.35,0,.3);A(spark(.9),3.5,.3,0,.5);A(impact(1.4,44),3.6,.5,0,.4)
for i in range(5):A(popp(480+i*80),4.95+i*.1,.24,-.4+i*.2)
A(riser(1.25),6.55,.22,0,.3);A(spark(.8),6.7,.18,.3,.5);A(impact(1.8,40),7.82,.95,0,.5);A(ding(88),7.82,.24,0,.6);A(spark(),7.86,.4,0,.5)
A(impact(1,52),9.0,.4)
for i in range(18):A(tick(1900+i*45),9.88+(i/18)**1.5*.75,.09)
for i in range(12):A(tick(1300+i*70),11.05+(i/12)**1.6*.55,.14,.3)
A(glass(),11.98,.22);A(impact(1.6,42),12.02,.75,0,.4);A(spark(),12.05,.45,0,.6)
A(whoosh(1,2600),12.9,.4);A(ding(83),13.05,.16,0,.5);A(popp(),13.05,.35)
A(plane(1.6),14.1,.16);A(stamp(),14.98,.45);A(ding(79),15.0,.1,0,.4)
A(wheel(1.2),17.2,.22,.3);seq(loomk,18.08,4,.2,.36,-.2)
A(cloth(),18.8,.3)
for i in range(16):A(tick(1500+R.random()*600),19.05+i*.034,.08)
for i in range(9):A(tick(1500+R.random()*600),19.6+i*.03,.09)
for i in range(20):A(tick(1500+R.random()*600),20.34+i*.044,.08)
A(stamp(),21.02,1.0,.3,.2);A(impact(.8,60),21.02,.35)
for i,m in enumerate((76,79,83,88,91)):A(ding(m),22.1+i*.167,.2,-.5+i*.25,.6)
A(crowd(2.2),23.66,.2)
for i in range(16):A(tick(1900+i*45),23.85+(i/16)**1.5*.7,.09)
A(stamp(),24.76,.4);A(whoosh(.6,1800),26.4,.35,.4);A(flt(R.normal(size=int(2.2*SR)),[2500,8000],'band')*(R.random(int(2.2*SR))>.9994)*30,26.2,.08);A(impact(1.5,42),26.93,.8,0,.4);A(spark(),26.95,.3,0,.5)
for i in range(16):A(tick(1700+i*50),28.5+(i/16)**1.5*.7,.1)
A(shutter(),28.4,.4);A(whoosh(.8,3000),30.05,.36,.4);A(ding(81),30.8,.18,0,.5);A(popp(520),30.78,.35)
A(crowd(2.3),31.3,.26,0,.3);A(impact(1.2,48),32.78,.4)
for i,t in enumerate((33.72,33.8,33.9)):A(stamp(),t,.45,.5-.5*i)
A(impact(1.6,44),33.95,.6,0,.4);A(spark(),34.15,.4,0,.5);A(crowd(1.7),33.9,.3);A(crowd(.8),35.6,.26)
A(scratch(),36.3,.35);A(hum(.85),36.42,.05);A(riser(.8),36.5,.22);A(impact(2.2,34),37.31,1.15,0,.6);A(glass(),37.32,.35);A(cloth(.8),37.3,.4,0,.3);A(impact(1.2,48),37.79,.6)
A(popp(500),39.0,.4,-.4);A(popp(640),39.66,.4,.4);A(riser(.7),39.8,.14)
A(glitch(),40.5,.13)
for i in range(4):A(glitch(),41.1+i*.167,.07,-.5+i*.33);A(popp(420+i*70),41.1+i*.167,.18)
for t,g in((41.46,.45),(41.8,.45)):A(impact(.8,54),t,g)
A(impact(1.8,40),42.22,.85,0,.4);A(crowd(1),42.3,.2)
for i in range(8):A(popp(520+i*70),44.62+i*.067,.2,-.6+i*.17);A(ding(76+[0,3,5,7,10,12,15,17][i]),44.62+i*.067,.07,0,.5)
for i in range(7):A(tick(900+i*160),45.95+i*.14,.35);A(ding(74+[0,2,3,5,7,10,12][i]),45.95+i*.14,.1,0,.4)
A(impact(1.5,44),46.92,.7,0,.4);A(spark(),46.95,.35,0,.5)
A(whoosh(.4,4200),47.75,.4,.4);A(whoosh(.5,4800),48.15,.45,.4);A(impact(1.6,42),48.5,.75,0,.4);A(ding(88),48.5,.14,0,.5)
A(crowd(3.4),49.2,.26,0,.3);A(cloth(.9),50.45,.4);A(impact(1.8,38),51.47,1.0,0,.5);A(ding(91),51.47,.2,0,.6);A(spark(1),51.5,.45,0,.6)
A(scratch(),52.78,.4);A(impact(2,34),52.9,.6,0,.6);A(hum(2.3),53,.04);A(whoosh(.4,2600),53.85,.35);A(stamp(),54.05,.7,0,.4)
A(impact(2,34),55.41,.35,0,.6);A(flame(),57.18,.4,0,.5);A(impact(2.4,32),57.25,.6,0,.8)
A(rain(2.8),58.05,.1);A(impact(1.8,36),59.1,.5,0,.6)
A(crowd(1),60.87,.2)
for i in range(6):A(cash(),61.9+i*4/30,.5,-.5+i*.2);A(stamp(),61.93+i*4/30,.22)
A(impact(1.2,48),62.55,.5)
for t in(63.72,64.27):A(ring(.4),t,.13,0,.2)
for i in range(22):A(cash(),64.98+i*.03+.1,.22,R.random()*1.4-.7)
A(stamp(),65.7,1.2,0,.4);A(impact(1.6,42),65.72,.9,0,.4)
A(shutter(),67.16,.3);A(impact(2,36),68.8,.6,0,.6)
for i in range(12):A(tick(2300 if i%2 else 1700),70.55+(i/12)**.8*1.4,.34,.2 if i%2 else -.2,.2)
A(paper(),72.05,.8,0,.2);A(spark(1),72.2,.3,0,.6);A(paper(),73.45,.6);A(stamp(),73.8,1.0,0,.5);A(impact(1.8,36),73.8,.5,0,.6)
A(impact(1,50),75,.35);A(ding(84),76.3,.14,0,.6)
for i in range(3):A(popp(600+i*60),77.3+i*.12,.25,-.4)
A(popp(300),78.18,.4,-.4);A(impact(1.2,46),78.0,.45,0,.3)
A(plane(3.4),78.9,.16,0,.3);A(spark(1),80.25,.3,0,.7);A(ding(83),80.25,.14,0,.7)
A(impact(1.2,48),82.4,.5);A(crowd(.9),82.35,.2)
for i,t in enumerate((83.35,83.95,84.55,85.15)):A(whoosh(.32,4200),t,.28,.4);A(popp(480+i*80),t+.22,.25)
A(impact(1.2,48),84.0,.4);A(riser(.8),84.5,.12)
for i in range(16):A(tick(1700+R.random()*500),86.15+i/1.1/30,.1)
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
for a,b in((36.3,37.3),(52.76,54.02),(57.1,58.2),(65.55,65.75),(73.7,74.1)):stop*=1-np.clip((T-a)/.05,0,1)*np.clip((b-T)/.25,0,1)*.94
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
