"""Ovozni tozalash + musiqa (ducking) + SFX. Natija: public/mix.wav, -14 LUFS."""
import subprocess as sp,numpy as np,os
from scipy.signal import fftconvolve
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; D=74.64; N=int(D*SR)
def load(p,af="anull"):
    b=sp.run(["ffmpeg","-v","error","-i",p,"-af",af,"-ac","2","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,"float32").reshape(-1,2).copy()
v=load(H+"/voice.mp3","afftdn=nr=8:nf=-55,highpass=f=75,equalizer=f=230:t=q:w=1:g=-1.5,equalizer=f=3400:t=q:w=1.1:g=2.2,equalizer=f=11000:t=h:w=4000:g=1.2,deesser=i=0.25,acompressor=threshold=-20dB:ratio=2.6:attack=8:release=120:makeup=1.5")
V=np.zeros((N,2)); n=min(N,len(v)); V[:n]=v[:n]; V*=0.13/np.sqrt((V[np.abs(V).max(1)>.02]**2).mean())
m=load(H+"/music.mp3")[:N]; M=np.zeros((N,2)); M[:len(m)]=m; M/=np.sqrt((M**2).mean())
# ovoz bor joyda musiqa pasayadi
e=np.sqrt(fftconvolve((V**2).mean(1),np.ones(int(.12*SR))/int(.12*SR),"same").clip(0)); g=np.clip(e/.05,0,1)
k=np.exp(-np.arange(int(.5*SR))/(.16*SR)); g=fftconvolve(g,k/k.sum(),"full")[:N]
t=np.arange(N)/SR
lvl=np.interp(t,[0,.3,7.4,7.6,21,44,44.1,46.3,46.4,60.5,60.6,73,74.64],[.6,1,1.05,1.2,1,1.05,.55,.7,1.15,1.15,1.3,1.1,.75])
M*= (0.040*(1-.52*g)*lvl)[:,None]
# musiqa bir lahza to'xtaydi: "HECH QACHON"
M*=np.interp(t,[36.75,36.95,37.6,37.75],[1,.1,.1,1])[:,None]
S=np.zeros((N,2)); C={}
def fx(i,at,g=.3,off=0,ln=None,peak=False,fade=.08):
    if i not in C: C[i]=load(f"{H}/sfx/{i}.mp3"); C[i]/=np.abs(C[i]).max()
    a=C[i]
    if peak: at-=np.abs(a).max(1).argmax()/SR
    a=a[int(off*SR):][:int(ln*SR) if ln else None].copy(); q=min(len(a),int(fade*SR)); a[-q:]*=np.linspace(1,0,q)[:,None]
    s=int(at*SR)
    if s<0: a=a[-s:]; s=0
    a=a[:N-s]; S[s:s+len(a)]+=a*g
W1,W2,BOOM,HIT,HEART,RISE,SHUT,SHUT2,POP=1490,1492,788,2902,490,790,1133,1430,3005
fx(BOOM,.05,.5,peak=True,ln=3); fx(HIT,.42,.3,peak=True,ln=2)
for a in (1.26,1.98,4.36,5.68,8.42,15.62,17.3,24.7,32.58,41.4,46.36,48.24,68.86): fx(W1,a+.08,.17,peak=True)
for a in (10.86,16.16,27.7,33.96,38.76,49.36,56.8,58.66,70.62,73.0): fx(W2,a+.1,.17,peak=True)
for a in (1.38,1.56,1.78,3.02,3.35,3.8,4.05): fx(SHUT2,a,.2)
fx(498,4.95,.38,peak=True); fx(HEART,6.2,.4); fx(HEART,6.95,.4)
fx(RISE,7.55,.2,peak=True); fx(1143,7.65,.42,peak=True)
fx(166,9.4,.16); fx(166,10.0,.16)
for i in range(15): fx(1125,11.25+i*.1,.10)
fx(HEART,12.75,.35); fx(SHUT,13.75,.22); fx(487,14.55,.06,ln=1.1); fx(498,15.02,.42,peak=True)
for a in (16.25,17.7,20.05): fx(POP,a,.28)
fx(677,22.95,.22,ln=2.2); fx(498,23.05,.35,peak=True); fx(SHUT,25.2,.3)
fx(HEART,30.35,.3); fx(HEART,31.25,.3); fx(498,31.7,.35,peak=True)
fx(784,37.08,.22,peak=True,ln=5); fx(BOOM,37.12,.48,peak=True,ln=3); fx(498,37.5,.45,peak=True)
fx(W2,39.6,.14,peak=True); fx(POP,39.75,.3)
fx(632,44.0,.13,ln=2.3,fade=.1); fx(HIT,44.3,.35,peak=True,ln=2.2); fx(BOOM,46.4,.3,peak=True,ln=2.5)
for a in (.35,.62,.95,1.25,1.55,1.8): fx(POP,49.36+a+.3,.24); fx(498,49.36+a+.32,.11,peak=True)
for a in (54.1,54.75,55.4,56.0): fx(HEART,a,.34)
fx(2350,57.75,.09); fx(1143,59.05,.38,peak=True); fx(432,58.8,.10,ln=2,off=2)
for i in range(12): fx(1125,62.05+i*.08,.10)
for i in range(16): fx(1125,64.4+i*.07,.10)
fx(498,62.95,.4,peak=True); fx(BOOM,65.45,.4,peak=True,ln=2.5)
fx(432,67.1,.12,off=6,ln=1.9,fade=.4); fx(498,71.95,.35,peak=True); fx(POP,72.08,.3); fx(POP,72.23,.3)
for i in range(11): fx(1125,73.15+i*.05,.11)
fx(POP,74.0,.32)
X=V+M+S; X[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]
db=lambda a:round(20*np.log10(np.sqrt((a**2).mean())+1e-9),1); print("RMS dB  ovoz",db(V),"musiqa",db(M),"sfx",db(S))
raw=H+"/_raw.wav"
sp.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","2","-i","-",raw],input=X.astype("float32").tobytes(),check=True)
import json,re
r=sp.run(["ffmpeg","-hide_banner","-i",raw,"-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(re.search(r"\{[^{}]*\}",r[r.rfind("{"):])[0])
gain=-14-float(j["input_i"])
sp.run(["ffmpeg","-v","error","-y","-i",raw,"-af",f"volume={gain}dB,alimiter=limit=0.82:attack=3:release=60:level=0","-ar","48000","-c:a","pcm_s16le",H+"/../public/mix.wav"],check=True); os.remove(raw)
print("kirish",j["input_i"],"LUFS -> gain",round(gain,1))
