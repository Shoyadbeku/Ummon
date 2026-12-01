import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'tools'); from edit import *
os.makedirs('segs',exist_ok=True)
def job(s):
    f0=round(s['start']*FPS); f1=round(s['end']*FPS); n=f1-f0; D=n/FPS
    sp=s.get('speed',1.0); out=f"segs/{s['i']:03d}.mp4"
    if os.path.exists(out) and '--force' not in sys.argv: return out
    vf=[]
    c=CROP.get(s['clip'])
    if c: vf.append(f"crop=iw*{c[2]}:ih*{c[2]}:iw*{c[0]}:ih*{c[1]}")
    vf+= ["scale=2112:1188:force_original_aspect_ratio=increase:flags=lanczos","crop=2112:1188",
          f"setpts=(PTS-STARTPTS)/{sp}", f"fps={FPS}"]
    xe = f"(iw-ow)*(t/{D:.3f})" if s['i']%2==0 else f"(iw-ow)*(1-t/{D:.3f})"
    ye = f"(ih-oh)*(0.5+0.4*(t/{D:.3f}-0.5))"
    vf.append(f"crop=1920:1080:x='{xe}':y='{ye}'")
    vf.append("eq=contrast=1.06:saturation=1.10:brightness=-0.01,colorbalance=rs=-0.03:bs=0.04:rh=0.03:bh=-0.02")
    if s.get('blur'): vf.append("gblur=sigma=28,eq=brightness=-0.16:saturation=0.75")
    if s.get('dim'): vf.append("eq=brightness=-0.06")
    vf.append("vignette=PI/5,format=yuv420p")
    cmd=['ffmpeg','-loglevel','error','-y','-ss',f"{s['src']:.2f}",'-t',f"{D*sp+1:.2f}",'-i',f"clips/{s['clip']}.mp4",
         '-an','-vf',','.join(vf),'-frames:v',str(n),'-c:v','libx264','-preset','veryfast','-crf','14','-r',str(FPS),out]
    r=subprocess.run(cmd,capture_output=True,text=True)
    got=int(subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v','-show_entries','stream=nb_read_frames','-of','csv=p=0',out]).strip() or 0)
    print(s['i'],s['clip'],n,got,r.stderr[-200:],flush=True)
    return out
sh=shots()
with ThreadPoolExecutor(3) as ex: outs=list(ex.map(job,sh))
open('segs/list.txt','w').write(''.join(f"file '{os.path.basename(o)}'\n" for o in outs))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','segs/list.txt','-c','copy','base.mp4'])
print(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','base.mp4']))
