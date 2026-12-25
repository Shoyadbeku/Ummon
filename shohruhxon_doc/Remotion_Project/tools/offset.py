import numpy as np,wave,glob
r=lambda p:np.frombuffer(wave.open(p).readframes(10**9),'<i2').astype(float)
v=r('qc_out/v8.wav')
for f in glob.glob('qc_out/m_*.wav'):
    m=r(f);o=[]
    for t in(5,100,200,300,400,465):
        a=v[t*8000:(t+5)*8000];b=m[(t-1)*8000:(t+6)*8000];n=len(a)+len(b)
        c=np.fft.irfft(np.fft.rfft(b,n)*np.conj(np.fft.rfft(a,n)),n)[:16000];o.append(float((c.argmax()-8000)/8))
    print(f,'voice offset ms',o)
