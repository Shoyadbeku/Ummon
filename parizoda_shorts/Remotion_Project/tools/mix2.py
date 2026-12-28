import sys,os,subprocess,numpy as np
sys.argv=['x']+sys.argv[1:]
exec(open('synth.py').read())

def load(p,ss=0,t=None,rate=1.):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',p,'-af',f'aresample={SR},asetrate={int(SR*rate)},aresample={SR}','-ac','2','-f','f32le','-'];return np.frombuffer(subprocess.run(c,stdout=subprocess.PIPE).stdout,np.float32).reshape(-1,2).astype(float).copy()
bt=np.load('bt.npy');print('beats',len(bt),'step',np.median(np.diff(bt)))
def add(B,a,t,g=1,fi=.02,fo=.3):
    a=a*g;n=min(len(a),int(fi*SR));a[:n]*=np.linspace(0,1,n)[:,None]
    n=min(len(a),int(fo*SR));a[-n:]*=np.linspace(1,0,n)[:,None]
    i=int(t*SR)
    if i<0:a=a[-i:];i=0
    a=a[:len(B)-i];B[i:i+len(a)]+=a
def box(x,w):
    c=np.concatenate([[0],np.cumsum(x)]);i=np.arange(len(x));a=np.maximum(0,i-w//2);b=np.minimum(len(x),i+w//2+1);return (c[b]-c[a])/(b-a)
# music: one Mixkit track (551), re-cut on its own beats so every section lands on the cut; doira layer on top
def sec(t0,t1,src,db,doira=0,pre=.25):
    b=bt[np.argmin(abs(bt-src))];a=load('mus/551.mp3',b-pre,t1-t0+pre+.35);w=SR*2
    loc=np.sqrt(box((a**2).mean(1),w)+1e-9);a*=(10**(db/20)/np.maximum(loc,.01))[:,None];add(mus,a,t0-pre,1,pre,.35)
    if doira:
        B=bt[(bt>=b-.01)&(bt<b+t1-t0)]-b+t0;st=np.median(np.diff(bt))/2
        for i,x in enumerate(B):
            put(mus,dum(),x,.5*doira*(1 if i%4==0 else .55 if i%4==3 else 0));put(mus,tak(),x+st,.2*doira,(-.3,.3)[i%2])
            if i%4 in(1,2):put(mus,tak(),x,.26*doira,.2)
            if i%2:put(mus,tak(),x+st*1.5,.12*doira,-.3)
            put(mus,jing(),x,.06*doira,.4);put(mus,jing(),x+st,.05*doira,-.4)
for a in((0,5.3,14,-25),(5.3,11.74,66,-19,1),(11.74,24.7,42,-22,.55),(24.7,29.32,4,-27),(29.32,31.5,82,-18,1.1),(31.5,52.58,18,-25),(52.58,60.04,98,-18,1.1),(66.2,73.84,26,-24),(78.7,85.1,112,-18,1)):sec(*a)
pizz(60.04,66.1,1.3);pizz(73.9,78.6,1.3)
for t in(.35,1.2,2.05,32.1,33.0,35.2,36.0,38.6,39.5,40.4,41.3,43.2,44.0):heart(mus,t,.6)
C_={}
def fx(n,t,g,rate=1.,cut=None,fo=.25):
    k=(n,rate,cut)
    if k not in C_:
        a=load(f'sfx/{n}.mp3',0,cut,rate);a/=np.abs(a).max();e=np.sqrt(box((a**2).mean(1),480));C_[k]=(a,(int(np.argmax(e))/SR))
    a,pk=C_[k];add(sfx,a.copy(),t-pk,g,.005,fo)
hit=lambda t,g=.5,r=1.:fx(1143,t,g,r,2.4,.8)
who=lambda t,g=.34,r=1.:fx(1489,t+.03,g,r,1.6)
arr=lambda t,g=.3:fx(1490,t+.03,g)
ppp=lambda t,g=.36:fx(1485,t,g)
shu=lambda t,g=.36:fx(1430,t,g)
tk=lambda t,g=.2:fx(1110,t,g)
thu=lambda t,g=.5:fx(1686,t,g,1.,3.2,1.2)
def rise(t,g=.32,l=1.4):a=load('sfx/1144.mp3',6.24-l,l);a/=np.abs(a).max();add(sfx,a,t-l,g,l*.6,.03)
def glass(t,g=.6):
    crack(t,g)
    for i in range(46):
        d=t+abs(rng.normal(0,.35));q=tt(.35);fz=rng.uniform(2500,8500);put(sfx,np.sin(2*np.pi*fz*q)*np.exp(-q*rng.uniform(14,40)),d,g*rng.uniform(.03,.13),rng.uniform(-.8,.8))
def beep(t,fz=980,d=.11,g=.16):q=tt(d);put(sfx,np.sin(2*np.pi*fz*q)*np.minimum(1,(d-q)*60)*np.minimum(1,q*300),t,g)
def scan(t0,t1,g=.18):q=tt(t1-t0);put(sfx,np.sin(2*np.pi*(260*q+900*q*q))*np.sin(np.pi*q/q[-1])+.3*filt(rng.normal(0,1,len(q)),[2000,7000],'band')*np.sin(np.pi*q/q[-1]),t0,g)
def cloth(t,d=.8,g=.35):q=tt(d);put(sfx,filt(rng.normal(0,1,len(q)),[250,2600],'band')*np.sin(np.pi*q/d)**1.5,t,g)
def rip(t,g=.5):q=tt(.32);put(sfx,filt(rng.normal(0,1,len(q)),[900,7500],'band')*(.5+.5*np.sign(np.sin(2*np.pi*70*q)))*np.exp(-q*7),t,g)
def bub(t0,t1,g=.1):
    for t in np.arange(t0,t1,.13):q=tt(.09);f0=rng.uniform(300,800);put(sfx,np.sin(2*np.pi*(f0*q+2400*q*q))*np.exp(-q*30),t+rng.uniform(0,.1),g,rng.uniform(-.6,.6))
# --- cues locked to picture
hit(.03,.5);who(.12,.4);scan(.27,.6,.3);beep(.57);beep(.78,980);who(1.04,.4,1.1)
for i in range(6):who(1.12+i*.12,.16,1.3);shu(1.12+i*.12,.16)
hit(1.8,.5);beep(2.4,880,.7,.12);glass(3.18,.75);hit(3.18,.7,.85);rise(5.3,.38,1.7);hit(5.3,.5)
for t in(6.1,6.75,7.3,7.98):who(t,.34,1+.08*(int(t*10)%4))
arr(8.72,.4);ppp(8.95,.4);
for i in range(14):tk(10.32+i*.055,.22)
hit(11.1,.3);who(11.74,.4);rise(12.96,.32,1.1)
for i in range(16):tk(11.85+i*.065,.12)
hit(12.96,.6);who(14.05,.3)
for i in range(10):shu(14.17+i*.054,.2)
who(15.3,.34);[ppp(15.42+i*.13,.3) for i in range(4)]
for i in range(4):shu(17.24+i*.073,.35);hit(17.62+i*.073,.28,1.25)
who(18.84,.36);hit(19.26,.45);who(20.1,.34,1.15);cloth(20.75,.95,.5);arr(20.8,.3);fx(1279,21.3,.12,1.,2.6,1)
who(22.04,.4);[tk(22.08+i*.045,.18) for i in range(15)];hit(22.76,.5)
for t in(25.84,26.32,26.98):shu(t,.55);hit(t,.32,.7)
cloth(27.7,1.3,.5);hit(28.98,.4,.65);rise(29.32,.32,.35);cloth(29.3,.35,.7);hit(29.32,.55);who(30.44,.42);hit(30.44,.4)
who(31.5,.3);hit(32.38,.65,.85);thu(32.38,.3);who(33.22,.34);shu(33.32,.5);beep(33.36,120,.5,.1);shu(33.45,.4);scan(33.85,34.2,.14)
who(34.88,.3);scan(35,36.6,.05);rise(36.78,.34,1.6);crack(36.78,.8);hit(36.78,.7,.8)
arr(37.9,.36)
for t in np.arange(38.03,38.98,.09):q=tt(.07);put(sfx,filt(rng.normal(0,1,len(q)),[1800,6000],'band')*np.hanning(len(q)),t,.16)
who(39.02,.3);[tk(39.12+i*.0875,.15) for i in range(24)];[ppp(39.05+i*.05,.16) for i in range(6)]
who(42.02,.32);[beep(42.05+i*.16,1200,.05,.08) for i in range(4)];beep(42.7,300,.9,.16);hit(42.7,.65,.8);who(44.32,.32)
for t,g in((45.46,.3),(45.7,.24),(46,.2),(46.16,.2),(46.32,.2),(46.48,.2)):metal(t,g)
hit(45.46,.4);who(47.48,.36);hit(49.06,.42);who(49.82,.32);hit(50.26,.42)
for i in range(4):who(51.0+i*.165+.12,.3,1.2);shu(51.12+i*.165,.3)
rise(52.58,.38,1.1);rip(52.56,.7);rip(52.62,.5);hit(52.58,.65)
for t in(53.4,54.04,54.6):who(t,.34,1.1)
arr(55.38,.36);who(57.4,.42);hit(57.55,.45);fx(1279,58.0,.09,1.,2.4,1)
arr(60.04,.36);ppp(60.1,.4);who(61.24,.34);ppp(61.3,.5);hit(61.28,.3,1.3);who(62.8,.34);hit(62.95,.3);who(63.85,.3);shu(64.5,.9);hit(64.5,.6,1.2);who(64.95,.32)
who(66.2,.32);beep(66.4,1500,.06,.14);beep(66.52,1500,.06,.14);who(68.08,.3);beep(68.2,1500,.06,.14);arr(68.5,.24);ppp(68.75,.42)
for t in(70.4,71.62,72.3):who(t,.32)
bub(70.6,73.7,.12);cloth(70.6,3.1,.16);rise(73.84,.26,1.2)
who(73.84,.34);ppp(74.3,.4);hit(74.4,.5);who(75.16,.32);rise(76.86,.28,1.);who(76.86,.34);ppp(77.32,.7);hit(77.32,.55,1.25)
arr(78.7,.38)
for i in range(4):who(78.98+i*.53,.28,1.1)
hit(81.3,.5);who(81.34,.36);hit(82.56,.45);ppp(82.8,.4);ppp(82.93,.4);who(83.52,.36);hit(83.52,.4);ppp(83.6,.36);[tk(83.85+i*.047,.16) for i in range(15)]
ir=rng.normal(0,1,(int(1.2*SR),2))*np.exp(-np.arange(int(1.2*SR))/SR*5)[:,None];ir/=np.sqrt((ir**2).sum(0))
rev=lambda x,w:x+w*np.stack([fftconvolve(filt(x[:,c],180,'high'),ir[:,c])[:N] for c in(0,1)],1);sfx=rev(sfx,.12)
sr,v=wavfile.read(W+'/voice_clean.wav');v=v.astype(float)/32768
if v.ndim==1:v=np.stack([v,v],1)
v=np.vstack([v,np.zeros((max(0,N-len(v)),2))])[:N]
rms=lambda x:np.sqrt((x**2).mean());e=np.sqrt(box(v[:,0]**2,2400));k=np.exp(-1/(SR*.12));e=lfilter([1-k],[1,-k],np.clip(e/.08,0,1));loc=v[np.abs(v[:,0])>.02]
mus*=rms(loc)*.42/rms(mus);mus*=(1-.45*e)[:,None];sfx*=(1-.25*e)[:,None];sfx=np.tanh(sfx*1.1)*.42
fade=np.minimum(1,(T-np.arange(N)/SR)/.35)[:,None];x=v+(mus+sfx)*fade
wavfile.write(W+'/mix2.wav',SR,(np.clip(x*.75,-1,1)*32767).astype(np.int16))
g=e>.8;print('speech-window dB voice %.1f music %.1f sfx %.1f'%tuple(20*np.log10(rms(z[g])) for z in(v,mus,sfx)))
