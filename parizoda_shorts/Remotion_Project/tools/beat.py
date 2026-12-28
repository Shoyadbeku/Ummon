import numpy as np,subprocess
from scipy.signal import stft
y=np.frombuffer(subprocess.run('ffmpeg -v error -i mus/551.mp3 -ac 1 -ar 22050 -f f32le -'.split(),stdout=subprocess.PIPE).stdout,np.float32)
f,t,Z=stft(y,22050,nperseg=1024,noverlap=1024-220);o=np.maximum(0,np.diff(np.log1p(50*abs(Z)),axis=1)).sum(0);t=t[1:];dt=t[1]-t[0];o-=np.convolve(o,np.ones(100)/100,'same');o=np.maximum(o,0)
best=[]
for bpm in np.arange(60,180,.1):
    p=60/bpm/dt;n=np.arange(0,int(len(o)/p)-1)
    for ph in np.arange(0,p,2):best.append((o[(ph+n*p).astype(int)].mean(),bpm,ph*dt))
best.sort(reverse=True);print(best[:6],'avg',o.mean())
s,bpm,ph=max(b for b in best if 100<=b[1]<=160);np.save('bt.npy',np.arange(ph,t[-1],60/bpm));print(bpm,ph)
