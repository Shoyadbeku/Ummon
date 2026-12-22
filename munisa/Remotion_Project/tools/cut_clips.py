"""Cut tools/clips.json segments to public/clips/<shotId>.mp4: 1920x1080, 30 fps, silent, burned-in bars removed, aspect never stretched.
Portrait sources get a blurred copy of themselves behind. Usage: python3 tools/cut_clips.py <research_dir> [shotId ...]"""
import json,sys,pathlib,subprocess,re
from concurrent.futures import ThreadPoolExecutor
D=pathlib.Path(sys.argv[1]);only=sys.argv[2:];R=pathlib.Path(__file__).resolve().parents[1];C=json.load(open(R/'tools/clips.json'));CH=json.load(open(R/'tools/sources.json'))
O=R/'public/clips';O.mkdir(parents=True,exist_ok=True)
def bars(f,t,d):
    r=subprocess.run(['ffmpeg','-ss',str(t),'-t',str(d),'-i',str(f),'-an','-vf','cropdetect=26:2:0','-f','null','-'],capture_output=True,text=True).stderr
    m=re.findall(r'crop=(\d+):(\d+):(\d+):(\d+)',r);return tuple(map(int,m[-1])) if m else None
def one(k):
    c=C[k];f=D/'yt'/f"{CH[c['alias']][0]}.mp4";out=O/f'{k}.mp4';sig=O/f'{k}.sig';s=json.dumps(c,sort_keys=True)
    if out.exists() and sig.exists() and sig.read_text()==s:return
    w,h=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',str(f)],text=True).strip().strip(',').split(',')[:2])
    b=bars(f,c['in'],c['dur']) or (w,h,0,0)
    if b[0]*b[1]<w*h*.2:b=(w,h,0,0)                         # dark scene, not bars
    if c.get('crop'):l,t,r,q=c['crop'];b=(int((r-l)*w)//2*2,int((q-t)*h)//2*2,int(l*w),int(t*h))
    slow=max(1,c['need']/c['dur']);pre=f"crop={b[0]}:{b[1]}:{b[2]}:{b[3]},setpts={slow:.4f}*(PTS-STARTPTS),"+('minterpolate=fps=30:mi_mode=blend' if slow>1.25 else 'fps=30')
    if b[0]/b[1]>=1.25:
        y=c.get('fy',.35);x=c.get('fx',.5);vf=f"{pre},scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080:(iw-1920)*{x}:(ih-1080)*{y},setsar=1"
    else: vf=f"{pre},split[a][b];[a]scale=480:270:force_original_aspect_ratio=increase,crop=480:270,gblur=12,eq=brightness=-0.18,scale=1920:1080[bg];[b]scale=1800:1020:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2+{c.get('dx',0)}:(H-h)/2,setsar=1"
    subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-ss',str(c['in']),'-t',str(c['dur']),'-i',str(f),'-an','-filter_complex',vf,'-c:v','libx264','-preset','veryfast','-crf','17','-g','15','-pix_fmt','yuv420p',str(out)],check=True);sig.write_text(s)
ks=[k for k in C if (not only or k in only) and (D/'yt'/f"{CH[C[k]['alias']][0]}.mp4").exists()]
with ThreadPoolExecutor(4) as e:list(e.map(one,ks))
print('cut',len(ks))
