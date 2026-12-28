# Original score + SFX, fully synthesised (no samples) -> no licensing issues
import sys,numpy as np
from scipy.signal import lfilter,butter,sosfilt,fftconvolve
from scipy.io import wavfile
W=sys.argv[1]; SR=48000; T=85.1; N=int(T*SR); rng=np.random.default_rng(7)
mus=np.zeros((N,2)); sfx=np.zeros((N,2))
def put(b,x,t,g=1,pan=0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0:
        b[i:i+n,0]+=x[:n]*g*np.cos((pan+1)*np.pi/4)*1.2; b[i:i+n,1]+=x[:n]*g*np.sin((pan+1)*np.pi/4)*1.2
tt=lambda d:np.arange(int(d*SR))/SR
def filt(x,f,k): return sosfilt(butter(2,f,k,fs=SR,output='sos'),x)
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=1.2,br=.5):
    p=SR/hz(m);n=int(p);x=np.zeros(int(d*SR));x[:n]=filt(rng.uniform(-1,1,n),2500+5000*br,'low')
    g=.994;b=np.zeros(n+2);b[0]=1;b[n]=-g*.5;b[n+1]=-g*.5
    y=lfilter([1],b,x);return y*np.exp(-tt(d)*2.2)[:len(y)]
def dum(g=1):t=tt(.4);return g*np.sin(2*np.pi*(75*t+38*(1-np.exp(-t*30))/30*2))*np.exp(-t*11)
def tak(g=1):t=tt(.12);return g*filt(rng.normal(0,1,len(t)),[1800,6500],'band')*np.exp(-t*55)+g*.4*np.sin(2*np.pi*420*t)*np.exp(-t*60)
def jing(g=1):t=tt(.16);return g*filt(rng.normal(0,1,len(t)),7500,'high')*np.exp(-t*35)
def pad(ms,d,c=900,a=.6):
    t=tt(d);x=0
    for m in ms:
        for dt in(-.07,0,.08):
            f=hz(m+dt);x=x+sum(np.sin(2*np.pi*f*k*t+rng.uniform(0,6))/k for k in range(1,7))
    e=np.minimum(1,t/a)*np.minimum(1,(d-t)/a);return filt(x,c,'low')*e/len(ms)/3
def heart(b,t,g=.8):
    for o,k in((0,1),(.2,.7)): put(b,dum(k),t+o,g)
def imp(t,g=1):
    d=tt(1.6);x=np.sin(2*np.pi*(38*d+45*(1-np.exp(-d*14))/14))*np.exp(-d*3.2)+.5*filt(rng.normal(0,1,len(d)),900,'low')*np.exp(-d*9)*2
    put(sfx,np.tanh(x*1.6),t,g*.62)
def whoosh(t,d=.42,g=.4,pan=0): # peak lands on t
    q=tt(d);n=rng.normal(0,1,len(q));e=np.sin(np.pi*np.clip(q/d,0,1)**1.6)**2
    a=filt(n,[300,1400],'band');b=filt(n,[1400,7000],'band');m=q/d;put(sfx,(a*(1-m)+b*m)*e,t-d*.68,g,pan)
def riser(t,d,g=.3):
    q=tt(d);n=filt(rng.normal(0,1,len(q)),[600,6000],'band');put(sfx,(n*.7+.4*np.sin(2*np.pi*(180*q+260*q**2/d)))*(q/d)**2.5,t-d,g)
def tick(t,g=.25):q=tt(.05);put(sfx,np.sin(2*np.pi*2100*q)*np.exp(-q*130),t,g)
def pop(t,g=.35):q=tt(.12);put(sfx,np.sin(2*np.pi*(420*q+1900*q*q))*np.exp(-q*32),t,g)
def crack(t,g=.7):
    for k in range(9):
        q=tt(.05);put(sfx,filt(rng.normal(0,1,len(q)),1200,'high')*np.exp(-q*110),t+(rng.uniform(0,.3) if k else 0),g*(1 if k==0 else .45),rng.uniform(-.6,.6))
def metal(t,g=.3):
    q=tt(1.1);put(sfx,sum(np.sin(2*np.pi*f*q)*np.exp(-q*k) for f,k in((1210,5),(1973,7),(3120,9),(4410,12))),t,g*.4)
def stamp(t):imp(t,.75);q=tt(.09);put(sfx,filt(rng.normal(0,1,len(q)),[300,3000],'band')*np.exp(-q*50),t,.6)
# --- groove: 6/8-flavoured doira pattern, D harmonic-minor / hijaz riff
def groove(t0,t1,g=1,mel=True,bpm=112,low=True):
    s=60/bpm/2;k=0;riff=[62,63,66,67,69,67,66,63, 62,66,67,69,70,69,67,66];bas=[38,38,36,33]
    while t0+k*s<t1-.02:
        t=t0+k*s;b=k%8
        if b in(0,3,6) and low:put(mus,dum(),t,.55*g*(1 if b==0 else .75))
        if b in(2,4,5,7):put(mus,tak(),t,.16*g,(-.3,.3)[k%2])
        put(mus,jing(),t,.05*g*(1.5 if b%2 else 1),.4)
        if mel and b!=5:put(mus,pluck(riff[k%16],.9,.6),t,.2*g,-.25)
        if b==0:
            r=bas[(k//8)%4];x=pad([r,r+12],s*8,260,.02);put(mus,x,t,.5*g)
        k+=1
def bed(t0,t1,chs,g=.35,c=800):
    d=(t1-t0)/len(chs)
    for i,c_ in enumerate(chs):put(mus,pad(c_,d+.8,c,.5),t0+i*d-.1,g)
bed(0,5.3,[[26,38,45,50],[26,38,44,50]],.55,600)
for t in(0.35,1.15,1.95,2.75,3.9):heart(mus,t,.6)
groove(5.30,11.70,1);bed(5.3,11.74,[[38,50,57,62],[36,51,55,60]],.22)
groove(11.74,24.6,.62);bed(11.74,24.7,[[50,57,62,65],[46,53,58,62],[43,50,58,62],[45,52,57,61]],.25,1100)
bed(24.7,29.3,[[46,53,58,65],[45,52,57,64]],.42,900)
for i,m in enumerate([74,70,69,65,64,65,62]):put(mus,pluck(m,2,.3),24.75+i*.62,.2)
groove(29.36,31.45,1.1)
bed(31.5,47.4,[[26,38,45,53],[26,38,46,53],[25,37,44,52],[26,38,44,50],[24,36,43,51]],.6,520)
for t in np.arange(31.9,47,1.05):heart(mus,t,.5)
for t,m in((31.6,69),(33.3,65),(35,62),(38,69),(39.6,68),(41.2,65),(43.2,62),(44.4,64),(46,61)):put(mus,pluck(m,2.4,.25),t,.17)
bed(47.48,52.5,[[33,45,52,57],[33,46,52,58]],.5,700)
for t in np.arange(47.5,52.2,.42):put(mus,tak(),t,.1)
groove(52.58,59.9,1.12);bed(52.58,60.0,[[38,50,57,62],[46,53,58,65],[43,55,58,62],[45,57,61,64]],.36,1500)
def pizz(t0,t1,g=1,sp=.27):
    r=[74,None,78,74,None,81,78,None,79,None,75,79,None,74,None,69]
    for k in range(int((t1-t0)/sp)):
        if r[k%16]:put(mus,pluck(r[k%16]-12,.35,.7),t0+k*sp,.22*g,.2)
        if k%4==0:put(mus,pluck(50 if k%8 else 45,.5,.4),t0+k*sp,.24*g)
        if k%4==2:put(mus,jing(),t0+k*sp,.06*g)
pizz(60.04,66.1);bed(66.2,73.8,[[50,57,62,65],[48,55,60,64],[46,53,58,62]],.38,900)
for i,m in enumerate([77,76,74,70,69,70,67,65,69]):put(mus,pluck(m,1.8,.3),66.3+i*.82,.18)
pizz(75.16,78.5,1.1)
groove(78.72,83.4,1.1);bed(78.7,83.5,[[38,50,57,62],[45,57,61,64]],.35,1500);bed(83.5,85.1,[[38,50,57,62]],.5,1200)
# --- SFX cues (locked to picture / words)
imp(0,.9);whoosh(.12,.3,.5);whoosh(1.04,.35,.45);imp(1.80,.8);riser(3.18,1.1,.35);imp(3.18,1.1);riser(5.30,.9,.3)
for t in(5.30,6.10,6.75,7.30,7.98):whoosh(t,.3,.3,rng.uniform(-.5,.5))
imp(5.30,.6);whoosh(8.72,.45,.35);whoosh(10.30,.35,.4);pop(10.34)
for i in range(16):tick(11.95+.9*(i/16)**1.3,.16)
stamp(12.96);tick(14.22);pop(14.36);whoosh(15.30,.4,.35);pop(15.45);pop(16.42,.3);pop(16.7,.3);pop(16.98,.3);stamp(17.22)
whoosh(18.84,.4,.35);imp(19.26,.5);whoosh(20.70,.5,.4);whoosh(22.04,.45,.4)
for i in range(14):tick(22.1+.66*(i/14),.14)
imp(22.76,.6);whoosh(24.70,.6,.25);imp(28.06,.35);riser(29.32,.9,.3);imp(29.32,.7);imp(30.44,.9);whoosh(30.44,.4,.4)
imp(31.50,.6);whoosh(33.20,.4,.3);whoosh(34.88,.5,.3);riser(36.78,1.2,.3);crack(36.78);imp(36.78,1.1)
whoosh(37.90,.4,.3)
for i in range(6):pop(39.05+i*.33,.24);tick(39.05+i*.33,.18)
stamp(41.14);whoosh(42.02,.4,.35);imp(42.70,1);whoosh(44.32,.4,.35);metal(45.46);metal(45.70,.24)
for i in range(4):metal(46.0+i*.16,.2);tick(46.0+i*.16,.3)
whoosh(47.48,.4,.4);stamp(49.06);whoosh(49.82,.35,.35);stamp(50.26);stamp(51.00);riser(52.58,1,.35)
imp(52.58,1.0)
for t in(53.24,53.82,54.46,55.38):whoosh(t,.3,.3)
imp(54.46,.6);whoosh(57.40,.5,.3);imp(58.78,.7);whoosh(60.04,.4,.35);pop(60.9);pop(61.24)
whoosh(62.80,.35,.35);whoosh(64.50,.4,.35);pop(64.55);whoosh(66.20,.4,.25);pop(69.30,.4);whoosh(70.40,.35,.3);whoosh(71.60,.3,.25);whoosh(72.60,.3,.25);stamp(74.40)
whoosh(75.16,.35,.35);riser(77.32,.7,.3);pop(77.32,.7);imp(77.32,.5);pop(77.5,.4)
whoosh(78.70,.4,.4);imp(78.70,.6)
for t in(79.76,80.46,81.30,82.26,82.80):whoosh(t,.28,.28)
imp(83.52,.8);pop(83.6,.4)
for i in range(9):tick(83.95+i*.075,.14)
# --- room, ducking, mix
ir=rng.normal(0,1,(int(1.6*SR),2))*np.exp(-np.arange(int(1.6*SR))/SR*4)[:,None];ir/=np.sqrt((ir**2).sum(0))
def rev(x,w):return x+w*np.stack([fftconvolve(filt(x[:,c],180,'high'),ir[:,c])[:N] for c in(0,1)],1)
mus=rev(mus,.28);sfx=rev(sfx,.16)
sr,v=wavfile.read(W+'/voice_clean.wav');v=v.astype(float)/32768
v=np.vstack([v,np.zeros((max(0,N-len(v)),2))])[:N]
rms=lambda x:np.sqrt((x**2).mean())
e=np.sqrt(np.convolve(v[:,0]**2,np.ones(2400)/2400,'same'));e=lfilter([1-np.exp(-1/(SR*.12))],[1,-np.exp(-1/(SR*.12))],np.clip(e/.08,0,1))
loc=v[np.abs(v[:,0])>.02]
mus*=rms(loc)*.34/rms(mus);mus*=(1-.42*e)[:,None]
sfx*=.50/np.abs(sfx).max()
fade=np.minimum(1,(T-np.arange(N)/SR)/.35)[:,None]
for n,x in(('music',mus*fade),('sfx',sfx*fade),('mix',(v+mus*fade+sfx*fade)*.8)):
    wavfile.write(f'{W}/{n}.wav',SR,(np.clip(x,-1,1)*32767).astype(np.int16))
print('voice',20*np.log10(rms(loc)),'music',20*np.log10(rms(mus)),'mixpeak',np.abs(v+mus+sfx).max())
