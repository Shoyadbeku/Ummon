# Original procedural score + SFX (no third-party samples).
import numpy as np, wave, sys, os
SR=48000; out=sys.argv[1]; os.makedirs(out,exist_ok=True)
rng=np.random.default_rng(7)
def save(name,x,st=True):
    x=np.asarray(x,np.float32); 
    if x.ndim==1: x=np.stack([x,x],1)
    x=x/ max(1e-9,np.abs(x).max())*0.89
    with wave.open(os.path.join(out,name),'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes())
def lp(x,a):  # one-pole lowpass, vectorised via cumulative filter approx
    from scipy.signal import lfilter
    return lfilter([1-a],[1,-a],x)
from scipy.signal import butter, sosfilt
def band(x,lo,hi): return sosfilt(butter(2,[lo,hi],btype='band',fs=SR,output='sos'),x)
def lowp(x,f): return sosfilt(butter(2,f,fs=SR,output='sos'),x)
def highp(x,f): return sosfilt(butter(2,f,btype='high',fs=SR,output='sos'),x)
def env(n,a,r):
    e=np.ones(n); A=int(a*SR); R=int(r*SR)
    e[:A]=np.linspace(0,1,A); e[-R:]*=np.linspace(1,0,R); return e
# ---- SCORE ----
D=428.0; N=int(D*SR); t=np.arange(N)/SR
# chord progression (A minor-ish, dark): roots in Hz, change every 16s
roots=[55.0,43.65,49.0,41.2]  # A1, F1, G1, E1
L=np.zeros(N); R=np.zeros(N)
seg=16.0
for k in range(int(D/seg)+1):
    s=int(k*seg*SR); e=min(N,int((k+1)*seg*SR)+SR*2)
    if s>=N: break
    tt=np.arange(e-s)/SR; r=roots[k%4]
    pad=np.zeros(e-s)
    for mult,amp in [(1,1),(1.5,.5),(2,.55),(3,.18),(2.997,.12),(4.01,.08)]:
        ph=rng.uniform(0,6.28)
        pad+=amp*np.sin(2*np.pi*r*mult*tt+ph+0.3*np.sin(2*np.pi*0.07*tt))
    w=env(e-s,3.0,3.0)
    L[s:e]+=pad*w; R[s:e]+=np.roll(pad,240)*w
# airy noise texture
nz=band(rng.standard_normal(N),300,2200)*0.08*(0.6+0.4*np.sin(2*np.pi*t/23))
L+=nz; R+=np.roll(nz,500)
# heartbeat-like pulse (tension), intensity curve by section
inten=np.interp(t,[0,8,28,124,130,183,265,268,336,364,388,410,428],[.9,.5,.45,.5,.75,.7,.75,.95,.8,.9,.5,.4,0])
pulse=np.zeros(N); bpm=72
for b in np.arange(0,D,60/bpm):
    i=int(b*SR); n=int(0.25*SR)
    if i+n>N: break
    tt=np.arange(n)/SR
    pulse[i:i+n]+=np.sin(2*np.pi*(52-20*tt)*tt)*np.exp(-tt*18)
    j=i+int(0.22*SR)
    if j+n<N: pulse[j:j+n]+=0.6*np.sin(2*np.pi*(50-20*tt)*tt)*np.exp(-tt*20)
L=lowp(L,2500)*0.5+pulse*0.9*inten; R=lowp(R,2500)*0.5+pulse*0.9*inten
master=np.interp(t,[0,1.5,420,428],[0,1,1,0])
save('score.wav',np.stack([L*master,R*master],1))
# ---- SFX ----
def whoosh(d=0.9):
    n=int(d*SR); x=rng.standard_normal(n); tt=np.arange(n)/SR
    f=np.geomspace(300,4000,n); y=np.zeros(n)
    for i in range(0,n,2400):
        y[i:i+2400]=band(x[i:i+2400],f[i]*0.6,min(f[i]*1.4,20000))
    return y*np.sin(np.pi*tt/d)**2
save('whoosh.wav',whoosh())
n=int(1.6*SR); tt=np.arange(n)/SR
impact=np.sin(2*np.pi*(70*np.exp(-tt*3)+28)*tt)*np.exp(-tt*3.2)+0.25*lowp(rng.standard_normal(n),900)*np.exp(-tt*9)
save('impact.wav',impact)
n=int(3.0*SR); tt=np.arange(n)/SR
riser=band(rng.standard_normal(n),200,6000)*(tt/3)**2+0.4*np.sin(2*np.pi*(110+300*(tt/3)**2)*tt)*(tt/3)
riser*=np.r_[np.ones(n-2400),np.linspace(1,0,2400)]
save('riser.wav',riser)
n=int(0.09*SR); tt=np.arange(n)/SR
save('tick.wav',np.sin(2*np.pi*2400*tt)*np.exp(-tt*90)+0.4*highp(rng.standard_normal(n),3000)*np.exp(-tt*150))
n=int(1.4*SR); tt=np.arange(n)/SR
ding=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*dk) for f,a,dk in [(1318.5,1,3),(1975.5,.6,4),(2637,.35,6),(3951,.15,8)])
save('ding.wav',ding)
n=int(0.35*SR); tt=np.arange(n)/SR
save('click.wav',np.sin(2*np.pi*900*tt)*np.exp(-tt*60)+0.3*highp(rng.standard_normal(n),2000)*np.exp(-tt*80))
# celebratory jingle (for "losses disguised as wins" demo) - original arpeggio
notes=[523.25,659.25,783.99,1046.5,783.99,1046.5,1318.5]
y=np.zeros(int(2.2*SR))
for k,f in enumerate(notes):
    i=int(k*0.13*SR); m=int(0.5*SR); tt=np.arange(m)/SR
    seg=(np.sign(np.sin(2*np.pi*f*tt))*0.3+np.sin(2*np.pi*f*tt))*np.exp(-tt*7)
    y[i:i+m]+=seg[:len(y)-i]
save('jingle.wav',lowp(y,6000))
n=int(1.2*SR); tt=np.arange(n)/SR
save('sub.wav',np.sin(2*np.pi*42*tt)*np.exp(-tt*2.5)*np.minimum(1,tt*200))
# roulette ball spin + drop
n=int(3.2*SR); tt=np.arange(n)/SR
rate=np.interp(tt,[0,2.6,3.2],[28,8,0]); ph=np.cumsum(rate)/SR; y=np.zeros(n)
for k in range(int(ph[-1])):
    i=np.searchsorted(ph,k)
    m=min(int(0.02*SR),n-i); 
    if m>0: y[i:i+m]+=highp(rng.standard_normal(m),2500)*np.exp(-np.arange(m)/SR*300)
save('roulette.wav',y)
print("ok")
