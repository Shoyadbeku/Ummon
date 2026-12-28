"""Original musiqa + SFX noldan sintez qilinadi (mualliflik huquqi muammosiz), so'ng ovoz bilan miks.
python3 score.py <voice.mp3> <chiqish.wav>"""
import numpy as np,subprocess,sys,json,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=78.9;N=int(D*SR);R=np.random.default_rng(7)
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
B=.6;BAR=2.4
PR=[[50,57,62,65],[46,53,58,62],[41,53,57,60],[48,55,60,64]]
SEC=[(0,8.1,'hook'),(8.1,30.1,'grow'),(30.1,39.75,'low'),(39.75,50.35,'full'),(50.35,57.6,'low'),(57.6,73.95,'full'),(73.95,78.9,'end')]
sec=lambda t:next((s[2] for s in SEC if s[0]<=t<s[1]),'end')
MEL=[74,77,76,74,72,74,69,None,70,74,77,76,74,72,74,None]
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
add(sfx,impact(1.8,40),0,.8,0,.3);add(sfx,crowd(3.3),0,.24,0,.2);add(sfx,riser(.8),.1,.14)
for t in(4,9,14,18):add(sfx,shutter(),t/30,.3,(-.5 if t%2 else .5))
add(sfx,impact(1,46),.93,.4);add(sfx,impact(1,50),2.34,.5,0,.3);add(sfx,spark(),2.4,.35,.2,.4)
add(sfx,scratch(),3.2,.45);add(sfx,hum(1.5),3.4,.05);add(sfx,impact(1.6,36),3.4,.5,0,.6)
add(sfx,clink(),4.95,.22,-.4,.3);add(sfx,clink(3400),5.02,.2,.4,.3);add(sfx,stamp(),5.2,.4)
for i in range(4):add(sfx,popp(520+i*110),5.85+(17+i*11)/30,.24,(-.3+.2*i));add(sfx,clink(2500+i*250),5.87+(17+i*11)/30,.07,.2)
add(sfx,riser(1.1),6.95,.2,0,.2)
add(sfx,stamp(),9.98,.6);add(sfx,ding(),10.0,.16,-.4,.5);add(sfx,crowd(1.3),9.7,.14)
for i in range(4):add(sfx,stamp(),12.2+(20+i*3)/30,.26,-.5+i*.33)
add(sfx,ding(81),12.95,.18,0,.5);add(sfx,popp(),12.93,.3)
for i in range(18):add(sfx,tick(2000+i*45),14.2+(i/18)**1.5*.95,.09,.1)
for i in range(6):add(sfx,paper(),15.0+i/6,.42,.2)
add(sfx,stamp(),15.93,.6);add(sfx,impact(.9,55),15.93,.3)
for i in range(7):add(sfx,tick(1500+R.random()*600),18.55+.62+i/.55/30,.09)
for i in range(8):add(sfx,tick(1500+R.random()*600),18.55+1.4+i/.7/30,.09)
for i in range(8):q=21+(9+i*3.2)/30;add(sfx,flame(),q,.22,-.5+i/7);add(sfx,ding(74+[0,2,3,5,7,8,10,12][i]),q,.10,-.5+i/7,.4)
add(sfx,riser(1.7),23.4,.16,0,.3);add(sfx,impact(1.2,48),25.12,.5,0,.4);add(sfx,spark(.6),25.15,.25,0,.4)
add(sfx,impact(2,34),30.12,.5,0,.4);add(sfx,crowd(1.5),30.1,.14);add(sfx,riser(.6),31.2,.2);add(sfx,impact(1.8,38),31.82,.9,0,.4);add(sfx,glass(),31.84,.28)
add(sfx,glitch(),33.3,.12);add(sfx,whoosh(.7,2600),34.9,.4)
add(sfx,whoosh(.6,1500),37.0,.35)
add(sfx,paper(),39.8,.5);add(sfx,stamp(),40.33,.9);add(sfx,impact(.8,60),40.33,.35)
add(sfx,plane(2.7),41.1,.34);add(sfx,ding(),42.75,.16,0,.5);add(sfx,popp(500),42.75,.3)
for t in(43.95,45.74):add(sfx,ding(81),t+.1,.08,0,.5);add(sfx,popp(560),t,.25,-.5)
for i in range(22):add(sfx,tick(900+R.random()*500),47.78+i*.037,.16,R.random()-.5)
add(sfx,stamp(),48.72,.4);add(sfx,plane(1.5),49.0,.25)
add(sfx,glass(),52.6,.75,0,.3);add(sfx,impact(1.8,38),52.6,.8,0,.3)
for i in range(5):add(sfx,whoosh(.26,2500+i*500),53.85+i*.26,.2,(-.7 if i%2 else .7))
add(sfx,glass(),55.28,.5);add(sfx,impact(1.4,44),55.3,.7,0,.4)
add(sfx,flt(R.normal(size=int(.8*SR)),[2500,7000],'band')*(np.abs(np.sin(np.arange(int(.8*SR))/SR*26))**2),56.5,.05)
for t in(59.28,):add(sfx,stamp(),t,1.0,0,.5);add(sfx,impact(1.2,52),t,.6,0,.5)
add(sfx,whoosh(.5,1800),60.75,.4,.4);add(sfx,stamp(),61.0,.4,.4)
for i in range(9):add(sfx,stamp(),61.35+(12+i*2.6)/30,.2,(-.3 if i%2 else .3))
add(sfx,spark(),61.45,.25,0,.4);add(sfx,impact(1.6,42),62.64,.7,0,.4);add(sfx,crowd(1.7),62.6,.2)
for i in range(5):add(sfx,popp(560+i*90),65.15+i*4/30,.32,-.5+.25*i);add(sfx,ding(74+i*3),65.15+i*4/30,.09,0,.4)
for i in range(16):add(sfx,popp(800+R.random()*500),67.1+(10+i*3)/30,.09,.5)
for i in range(4):add(sfx,whoosh(.34,4200),71.85+(14+i*3)/30,.26,-.6+i*.4)
add(sfx,stamp(),72.92,.6);add(sfx,spark(),72.98,.4,0,.5)
add(sfx,impact(1.8,38),73.95,.7,0,.3);add(sfx,impact(1.2,46),74.76,.6)
for t in(75.62,76.72):add(sfx,popp(420),t,.42);add(sfx,impact(.8,56),t,.4);add(sfx,whoosh(.3,3500),t-.1,.25)
for i in range(15):add(sfx,tick(1700+R.random()*500),77.72+i/1.1/30,.10)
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
for a,b in((3.2,4.85),(52.5,53.7),(74.6,74.8)):stop*=1-np.clip((T-a)/.05,0,1)*np.clip((b-T)/.25,0,1)*.94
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
