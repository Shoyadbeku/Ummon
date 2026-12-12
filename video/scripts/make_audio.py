"""Synthesize sound effects and a cinematic music bed (no external assets)."""
import numpy as np, wave, os
SR=44100
OUT=os.path.join(os.path.dirname(__file__),"..","public","sfx")
rng=np.random.default_rng(7)
def save(name,x,st=False):
    x=np.asarray(x,dtype=np.float64)
    if not st: x=np.stack([x,x],1)
    x=x/ (np.abs(x).max()+1e-9)*0.95
    with wave.open(os.path.join(OUT,name),"wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x*32767).astype(np.int16).tobytes())
def t(d): return np.arange(int(SR*d))/SR
def onepole(x,a):  # simple lowpass, a can be array
    y=np.zeros_like(x); s=0.0
    a=np.broadcast_to(a,x.shape)
    for i in range(len(x)):
        s+=a[i]*(x[i]-s); y[i]=s
    return y
def lp(x,fc):
    fc=np.broadcast_to(fc,x.shape); a=1-np.exp(-2*np.pi*fc/SR); return onepole(x,a)
def hp(x,fc): return x-lp(x,fc)

# whoosh: noise with sweeping bandpass, swelling then fading
d=0.9; tt=t(d); n=rng.standard_normal(len(tt))
env=np.sin(np.pi*np.clip(tt/d,0,1))**2.2
fc=300+3800*np.sin(np.pi*tt/d)**2
w=hp(lp(n,fc),fc*0.35)*env
pan=np.clip(tt/d,0,1)
save("whoosh.wav",np.stack([w*(1-pan*0.6),w*(0.4+pan*0.6)],1),st=True)

# fast whoosh (whip)
d=0.45; tt=t(d); n=rng.standard_normal(len(tt))
env=(tt/d)**1.5*np.exp(-((tt/d-0.7)**2)/0.04)
fc=800+5000*(tt/d)
save("whip.wav",hp(lp(n,fc),400)*env)

# impact: sub drop + punchy body + noise crack + tail
d=2.2; tt=t(d)
f=38+90*np.exp(-tt*9)
sub=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.2)
body=np.sin(2*np.pi*np.cumsum(120+200*np.exp(-tt*30))/SR)*np.exp(-tt*14)
cr=lp(rng.standard_normal(len(tt)),2500)*np.exp(-tt*22)
tail=lp(rng.standard_normal(len(tt)),400)*np.exp(-tt*2.5)*0.25
save("impact.wav",np.tanh(1.6*(sub*1.0+body*0.7+cr*0.6+tail)))

# soft thud for card landing
d=0.9; tt=t(d)
th=np.sin(2*np.pi*np.cumsum(55+120*np.exp(-tt*25))/SR)*np.exp(-tt*7)+lp(rng.standard_normal(len(tt)),900)*np.exp(-tt*30)*0.5
save("thud.wav",np.tanh(2*th))

# riser: rising noise + rising tone
d=2.0; tt=t(d); x=tt/d
n=hp(lp(rng.standard_normal(len(tt)),500+8000*x**2),300)
tone=np.sin(2*np.pi*np.cumsum(180+900*x**2)/SR)*0.25
save("riser.wav",(n+tone)*x**2.5)

# shimmer / sparkle (for years / reveals)
d=1.6; tt=t(d); s=np.zeros_like(tt)
for k,f0 in enumerate([1318.5,1760,2217.5,2637,3520]):
    st=int(k*0.05*SR); seg=tt[:len(tt)-st]
    s[st:]+=np.sin(2*np.pi*f0*seg)*np.exp(-seg*3.2)*0.4
save("shimmer.wav",s)

# tick (counter)
d=0.05; tt=t(d)
save("tick.wav",np.sin(2*np.pi*2400*tt)*np.exp(-tt*120))

# ---------------- music bed ----------------
D=68.0; tt=t(D); N=len(tt)
def saw(f,ph=0): return 2*((f*tt+ph)%1)-1
music=np.zeros((N,2))
# chord progression (D minor): Dm - Bb - F - C, 8s each, repeating
chords=[[146.83,174.61,220.0],[116.54,146.83,174.61],[174.61,220.0,261.63],[130.81,164.81,196.0]]
seg=8.0
pad=np.zeros((N,2))
for ci in range(int(np.ceil(D/seg))):
    c=chords[ci%4]; a=int(ci*seg*SR); b=min(N,int((ci+1)*seg*SR)+int(1.5*SR))
    if a>=N: break
    tl=tt[:b-a]
    env=np.minimum(1,tl/1.5)*np.minimum(1,np.maximum(0,(b-a)/SR-tl)/1.5)
    for f in c:
        for det,side in [(-0.12,0),(0.12,1)]:
            v=(2*(((f*(1+det/100))*tl+rng.random())%1)-1)*env
            pad[a:b,side]+=v
        pad[a:b,:]+=(np.sin(2*np.pi*f/2*tl)*env*0.6)[:,None]
pad[:,0]=lp(pad[:,0],900); pad[:,1]=lp(pad[:,1],900)
# slow filter swell overall
sw=0.55+0.45*np.sin(2*np.pi*tt/32-1.2)
music+=pad*sw[:,None]*0.22
# drone
dr=np.sin(2*np.pi*73.42*tt)+0.5*np.sin(2*np.pi*36.71*tt)
music+= (dr*0.35)[:,None]
# taiko-ish drums: 90 BPM, pattern
bpm=90; beat=60/bpm
drum=np.zeros(N)
def hit(at,amp,f0=60,dec=7):
    a=int(at*SR); L=min(N-a,int(1.2*SR))
    if L<=0: return
    tl=np.arange(L)/SR
    v=np.sin(2*np.pi*np.cumsum(f0+80*np.exp(-tl*35))/SR)*np.exp(-tl*dec)
    v+=lp(rng.standard_normal(L),1200)*np.exp(-tl*28)*0.35
    drum[a:a+L]+=v*amp
k=0; tb=4.0
while tb<D-1:
    pos=k%8
    if pos in (0,3,6): hit(tb,1.0 if pos==0 else 0.6)
    if pos==7: hit(tb,0.35,f0=110,dec=14); hit(tb+beat/2,0.35,f0=110,dec=14)
    tb+=beat; k+=1
music+=np.tanh(drum*1.2)[:,None]*0.45
# ending swell + fade
fade=np.ones(N); fe=int((D-3)*SR); fade[fe:]=np.linspace(1,0,N-fe)
fade[:int(1.5*SR)]=np.linspace(0,1,int(1.5*SR))
music*=fade[:,None]
save("music.wav",music,st=True)
print("done")
