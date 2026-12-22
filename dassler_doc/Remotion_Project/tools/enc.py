# splice re-rendered ranges into the 1500-frame parts frame-exactly, burn subtitles if asked, mux the mix
import sys,subprocess
mode,out=sys.argv[1:3]
P=[(0,0,100),('a',0,91),(0,191,1500),(1,0,810),('b',0,71),(1,881,1500),(2,0,1500),(3,0,1500),(4,0,1500),(5,0,1500),(6,0,1500),(7,0,150),('c',0,81),(7,231,1500),(8,0,1500)]
if mode=='test': P=P[:3]; P[2]=(0,191,240)
assert mode=='test' or sum(b-a for _,a,b in P)==13500
inp=[];f=''
for i,(p,a,b) in enumerate(P):
    inp+=['-i',f"out/{'x' if isinstance(p,str) else 'p'}{p}.mp4"]; f+=f"[{i}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}];"
f+=''.join(f'[v{i}]' for i in range(len(P)))+f"concat=n={len(P)}:v=1,format=yuv420p"+(',ass=pl/subs.ass' if mode!='clean' else '')+'[v]'
D='8' if mode=='test' else '450'
r=subprocess.run(['ffmpeg','-v','error','-y']+inp+['-i','pl/mix.wav','-filter_complex',f,'-map','[v]','-map',f'{len(P)}:a','-c:v','libx264','-preset','medium','-crf','25','-maxrate','3M','-bufsize','6M','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',D,out]);print(mode,'rc',r.returncode)
