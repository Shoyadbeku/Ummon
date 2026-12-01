import subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0,'tools'); from gfx import draw, W, H
from edit import FPS, TOTAL
N=round(TOTAL*FPS)
OUT=sys.argv[1] if len(sys.argv)>1 else 'final_4k.mp4'
SCALE='3840:2160' if '4k' in OUT else '1920:1080'
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i','base.mp4','-f','rawvideo','-pix_fmt','rgba','-'],stdout=subprocess.PIPE)
afilt=("[2:a]volume=0.32[m];[m][1:a]sidechaincompress=threshold=0.02:ratio=8:attack=25:release=450:makeup=1[md];"
       "[1:a][md][3:a]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-i','audio/voice_clean.wav','-i','audio/music.wav','-i','audio/sfx.wav','-filter_complex',
    f"[0:v]scale={SCALE}:flags=lanczos,unsharp=5:5:0.4,format=yuv420p[v];"+afilt,
    '-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','17','-profile:v','high','-tune','film',
    '-g','50','-bf','2','-c:a','aac','-b:a','320k','-ac','2','-t',f'{TOTAL:.3f}','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
t0=time.time(); fb=W*H*4
for i in range(N):
    raw=dec.stdout.read(fb)
    if len(raw)<fb: print('short base at',i); raw=b'\0'*fb
    fr=Image.frombuffer('RGBA',(W,H),raw,'raw','RGBA',0,1).copy()
    fr.alpha_composite(draw(i/FPS))
    enc.stdin.write(fr.tobytes())
    if i%250==0: print(f'{i}/{N} {time.time()-t0:.0f}s',flush=True)
enc.stdin.close(); enc.wait(); dec.terminate()
print('DONE',OUT,time.time()-t0)
