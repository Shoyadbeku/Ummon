"""Yakuniy MP4 tekshiruvi (mustaqil qismlar parallel). python3 qc.py <film.mp4> <asl_ovoz.mp3>"""
import subprocess as P,sys,json,re,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
F,A=sys.argv[1:3]
def ff(*a):return P.run(['ffmpeg','-nostdin','-hide_banner',*a,'-f','null','-'],capture_output=True,text=True).stderr
def probe():return P.run(['ffprobe','-v','error','-show_entries','stream=codec_name,profile,level,width,height,r_frame_rate,nb_frames,pix_fmt,refs,sample_rate,channels,bit_rate,duration:format=duration,size,bit_rate','-of','json',F],capture_output=True,text=True).stdout
def vis():
    e=ff('-i',F,'-an','-vf','scale=480:-2,blackdetect=d=0.3:pix_th=0.06,freezedetect=n=-60dB:d=1.2');return [l.split('] ')[-1] for l in e.splitlines() if 'black_start' in l or 'freeze_' in l]+[l for l in e.splitlines() if 'rror' in l][:5]
def loud():return re.findall(r'(I|LRA|Peak):\s+(-?[\d.]+)',ff('-i',F,'-vn','-af','ebur128=peak=true')[-900:])
def pcm(p):return np.frombuffer(P.run(['ffmpeg','-v','error','-i',p,'-vn','-af','highpass=f=200,lowpass=f=3000','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
def sync():
    a,b=T(2).map(pcm,(A,F));o=[]
    for t in range(5,360,25):
        x=a[t*16000:(t+8)*16000];y=b[t*16000-1600:(t+8)*16000+1600]
        c=np.correlate(y,x,'valid') if 0 else np.fft.irfft(np.fft.rfft(y,2**18)*np.conj(np.fft.rfft(x,2**18)))[:3201];k=int(c.argmax());o.append((t,round((k-1600)/16,1),round(float(c[k]/np.linalg.norm(x)/np.linalg.norm(y[k:k+len(x)])),2)))
    return o
with T(4) as t:
    r={n:t.submit(f) for n,f in dict(probe=probe,vis=vis,loud=loud,sync=sync).items()}
    for n,q in r.items():print('##',n);print(q.result())
