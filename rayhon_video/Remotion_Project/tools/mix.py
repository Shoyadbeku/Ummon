import subprocess,numpy as np
SR=48000;N=int(83.96*SR)+1
def load(f,af=None,ss=0,t=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f]+(['-af',af] if af else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
def box(x,n):
    c=np.cumsum(np.r_[0,np.pad(x.astype(np.float64),(n//2,n-n//2-1),'edge')]);return ((c[n:]-c[:-n])/n).astype(np.float32)
rms=lambda a:np.sqrt((a**2).mean()+1e-12)
# --- voice: cleanup, clarity, density; timbre untouched
v=load('voice.mp3','highpass=f=75,afftdn=nr=9:nf=-52:tn=1,equalizer=f=230:t=q:w=1.1:g=-1.8,equalizer=f=3400:t=q:w=1.0:g=2.4,treble=g=2:f=9500,acompressor=threshold=-34dB:ratio=3:attack=8:release=140:makeup=4,deesser=i=0.35:m=0.5:f=0.5,loudnorm=I=-15.5:TP=-2:LRA=7:linear=true')[:N]
v=np.vstack([v,np.zeros((N-len(v),2),np.float32)]) if len(v)<N else v
env=box(np.abs(v).mean(1),2400);k=int(.12*SR);gate=(env>.012).astype(np.float32);gate=box(gate,k).clip(0,1)
M=np.zeros((N,2),np.float32);S=np.zeros((N,2),np.float32)
def put(B,a,t,g=1,fi=0,fo=0):
    a=a*g
    if fi:n=int(fi*SR);a[:n]*=np.linspace(0,1,n)[:,None]**.7
    if fo:n=int(fo*SR);a[-n:]*=np.linspace(1,0,n)[:,None]**.7
    i=int(t*SR)
    if i<0:a=a[-i:];i=0
    a=a[:N-i];B[i:i+len(a)]+=a
# --- music: one track, five sections levelled to the story
for st,ln,src,db in [(0,32.9,42,-24),(32.3,12.6,0.45,-27),(44.4,22.5,69.3,-22),(66.6,13.4,128.9,-28),(79.2,4.76,97.3,-21)]:
    a=load('mus/614.mp3',ss=src,t=ln)
    w=SR*2;loc=np.sqrt(np.maximum(box((a**2).mean(1),w),0)+1e-8);a*=(10**(db/20)/np.maximum(loc,.012))[:,None]
    put(M,a,st,1,.6 if st else .02,.6)
M*=(1-.5*gate)[:,None]*1.25
# --- sound design: every hit is aligned by its loudest moment
C={}
def sfx(n,t,g,pk=0,cut=None,rate=None,fo=.25):
    key=(n,cut,rate)
    if key not in C:
        a=load(f'sfx/{n}.mp3',f'asetrate=44100*{rate},aresample=48000' if rate else None,t=cut);C[key]=a/max(1e-3,np.abs(a).max())
    put(S,C[key].copy(),t-pk/(rate or 1),g,0,fo)
hit=lambda t,g=.5,r=None:sfx(1143,t,g,.62,2.6,r,.8)
who=lambda t,g=.3,r=None:sfx(1489,t+.05,g,.70,1.5,r)
pop=lambda t,g=.3:sfx(1485,t,g,.08)
arr=lambda t,g=.3:sfx(1490,t+.05,g,.72)
shut=lambda t,g=.3:sfx(1430,t,g,.14)
tick=lambda t,g=.16:sfx(1110,t,g,.14)
thun=lambda t,g=.5:sfx(1686,t,g,.08,3.4,None,1.2)
rise=lambda t,g=.3,l=2.2:put(S,(lambda a:a/np.abs(a).max())(load('sfx/1144.mp3',ss=6.24-l,t=l)),t-l,g,.4,.03)
hit(.03,.62);who(.55,.42);who(.92,.36,1.2);hit(1.12,.42);pop(1.5,.22);who(2.15,.3);shut(2.75);shut(3.35);who(4.2,.34);pop(4.5,.3);pop(4.64,.3);arr(5.9,.3)
hit(8.5,.6);thun(8.5,.22);who(9.2,.34);[tick(9.65+i*.07) for i in range(9)];pop(10.7,.3);[tick(10.95+i*.13,.22) for i in range(6)];hit(11.65,.3);who(12.9,.34);pop(13.4,.42);who(14.4,.3);shut(14.42)
who(15.85,.34);who(17.95,.32,1.15);hit(18.72,.42);sfx(1279,18.8,.08,.96,2.5);who(20.3,.3);shut(20.32);shut(20.6);shut(20.9);who(21.65,.34);who(23.45,.32,1.15);pop(24.05,.26);who(24.95,.34);shut(26.15,.3);who(27.2,.34);hit(27.25,.3);who(29.2,.3);shut(30.6);pop(31.2,.2)
thun(33.92,.72);hit(33.92,.62,.85);arr(34.95,.28);who(36.4,.3);who(37.35,.3,1.15);thun(38.45,.42);hit(40.15,.42,.7);hit(43.27,.5)
rise(44.65,.26,1.3);who(44.65,.34);who(45.3,.34,1.1);who(45.95,.36,1.2);who(47.15,.34);shut(48.25,.22);arr(48.5,.2);who(49.25,.3);who(50.4,.3,1.15);who(52.1,.32);[tick(52.35+i*.07) for i in range(9)];hit(53.05,.3);arr(54.15,.3);pop(55.1,.26)
hit(56.6,.46);[tick(56.75+i*.07) for i in range(8)];who(58.35,.34);sfx(1279,58.95,.13,.96,3.5,None,1.5)
put(S,(lambda a:a/np.abs(a).max())(load('sfx/3035.mp3',ss=6,t=5.2)),57.6,.3,.8,1.2)
hit(60.62,.34);who(61.45,.3);who(62.2,.3,1.15);rise(62.92,.3,1.6)
for i,t in enumerate([62.92,63.26,63.6,63.94,64.24,64.54,64.86]):hit(t,.5 if i in(0,6) else .3,1.15 if i%2 else None);shut(t,.16)
rise(66.78,.34,1.9);hit(66.82,.6,.75)
for d in [3,11,16,27,33]:shut(69.4+d/30,.4)
who(70.8,.32);arr(71.3,.26);pop(71.5,.42);who(71.9,.32);who(73.2,.28);hit(74.0,.26);pop(74.45,.22);who(76.0,.34);hit(77.98,.5);sfx(103,78.0,.12,.78)
for i in range(4):who(79.32+i*.17,.2,1.1+.06*i);pop(79.42+i*.17,.2)
[pop(80.6+i*13/30,.1) for i in range(5)];who(82.7,.34);[sfx(1109,83.04+i*.09,.12,.06) for i in range(6)];hit(83.8,.34);pop(83.78,.35)
r=np.random.default_rng(3)
def noise(n,lo,hi):
    F=np.fft.rfft(r.normal(size=(n,2)),axis=0);fr=np.fft.rfftfreq(n,1/SR);F*=(((fr>lo)&(fr<hi))/np.sqrt(np.maximum(fr,1)))[:,None];a=np.fft.irfft(F,n,axis=0);return (a/np.abs(a).max()).astype(np.float32)
put(S,noise(int(2.6*SR),500,9000),38.3,.16,.3,.9)                       # rain (synthesised)
for a,b in[(24.95,32.2),(2.15,4.2)]:                                     # projector clatter (synthesised)
    n=int((b-a)*SR);x=noise(n,900,5000);t=np.arange(n)/SR;x*=(np.exp(-((t*18)%1)*7))[:,None];put(S,x,a,.05,.2,.3)
def beat(t,g=.55):                                                      # heartbeat (synthesised)
    for d,q in((0,1),(.19,.7)):
        n=int(.3*SR);x=np.arange(n)/SR;w=np.sin(2*np.pi*(46+34*np.exp(-x*32))*x)*np.exp(-x*13);put(S,np.stack([w,w],1).astype(np.float32),t+d,g*q)
for t in(32.35,33.15,67.15,67.95,68.72,41.5,42.4):beat(t)
S*=(1-.28*gate)[:,None]*.62
X=v+M+S
print('voice %.1f music %.1f sfx %.1f dB rms | voice/music in speech %.1f dB'%tuple(20*np.log10(z) for z in(rms(v),rms(M),rms(S),rms(v[gate>.9])/rms(M[gate>.9]))))
X[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','alimiter=limit=0.8:attack=4:release=60:level=false,volume=0.4dB','-c:a','pcm_s16le','rem/public/mix.wav'],stdin=subprocess.PIPE);p.communicate(X.astype(np.float32).tobytes())
import wave
for n,z in(('voice',v),('ms',M+S)):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-',f'{n}_stem.wav'],input=z.astype(np.float32).tobytes())
