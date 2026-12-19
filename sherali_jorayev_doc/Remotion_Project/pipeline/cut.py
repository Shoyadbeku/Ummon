import json, subprocess, os, concurrent.futures as cf
sb=json.load(open('proj/storyboard.json'))
jobs=[]
for s in sb['shots']:
    dur=s['t1']-s['t0']+0.6
    if s['kind']=='video': src, ss, crop = s['src'], s['ss'], s.get('crop')
    elif s['kind']=='graphic' and s.get('props',{}).get('bg'): src, ss, crop = s['props']['bg'], s['props'].get('bgss', 30.0), None
    else: continue
    out=f"remotion/public/clips/{s['id']}.mp4"
    vf=(f"crop={crop}," if crop else "")+"scale=-2:1080:flags=lanczos,fps=30,format=yuv420p"
    jobs.append(["ffmpeg","-v","error","-y","-ss",str(ss),"-i",f"dl/{src}.mp4","-t",f"{dur:.2f}","-an","-vf",vf,"-c:v","libx264","-preset","veryfast","-crf","18","-g","15",out])
def run(c): subprocess.run(c); return c[-1]
with cf.ThreadPoolExecutor(4) as ex:
    for o in ex.map(run, jobs): pass
print(len(jobs),"clips")
