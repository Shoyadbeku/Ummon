"""Ovoz tozalash + musiqa + SFX. Ishga tushirish: python3 audio/mix.py  -> public/mix.wav"""
import subprocess, numpy as np, os
P=os.path.join(os.path.dirname(__file__),'..','public'); R=48000; N=int(74.67*R)
def load(f,af='anull',ch=2):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{P}/{f}','-af',af,'-ar',str(R),'-ac',str(ch),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,'f4').reshape(-1,ch).copy()
db=lambda x:10**(x/20)
# Ovoz: shovqin, past chastota, EQ, de-esser, yumshoq kompressiya, balandlik
v=load('voice.mp3','highpass=f=75,afftdn=nr=8:nf=-52,equalizer=f=240:t=q:w=1.1:g=-1.5,equalizer=f=3400:t=q:w=1:g=2.2,equalizer=f=10500:t=h:w=4000:g=1.5,deesser=i=0.25:m=0.4:f=0.5,acompressor=threshold=-30dB:ratio=2.6:attack=8:release=140:makeup=1,loudnorm=I=-15:TP=-2:LRA=7',1)[:N,0]
v=np.pad(v,(0,N-len(v))); mix=np.zeros((N,2),'f4')
def put(buf,x,t,g,maxd=None,fo=.25,peak=None):
    if maxd: x=x[:int(maxd*R)].copy(); k=min(len(x),int(fo*R)); x[-k:]*=np.linspace(1,0,k)[:,None]
    a=int(t*R)
    if a<0: x=x[-a:]; a=0
    x=x[:N-a]; buf[a:a+len(x)]+=x*db(g)
norm=lambda x:x/max(1e-6,np.abs(x).max())
def fade(x,i,o):
    a,b=int(i*R),int(o*R); x=x.copy(); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; return x
from scipy.signal import oaconvolve
rms=lambda x:np.sqrt((x**2).mean())
# Musiqa: 0–53.4 qorong'i/keng, 53.4 dan ko'tarinki
m=np.zeros((N,2),'f4'); a=load('sfx/184.mp3'); b=load('sfx/846.mp3')
A=a[int(8*R):int((8+54.6)*R)]; A=fade(A/rms(A)*db(-24),.05,1.6); put(m,A,0,0)
bs=int(64*R); B=b[bs:bs+int(21.6*R)]; B=fade(B/rms(B)*db(-22.5),.25,.35); put(m,B,53.2,0)
# "Eshik yopildi" va "bir kun keldi" oldidan musiqa bir lahza tinadi
t=np.arange(N)/R; dip=np.ones(N)
for s,e in((37.75,38.6),(52.95,53.4)): dip*=1-.85*np.clip(np.minimum((t-s)/.06,(e+.5-t)/.5),0,1)
# Sidechain: ovoz bor joyda ~5 dB pasayadi
w=int(.02*R); env=np.sqrt(np.maximum(oaconvolve(v**2,np.ones(w)/w,'same'),0)); act=(env>db(-34)).astype('f4'); w=int(.22*R); act=oaconvolve(act,np.hanning(w)/np.hanning(w).sum(),'same')
m*=(dip*(1-.45*act))[:,None]; mix+=m
S={i:norm(load(f'sfx/{i}.mp3')) for i in(1492,1490,1143,788,2902,772,790,194,196,2561,498,2358,2354,485,476,1457,784,1489,2182)}
def pk(i,t,g,d=None): # cho'qqisi t vaqtga tushadigan qilib qo'yish
    x=S[i]; mono=np.abs(x).max(1); k=int(np.argmax(mono>.6)); put(mix,x,t-k/R,g,(k/R+d) if d else None)
pk(1457,.02,-17,.35); pk(788,.12,-11,2); pk(772,1.62,-15); pk(1490,2.42,-16); pk(498,2.98,-10,1.5)
for tt in(4.44,7.64,11.33,19.0,36.07,42.9-2.0,48.95): pk(1492,tt,-18)
for tt in(9.05,13.0,14.62,23.9,29.11,45.2,51.35,55.0,57.1,60.9,63.44,67.84,70.8): pk(1490,tt,-19)
pk(2182,6.52,-9); pk(498,6.55,-13,1.2); pk(2561,5.5,-26,.8)
pk(790,9.0,-20); pk(498,9.08,-11,1.6); pk(2358,12.0,-15); pk(498,12.02,-14,1)
for i in range(8): put(mix,S[2358],14.65+i*.1,-27)
pk(1489,21.0,-22)
for tt,g in((30.2,-17),(30.66,-12),(31.92,-14),(32.45,-15),(34.4,-15),(35.05,-15),(35.3,-13),(46.52,-14),(71.8,-16)): pk(772 if g<-13 else 498,tt,g,1)
pk(2150 if 2150 in S else 2182,46.72,-11)
pk(194,37.84,-5); pk(788,37.86,-9,1.6)
for i in range(10): put(mix,S[2358],41.27+i*.133,-20+i*.4)
pk(498,43.06,-13,1); pk(772,44.0,-14)
for i in range(3): pk(2182,49.93+i*.133,-14)
pk(498,51.42,-13,1.2); pk(790,53.36,-15); pk(1143,53.45,-10,2.6)
put(mix,fade(S[476][:int(2.6*R)],.3,1.0),55.5,-25); pk(498,57.95,-13,1.2); pk(2354,60.3,-20)
put(mix,S[2354],66.05,-19); pk(498,69.52,-13,1); pk(498,70.9,-13,1); pk(772,72.0,-14); pk(2354,73.62,-14)
mix+=v[:,None]*db(0)
np.clip(mix,-4,4).astype('f4').tofile('/tmp/mix.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i','/tmp/mix.f32','-af','alimiter=limit=0.82:attack=3:release=60:level=false,volume=-1.7dB','-c:a','pcm_s16le',f'{P}/mix.wav'],check=True); os.remove('/tmp/mix.f32')
print('ovoz/musiqa farqi dB (nutq paytida):',round(20*np.log10(rms(v[act>.8])/rms(m[act>.8])),1))
