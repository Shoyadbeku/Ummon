"""Re-render only corrected shots and splice them into the chunked render, then encode both masters."""
import json,math,os,subprocess as sp
T=json.load(open('proj/src/data/timeline.json'))['scenes'];fr=lambda s:math.floor(s*30+.5);TOT=12630
want=[97.66,208.6,229.58,265.4,294.0,297.6,354.45,404.0]
P=[(fr(s['s']),fr(s['e'])) for s in T if s['s'] in want];assert len(P)==len(want)
for a,b in P:
    f=f'out/p_{a:05}.mp4'
    if not os.path.exists(f): sp.run(['npx','remotion','render','../bundle','Documentary','../'+f,f'--frames={a}-{b-1}','--muted','--concurrency=4','--crf=14','--jpeg-quality=95','--browser-executable='+os.environ['CHR'],'--log=error'],cwd='proj',check=True)
    print(f,flush=True)
seg=[('out/a.mp4',0,0,71)]   # file, file_start, from, to
c=71
def base(a,b):
    while a<b:
        k=a//1500*1500;e=min(b,k+1500);seg.append((f'out/v_{k:05}.mp4',k,a,e));a=e
for a,b in P: base(c,a);seg.append((f'out/p_{a:05}.mp4',a,a,b));c=b
base(c,TOT);assert sum(e-s for _,_,s,e in seg)==TOT
inp=[];g='';
for i,(f,o,a,b) in enumerate(seg): inp+=['-i',f];g+=f'[{i}:v]trim=start_frame={a-o}:end_frame={b-o},setpts=PTS-STARTPTS[x{i}];'
n=len(seg);g+=''.join(f'[x{i}]' for i in range(n))+f'concat=n={n}:v=1,scale=out_color_matrix=bt709:out_range=tv,noise=alls=4:allf=t,format=yuv420p,split[p][q];[q]ass=captions.ass[s]'
A='-c:a aac -b:a 320k -ar 48000 -movflags +faststart -color_primaries bt709 -color_trc bt709 -colorspace bt709 -r 30'.split();V='-c:v libx264 -preset veryfast -profile:v high'.split()
sp.run(['ffmpeg','-v','error','-y',*inp,'-i','proj/public/audio/mix.wav','-filter_complex',g,'-map','[s]','-map',f'{n}:a',*V,'-crf','19','-maxrate','9M','-bufsize','18M',*A,'out/f/Final_YouTube_Video_16x9.mp4','-map','[p]','-map',f'{n}:a',*V,'-crf','22','-maxrate','6M','-bufsize','12M',*A,'out/f/Final_YouTube_Video_16x9_subtitrsiz.mp4'],check=True)
print('FINALDONE')
