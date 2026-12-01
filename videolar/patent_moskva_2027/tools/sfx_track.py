import numpy as np, wave, sys
sys.path.insert(0,'tools'); from edit import SFX, TOTAL
SR=48000
def load(n):
    w=wave.open(f'audio/{n}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32767
out=np.zeros(int(SR*TOTAL)+SR)
for t,n,g in SFX:
    x=load(n); s=int(t*SR); e=min(len(out),s+len(x)); out[s:e]+=x[:e-s]*g
out=np.clip(out[:int(SR*TOTAL)],-1,1)
w=wave.open('audio/sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print('sfx ok')
