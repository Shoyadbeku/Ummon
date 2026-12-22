"""Original score, synthesized here (no third-party music): pads + felt-piano arpeggio + pulse; mood follows the chapters."""
import numpy as np, wave
SR=48000; DUR=450.0; n=int(SR*DUR); L=np.zeros(n,np.float32); R=np.zeros(n,np.float32); rng=np.random.default_rng(5)
# (start, end, tempo-bar seconds, chords, pad, piano, pulse)
Dm=[146.83,174.61,220.0];Bb=[116.54,146.83,174.61];F=[174.61,220.0,261.63];C=[130.81,164.81,196.0];Gm=[98.0,116.54,146.83];A=[110.0,138.59,164.81];Am=[110.0,130.81,164.81]
SEC=[(0,30.6,3.2,[Dm,Bb,Gm,A],.8,.5,.9),(30.6,80.3,4.0,[F,C,Dm,Bb],.7,.9,.15),(80.3,113,3.6,[Dm,C,Bb,F],.8,.7,.6),(113,137.9,4.2,[Gm,Dm,Bb,A],.8,.6,.2),
(137.9,212.2,4.4,[Dm,Gm,Dm,A],1.,.35,.45),(212.2,265.8,3.6,[Dm,Bb,F,C],.8,.6,.55),(265.8,293.1,3.2,[F,C,Bb,C],.8,.7,.8),(293.1,332.1,3.2,[Dm,Bb,Gm,A],.8,.5,.9),
(332.1,362.1,3.6,[Bb,C,Dm,F],.8,.7,.5),(362.1,384.2,4.8,[Dm,Bb,Gm,Am],.9,.6,0),(384.2,412.4,4.0,[F,C,Bb,F],.8,.9,.2),(412.4,438,4.4,[Bb,F,C,Dm],.8,.9,0),(438,450,4.0,[F,Bb,F],.9,.8,0)]
def add(s,t,pan):
    a=int(t*SR)
    if a>=n: return
    s=s[:n-a]; L[a:a+len(s)]+=s*(1-pan)*1.3; R[a:a+len(s)]+=s*pan*1.3
def pad(fr,d):
    m=int((d+2)*SR); t=np.arange(m,dtype=np.float32)/SR; e=np.minimum(1,t/1.6)*np.clip((d+2-t)/2,0,1)
    return sum(np.sin(2*np.pi*fr*k*(1+dt)*t+rng.uniform(0,6))*g for k,g in((1,1),(2,.28),(3,.1)) for dt in(-.0012,.0012))*e*.05
cache={}
def piano(fr):
    if fr not in cache:
        t=np.arange(int(2.6*SR),dtype=np.float32)/SR
        cache[fr]=sum(np.sin(2*np.pi*fr*k*t)*g*np.exp(-t*(1.5+k*.9)) for k,g in((1,1),(2,.4),(3,.16),(4,.07)))*np.minimum(1,t/.006)*.13
    return cache[fr]
t=np.arange(int(.5*SR),dtype=np.float32)/SR; thud=np.sin(2*np.pi*(48*t+3*(1-np.exp(-t*18))))*np.exp(-t*9)*.4
for a,b,bar,ch,p,pi,pu in SEC:
    x=a;i=0
    while x<b-.3:
        c=ch[i%len(ch)];d=min(bar,b-x)
        for j,f in enumerate(c): add(pad(f,d)*p,x,.3+.2*j)
        add(pad(c[0]/2,d)*p*1.3,x,.5)
        for k,j in enumerate([0,1,2,1,2,1,0,2]):
            tt=x+k*bar/8
            if tt<b and (pi>.4 or k%2==0): add(piano(c[j]*2)*pi*(1 if k%4==0 else .62),tt,.35+.3*(k%2))
        if pu:
            for k in range(4):
                if x+k*bar/4<b: add(thud*pu*(1 if k%2==0 else .55),x+k*bar/4,.5)
        x+=bar;i+=1
# simple echo for space
for dl,g in((.19,.28),(.37,.2),(.61,.12)):
    k=int(dl*SR); L[k:]+=g*R[:-k].copy(); R[k:]+=g*L[:-k].copy()
tt=np.arange(n)/SR; env=np.minimum(1,tt/1.2)*np.clip((DUR-tt)/4,0,1); L*=env;R*=env
pk=max(abs(L).max(),abs(R).max()); d=(np.stack([L,R],1)/pk*.8*32767).astype('<i2')
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(d.tobytes());w.close()
