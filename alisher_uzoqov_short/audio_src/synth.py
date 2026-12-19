# Original synthesized cinematic score + SFX (no third-party audio).
import numpy as np, wave, sys
SR=48000; DUR=62.8; N=int(SR*DUR)
rng=np.random.default_rng(7)
def t_(d): return np.arange(int(SR*d))/SR
def env(n,a,r):
    e=np.ones(n); A=int(a*SR); R=int(r*SR)
    if A: e[:A]=np.linspace(0,1,A)
    if R: e[-R:]*=np.linspace(1,0,R)**2
    return e
def lp(x,c):  # one-pole lowpass
    a=np.exp(-2*np.pi*c/SR); y=np.empty_like(x); s=0.0
    for i in range(len(x)): s=(1-a)*x[i]+a*s; y[i]=s
    return y
def lpv(x,cs):
    y=np.empty_like(x); s=0.0
    for i in range(len(x)):
        a=np.exp(-2*np.pi*cs[i]/SR); s=(1-a)*x[i]+a*s; y[i]=s
    return y
def add(buf,x,at,g=1.0):
    i=int(at*SR); j=min(len(buf),i+len(x)); buf[i:j]+=g*x[:j-i]
hz=lambda m:440*2**((m-69)/12)
# ---------------- music ----------------
mus=np.zeros(N)
bpm=92; beat=60/bpm; bar=4*beat
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
bass=[45,41,36,43]
t0=0.0; k=0; T=0.0
while T<DUR:
    c=chords[k%4]; d=2*bar
    tt=t_(d+1.0); e=env(len(tt),1.2,1.4)
    pad=np.zeros(len(tt))
    for m in c+[c[0]+12]:
        for det in (-0.12,0.12):
            f=hz(m)*(1+det/100)
            pad+=np.sin(2*np.pi*f*tt+np.sin(2*np.pi*0.3*tt))*0.5+0.25*np.sign(np.sin(2*np.pi*f*tt))*0.3
    pad=lp(pad*e,1400)*0.05
    add(mus,pad,T)
    # sub bass 8th pulse (starts after hook section)
    for i in range(16):
        st=T+i*beat/2
        if st<5.9 or st>=DUR: continue
        if 53.9<=st<57.0: continue
        bt=t_(beat/2); f=hz(bass[k%4])
        b=np.sin(2*np.pi*f*bt)*env(len(bt),0.005,0.18)*np.exp(-bt*3)
        add(mus,b*0.16,st)
    T+=d; k+=1
# kick + hats
for i in range(int(DUR/beat)+1):
    st=i*beat
    if st<5.9 or 53.9<=st<57.0 or st>61.8: continue
    kt=t_(0.35); f=50+90*np.exp(-kt*30)
    kick=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-kt*9)
    add(mus,kick*0.32,st)
    ht=t_(0.06); hat=rng.standard_normal(len(ht))*np.exp(-ht*70)
    hat=hat-lp(hat,6000); add(mus,hat*0.05,st+beat/2)
# hook pre-roll: tension drone 0-5.9
dt=t_(5.9); dr=(np.sin(2*np.pi*hz(33)*dt)+0.5*np.sin(2*np.pi*hz(45)*dt*1.002))*env(len(dt),0.05,0.4)*0.12
add(mus,dr,0)
# final swell
st=t_(4.0); sw=sum(np.sin(2*np.pi*hz(m)*st) for m in [57,64,69,72])*env(len(st),2.5,1.2)*0.05
add(mus,lp(sw,2000),57.5)
# ---------------- SFX ----------------
sfx=np.zeros(N)
def whoosh(d=0.6,up=True):
    tt=t_(d); n=rng.standard_normal(len(tt)); x=tt/d
    cut=(300+5000*(x if up else 1-x)**2)
    w=lpv(n,cut)*np.sin(np.pi*x)**1.5
    return w/np.max(np.abs(w))
def impact(d=1.6,deep=1.0):
    tt=t_(d); f=38+70*np.exp(-tt*14)
    boom=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.6/deep)
    n=lp(rng.standard_normal(len(tt)),2500)*np.exp(-tt*16)
    x=boom+0.6*n; return x/np.max(np.abs(x))
def riser(d=2.0):
    tt=t_(d); x=tt/d; n=lpv(rng.standard_normal(len(tt)),400+7000*x**2)
    tone=np.sin(2*np.pi*np.cumsum(200+900*x**2)/SR)*0.35
    r=(n+tone)*x**2; return r/np.max(np.abs(r))
def tick():
    tt=t_(0.03); return np.sin(2*np.pi*2400*tt)*np.exp(-tt*200)
def pop():
    tt=t_(0.12); return np.sin(2*np.pi*np.cumsum(900-600*tt/0.12)/SR)*np.exp(-tt*35)
def tape_stop(d=0.5):
    tt=t_(d); f=180*(1-tt/d)**2+20; x=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*env(len(tt),0.0,0.1)
    return lp(x,1200)*0.6
cues=[('impact',0.0,0.55),('whoosh',0.30,0.22),('whoosh',0.62,0.22),('impact',1.05,0.6),
 ('riser',3.75,0.28,2.1),('impact',5.9,0.55),('whoosh',11.0,0.25),('tape',15.8,0.35),('whoosh',16.0,0.22),
 ('whoosh',21.3,0.25),('whoosh',26.85,0.25),('bass',31.25,0.45),('impact',34.85,0.65),('stamp',39.0,0.6),
 ('rewind',43.6,0.35),('whoosh',48.1,0.25),('riser',52.3,0.25,1.6),('impact',55.55,0.7),('whoosh',56.9,0.25),('pop',60.4,0.4),('pop',61.1,0.4)]
for c in cues:
    kind,at,g=c[:3]
    if kind=='impact': x=impact()
    elif kind=='whoosh': x=whoosh()
    elif kind=='riser': x=riser(c[3])
    elif kind=='tape': x=tape_stop()
    elif kind=='bass': x=impact(1.2,1.5)
    elif kind=='stamp': x=impact(0.7,0.4)
    elif kind=='rewind': x=whoosh(0.9,False)
    elif kind=='pop': x=pop()
    add(sfx,x,at,g)
# counter ticks 28.0-30.6 (50+ counter)
for i in range(26): add(sfx,tick(),28.0+i*0.1,0.12)
for i in range(18): add(sfx,tick(),49.3+i*0.09,0.10)   # money counter
def save(fn,x):
    x=np.clip(x,-1,1); st=np.stack([x,x],1)
    with wave.open(fn,'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
save('public/audio/music.wav',mus/np.max(np.abs(mus))*0.8)
save('public/audio/sfx.wav',sfx/np.max(np.abs(sfx))*0.9)
print('ok')
