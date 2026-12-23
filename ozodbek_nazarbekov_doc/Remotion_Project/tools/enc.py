# splice re-rendered ranges into the 1500-frame parts frame-exactly, optionally burn captions, mux the mix. usage: enc.py subs|clean out.mp4
import sys,subprocess
mode,out=sys.argv[1:3];FIX={'e':(2655,2835),'a':(2835,2990),'d':(4950,5016),'b':(7020,7089),'c':(13254,13368)}
P=[]
for i in range(10):
    a,end=i*1500,min(14700,i*1500+1500)
    for k,(x,y) in FIX.items():
        if a<=x<end:P+=([(f'p{i}',a-i*1500,x-i*1500)] if x>a else [])+[(f'x{k}',180 if k=='a' else 0,y-x+(180 if k=='a' else 0))];a=y;assert y<=end
    P.append((f'p{i}',a-i*1500,end-i*1500))
assert sum(b-a for _,a,b in P)==14700
inp=[];f=''
for i,(p,a,b) in enumerate(P):inp+=['-i',f'out/{p}.mp4'];f+=f"[{i}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS[v{i}];"
f+=''.join(f'[v{i}]' for i in range(len(P)))+f"concat=n={len(P)}:v=1,format=yuv420p"+(',ass=pipeline/subs.ass' if mode=='subs' else '')+'[v]'
r=subprocess.run(['ffmpeg','-v','error','-y']+inp+['-i','pipeline/mix.wav','-filter_complex',f,'-map','[v]','-map',f'{len(P)}:a','-c:v','libx264','-preset','medium','-profile:v','high','-level','4.1','-crf','25','-maxrate','3M','-bufsize','6M','-g','60','-threads','2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','-t','490',out]);print(mode,'rc',r.returncode)
