"""Original musiqa + SFX noldan sintez qilinadi (mualliflik muammosisiz), so'ng ovoz bilan miks qilinadi.
python3 audio/score.py <voice.mp3> <chiqish.wav>"""
import numpy as np,subprocess,sys,json,os
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
here=os.path.dirname(os.path.abspath(__file__));DATA=json.load(open(here+'/../src/data/shots.json'));SH=DATA['shots']
SR=48000;D=DATA['end'];N=int(D*SR);R=np.random.default_rng(7)
def flt(x,f,t,o=2):return sosfilt(butter(o,np.array(f)/(SR/2),t,output='sos'),x)
def tt(d):return np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
mus=np.zeros((N,2),np.float32);sfx=np.zeros((N,2),np.float32);rev=np.zeros((N,2),np.float32)
def add(b,x,t,g=1,p=0,send=0):
    i=int(t*SR)
    if i>=N:return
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

# ---- musiqa: har bir faktga o'z kayfiyati (tonallik + zichlik)
from functools import lru_cache
kick,hat,clap,doum,tak=[(lambda f:(lambda c=[f() for _ in range(4)],n=[0]:(n.__setitem__(0,n[0]+1),c[n[0]%4])[1]))(f) for f in(kick,hat,clap,doum,tak)]
piano=lru_cache(None)(piano);pluck=lru_cache(None)(pluck);bass=lru_cache(None)(bass)
BPM=96;B=60/BPM;BAR=4*B
CH={'am':[[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62]],'dm':[[50,57,62,65],[46,58,62,65],[41,57,60,65],[48,55,60,64]],'em':[[40,55,59,64],[48,55,60,64],[43,55,59,62],[50,57,62,66]],'fmaj':[[41,57,60,65],[48,55,60,64],[50,57,62,65],[46,58,62,65]]}
T0={s['id']:s['t'] for s in SH}
# (boshlanish, akkordlar, zichlik)
SEC=[(0,'am','hook'),(T0['i1'],'am','full'),(T0['i3'],'am','grow'),(T0['i7'],'am','low'),(T0['i10'],'am','grow'),(T0['f1'],'fmaj','full'),(T0['a2'],'fmaj','grow'),(T0['a7'],'fmaj','low'),(T0['f2'],'dm','grow'),(T0['b4'],'dm','full'),(T0['b7'],'dm','grow'),(T0['b8'],'fmaj','full'),(T0['f3'],'em','grow'),(T0['c5'],'em','full'),(T0['f4'],'am','grow'),(T0['d3'],'am','low'),(T0['d5'],'fmaj','full'),(T0['d10'],'am','low'),(T0['f5'],'dm','low'),(T0['e2'],'dm','grow'),(T0['e4'],'dm','low'),(T0['e9'],'em','full'),(T0['f6'],'fmaj','low'),(T0['g2'],'fmaj','grow'),(T0['g9'],'fmaj','full'),(T0['f7'],'dm','dark'),(T0['k2'],'dm','grow'),(T0['k5'],'dm','dark'),(T0['f8'],'em','full'),(T0['l3'],'em','grow'),(T0['l5'],'em','dark'),(T0['l7'],'em','full'),(T0['l9'],'am','dark'),(T0['l10'],'am','grow'),(T0['f9'],'fmaj','low'),(T0['m5'],'fmaj','low'),(T0['m6'],'fmaj','grow'),(T0['f10'],'am','full'),(T0['n4'],'fmaj','grow'),(T0['n5'],'am','full'),(T0['o1'],'am','grow'),(T0['o4'],'em','low'),(T0['o7'],'em','grow'),(T0['o8'],'fmaj','full'),(T0['z1'],'fmaj','low'),(D,'fmaj','end')]
def sec(t):
    r=SEC[0]
    for s in SEC:
        if s[0]<=t+.02:r=s
    return r
M1=[0,None,7,12,None,7,5,None,3,None,7,5,None,3,2,None];nb=int(D/BAR)+1
for b in range(nb):
    t=b*BAR;_,key,md=sec(t+.3);c=CH[key][b%4];root=CH[key][0][1]
    add(mus,pad([x+12 for x in c],BAR+.8),t-.05,.30 if md!='dark' else .2,0,.35)
    if md=='dark':add(mus,pad([c[0]-12,c[0]-5],BAR+.6),t-.05,.5,0,.3)
    for i in range(8):
        q=t+i*B/2;m=sec(q)[2]
        if m in('grow','full','hook') or (m=='low' and i%2==0) or (m=='dark' and i in(0,3)):add(mus,pluck(c[[0,2,3,1,2,3,2,1][i]]+12+(12 if (i+b)%3==2 else 0)),q,.10,(-.5 if i%2 else .5),.4)
    if b%8>=2:
        for i in range(0,8,2):
            q=t+i*B/2;m=sec(q)[2];k=M1[(b*4+i//2)%16]
            if k is not None and m!='hook':
                n=c[1]+12+min([0,3,4,7,10,12],key=lambda z:abs(z-k)) if False else c[1+((b+i//2)%3)]+12+(12 if k>=7 and m=='full' else 0)
                add(mus,piano(n),q,.13 if m in('low','dark') else .10,.15 if i%4 else -.15,.6)
    for i in range(4):
        q=t+i*B;m=sec(q)[2]
        if m in('hook','full'):
            if i in(0,2):add(mus,kick(),q,.58)
            if i in(1,3):add(mus,clap(),q,.13,0,.25)
            for h in(0,.5):add(mus,hat(),q+h*B,.045,.3)
        if m in('grow','full','hook'):add(mus,bass(c[0]-12 if c[0]>43 else c[0],round(B*.9,3)),q,.24)
        if m in('grow','full') and (b//4)%2==0 or m=='full':
            for off,k in((0,'d'),(.5,'t'),(.75,'t')) if i%2==0 else((0,'t'),(.5,'d')):add(mus,doum() if k=='d' else tak(),q+off*B,.17 if k=='d' else .06,-.2,.2)
        if m in('low','dark') and i==0 and b%2==0:add(mus,doum(),q,.22,0,.4)

# ---- o'tishlar
import re
sw=1;A=lambda *a:add(sfx,*a)
for i,s in enumerate(SH):
    t=s['t'];k=s['tr'];sw=-sw;v=.75+.25*R.random()
    if k.startswith('whip'):A(whoosh(.36,4300+900*R.random()),t-.17,.36*v,sw*.45)
    elif k in('zoom','star','door'):A(whoosh(.5,3400),t-.26,.36*v)
    elif k=='flash':A(impact(1.2),t,.32,0,.25);A(shutter(),t-.01,.18)
    elif k=='leak':A(whoosh(.8,2300),t-.3,.22,sw*.3,.4)
    elif k=='glitch':A(glitch(),t-.03,.13)
    for x in s['x']:A(impact(.7,55),x[1],.24,0,.2)
    p,K=s['p'],s['kind']
    if K=='chap':A(riser(.9),t-.9,.10);A(impact(1.8,40),t+.05,.6,0,.35);[A(tick(1500+j*60),t+.05+j*.04,.12) for j in range(10)];A(whoosh(.5,2600),t+2.0,.22)
    if K=='shatter':A(glass(),p['at']+.1,.75,0,.3);A(impact(1.4,42),p['at']+.1,.6,0,.3)
    if K=='title':A(riser(1),t-1,.14);A(impact(2.2,38),t+.05,.75,0,.4);A(spark(.8),t+.9,.18,0,.5)
    if K=='wall':A(impact(1.6,38),p['at'],.55,0,.35);A(glitch(),p['at'],.1)
    if K=='duel':A(crowd(2.2),p['a']-.2,.26,0,.4);A(stamp(),p['b'],.6);A(impact(1,44),p['b'],.4);A(spark(.7),p['e'],.18,0,.4)
    if K in('filmcard','filmstrip'):A(stamp(),t+.42,.45);A(reel(min(1.6,s['e']-t)),t+.3,.16)
    if K=='song':A(popp(520),t+.15,.2);A(scratch(),t+.05,.05)
    if K=='sealed':[A(paper(),t+.1+j*.055,.24,-.5+j*.1) for j in range(10)];A(ding(76),t+1.2,.1,0,.5)
    if K=='wipe':A(spark(1.2),t+.7,.16,0,.5)
    if K=='ten':[A(tick(1400+j*70),t+.1+j*.04,.13) for j in range(14)];A(impact(1.8,40),t+.75,.6,0,.35)
    if K=='calendar':[A(tick(1500+j*50),t+.2+j*.05,.12) for j in range(13)];[A(paper(),p['d']-.17+j*.1,.3) for j in range(3)]
    if K=='photo':A(shutter(),t+.2,.32);A(paper(),t+.05,.25)
    if K=='vinyl':A(scratch(),t+.1,.10);A(impact(1.2,48),p['at'],.35,0,.3)
    if K=='family':[A(popp(460+j*70),p[q],.24,(-.4,.4,-.2,.5)[j]) for j,q in enumerate(('mom','an','asal','uka'))];A(ding(81),p['mom']+.5,.1,0,.4)
    if K=='relation':[A(popp(460+j*90),p[q],.26) for j,q in enumerate(('sh','xo','lo'))];A(stamp(),p['og'],.45)
    if K=='flip':[A(popp(420+j*60),p['a']+j*.07,.16) for j in range(4)];[A(tick(900+j*120),p['b']+j*.1,.35) for j in range(5)];A(spark(.7),p['b']+.4,.16,0,.4);A(stamp(),p['c3'],.3)
    if K=='tv':A(hum(1.2),t+.05,.03);A(tick(700),t+.05,.5);A(impact(.9,50),p['at'],.3)
    if K=='mapru' and p['mode']=='route':A(plane(1.7),t+.3,.3,-.2);A(ding(84),t+1.55,.12,.3,.5)
    if K=='mapru' and p['mode']=='pulse':[A(popp(300+j*60),t+.1+j*.45,.2,0,.4) for j in range(4)]
    if K=='mapuz':A(impact(1.8,40),p['at'],.5,0,.4);A(spark(1),p['at'],.26,0,.5)
    if K=='balance':A(stamp(),p['a'],.35,-.5);A(stamp(),p['b'],.55,.5);A(clink(2100),p['b']+.1,.14,.4,.4)
    if K=='diploma':A(paper(),t+.1,.3);A(stamp(),p['at'],.8);A(ding(79),p['at'],.12,0,.4)
    if K in('stamp','licence','permit'):A(stamp(),p['at']+.12,.95);A(impact(1.3,42),p['at']+.12,.5,0,.3)
    if K=='licence':A(riser(1.2),p['at']-1.2,.12);[A(tick(1500),p['d']-.3+j*.06,.12) for j in range(12)]
    if K=='cinema':A(reel(1.6),t+.1,.14);A(pad([57,60,64],2.6),p['at']-.2,.35,0,.5)
    if K=='player':[A(tick(1500+j*45),p['at']-.55+(j/20)**1.4*.85,.10) for j in range(20)];A(ding(84),p['at']+.35,.12,0,.4)
    if K=='pillars':A(stamp(),p['a']+.15,.6,-.4);A(stamp(),p['b']+.15,.6,.4);A(impact(1.2,46),p['e']+.2,.5,0,.3)
    if K=='darkstage':A(tick(500),p['at']-.1,.9);A(impact(2.2,34),p['at'],.6,0,.6)
    if K=='curtain':A(whoosh(.9,1500),p['at']-.35,.4);A(impact(1.6,38),p['at']+.4,.4,0,.4)
    if K=='names':[A(ding(m),p[q],.12,x,.5) for m,q,x in((84,'a',-.4),(88,'b',.4))]
    if K=='house':A(popp(480),p['a'],.25);A(popp(640),p['b'],.25)
    if K=='tear':A(paper(),p['at']-.1,.5);A(paper(),p['at']+.02,.5);A(whoosh(.5,1500),p['at'],.35);A(impact(1.4,36),p['at']+.1,.45,0,.5)
    if K=='globe':[A(popp(500+j*70),t+.3+j*.13,.12,-.6+j*.2) for j in range(7)];A(impact(1.2,44),p['at'],.35)
    if K=='doc':[A(paper(),t+.4+j*.32,.22) for j in range(3)]
    if K=='news':[A(tick(1300+j*80),p['at']+j*.13,.2,-.5+j*.2) for j in range(6)];A(impact(1.3,42),p['at'],.4,0,.3)
    if K=='ytgone':
        m=p['mode'];a=p.get('at',t+.87)
        [A(popp((700 if m!='back' else 420)+(-1 if m!='back' else 1)*j*45),(a+j*.235 if m=='gone' else t+.87+j*.1 if m=='tease' else t+.2+j*.167),.22,-.5+(j%3)*.5) for j in range(9)]
        if m=='gone':A(impact(2.2,34),a+.87,.55,0,.6);A(impact(1,48),p['yr'],.35)
        if m=='back':A(spark(1),t+1.2,.24,0,.5)
    if K=='bars':[A(clink(900+j*60),p['at']+.1+j*.033,.14,-.6+j*.15,.3) for j in range(9)];A(impact(1.8,36),p['at']+.3,.6,0,.5)
    if K=='rewind':A(whoosh(1.6,2600),p['at']-1.5,.3);A(scratch(),p['at']-.5,.14);A(impact(1.8,38),p['at']+.2,.55,0,.4)
    if K=='paths':A(whoosh(1,1600),p['split'],.25);A(impact(1.2,44),p['yrs'],.35);A(ding(84),p['join']+.75,.16,0,.6);A(spark(.9),p['join']+.8,.25,0,.5)
    if K=='trophies':[(A(stamp(),p[q],.35,x),A(ding(m),p[q]+.05,.13,x,.5)) for q,m,x in(('a',79,-.5),('b',83,0),('c3',86,.5))];A(crowd(2),p['c3'],.16,0,.4)
    if K=='order':A(shutter(),t+.1,.3);A(shutter(),t+.45,.25,.4);A(spark(1),p['at'],.26,0,.5);A(impact(1.5,42),p['at'],.45,0,.35)
    if K=='nominee':A(tick(1800),t+.5,.3);A(impact(1.6,40),p['at'],.55,0,.4);A(crowd(1.8),p['at'],.2,0,.4)
    if K=='question':[A(popp(380+j*40),t+.05+j*.05,.14) for j in range(10)]
    if K=='quiz':[A(popp(480+j*110),p[q]-.05,.3,(-.5,0,.5)[j]) for j,q in enumerate(('a','b','c3'))]
    if K=='comment':[A(tick(1500+R.random()*600),t+.35+j*.055,.14) for j in range(30)];A(popp(700),t+2.2,.25)
    if K=='mystery':[A(whoosh(.35,1800),t+.15+j*.2,.22,-.5+j*.5) for j in range(3)];A(riser(1.4),s['e']-1.4,.10)
    if K=='subscribe':[(A(tick(1000),p[q]+x,.7),A(ding(m),p[q]+x+.05,.15,0,.4)) for q,m,x in(('a',81,.27),('b',86,.13))]
# reverb
ir=R.normal(size=(int(1.9*SR),2))*np.exp(-tt(1.9)*3.4)[:,None];ir=np.stack([flt(ir[:,i],[250,5200],'band')for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(rev[:,i],ir[:,i])[:N]for i in(0,1)],1)
# ---- ovoz: tozalash, EQ, de-esser, kompressor (tembr saqlanadi)
VF='afftdn=nr=6:nf=-55,highpass=f=75,equalizer=f=220:t=q:w=1:g=-1.2,equalizer=f=3200:t=q:w=1:g=1.6,equalizer=f=11000:t=h:w=4000:g=1.2,deesser=i=0.25,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=120:makeup=3dB,loudnorm=I=-15.5:TP=-2:LRA=9'
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-af',VF,'-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
v=v[1200:] # filtr kechikishi 25 ms
v=np.pad(v,(0,max(0,N-len(v))))[:N]
env=np.sqrt(np.maximum(1e-9,sosfilt(butter(1,5/(SR/2),output='sos'),v**2)));duck=1-.58*np.clip(env/.07,0,1);duck=sosfilt(butter(1,3.5/(SR/2),output='sos'),duck-1)+1
bed=mus*(.62/np.percentile(np.abs(mus),99.99))+wet*.26
fade=np.minimum(1,(D-np.arange(N)/SR)/1.8)[:,None]
bed=bed-.35*np.stack([flt(bed[:,i],[1500,4200],'band')for i in(0,1)],1) # ovoz diapazonida joy ochish
sfd=(1-.30*np.clip(env/.07,0,1))[:,None];V=np.stack([v,v],1)
mb,sb=bed*duck[:,None]*.80,sfx*.50*sfd
m=(mb+sb)*fade+V;m=np.tanh(m*1.02)/np.tanh(1.02)*.98
sp=env>.05
for n,x in(('musiqa',mb),('sfx',sb),('ovoz',V)):print(n,'nutq paytida RMS dB',round(20*np.log10(np.sqrt((x[sp]**2).mean())),1))
raw=sys.argv[2]+'.raw.wav';wavfile.write(raw,SR,(m*32767/max(1,np.abs(m).max())).astype(np.int16))
L=json.loads('{'+subprocess.run(['ffmpeg','-hide_banner','-i',raw,'-af','loudnorm=print_format=json','-f','null','-'],capture_output=True,text=True).stderr.rsplit('{',1)[1]);g=-14-float(L['input_i']);print('kirish LUFS',L['input_i'],'kuchaytirish dB',round(g,1))
subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-af',f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.84:level=0:attack=3:release=60,aresample=48000','-ar',str(SR),sys.argv[2]],check=True);os.remove(raw)
