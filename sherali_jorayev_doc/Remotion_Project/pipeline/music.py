# Original ambient documentary bed, synthesized (no third-party music).
import numpy as np, wave
SR=48000; DUR=548.0
n=int(SR*DUR); t=np.arange(n)/SR
rng=np.random.default_rng(3)
# D minor-ish progression (Dm - Bb - F - C - Gm - Dm - A - Dm), 8.0 s per chord
roots=[146.83,116.54,174.61,130.81,98.00,146.83,110.00,146.83]
quals=[[0,3,7],[0,4,7],[0,4,7],[0,4,7],[0,3,7],[0,3,7],[0,4,7],[0,3,7]]
L=np.zeros(n,np.float32); R=np.zeros(n,np.float32)
seg=8.0
for k in range(int(DUR/seg)+1):
    a=int(k*seg*SR); b=min(n,int((k+1)*seg*SR+SR*2.5))
    if a>=n: break
    tt=np.arange(b-a)/SR
    env=np.minimum(1,tt/2.5)*np.minimum(1,np.maximum(0,(seg+2.5-tt)/2.5))
    r=roots[k%8]; q=quals[k%8]
    for j,iv in enumerate(q+[12]):
        f=r*2**(iv/12)
        for det,pan in ((-0.12,0.25),(0.12,0.75)):
            ph=rng.uniform(0,6.28)
            s=(np.sin(2*np.pi*(f+det)*tt+ph)+0.25*np.sin(2*np.pi*2*(f+det)*tt+ph))*env*0.06/(1+j*0.3)
            L[a:b]+=s*(1-pan); R[a:b]+=s*pan
    # sub bass
    s=np.sin(2*np.pi*(r/2)*tt)*env*0.07; L[a:b]+=s; R[a:b]+=s
# slow tremolo + soft noise air
mod=0.85+0.15*np.sin(2*np.pi*0.07*t)
air=np.convolve(rng.standard_normal(n),np.ones(400)/400,'same').astype(np.float32)*0.05
L=L*mod+air; R=R*mod+np.roll(air,2400)
# fade in/out
fi=np.minimum(1,t/4); fo=np.minimum(1,np.maximum(0,(DUR-t)/6))
L*=fi*fo; R*=fi*fo
pk=max(abs(L).max(),abs(R).max()); L/=pk/0.7; R/=pk/0.7
d=(np.stack([L,R],1)*32767).astype('<i2')
with wave.open('music_bed.wav','wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
print('ok')
