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
def pizz(t0,t1,g=1,sp=.27):
    r=[74,None,78,74,None,81,78,None,79,None,75,79,None,74,None,69]
    for k in range(int((t1-t0)/sp)):
        if r[k%16]:put(mus,pluck(r[k%16]-12,.35,.7),t0+k*sp,.22*g,.2)
        if k%4==0:put(mus,pluck(50 if k%8 else 45,.5,.4),t0+k*sp,.24*g)
        if k%4==2:put(mus,jing(),t0+k*sp,.06*g)
