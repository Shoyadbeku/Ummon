import json,subprocess,os,concurrent.futures as cf,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));sb=json.load(open('../src/storyboard.json'));O='../public/clips';os.makedirs(O,exist_ok=True)
only=set(sys.argv[1:]);jobs=[]
for s in sb['shots']+sb['extra']:
    if s['kind']=='video':a=s['src']
    elif s.get('bg'):a=s['bg']
    else:continue
    if only and s['id'] not in only:continue
    if not only and os.path.exists(f"{O}/{s['id']}.mp4"):continue
    i=sb['sources'][a][0];src=f"../../dl/{i}.mp4"
    pre=(f"crop={s['crop']}," if s.get('crop') else '')+"setsar=1,fps=30"+(",hue=s=0" if s.get('bw') else '')+",eq=contrast=1.05:saturation=1.05,unsharp=5:5:0.5"
    cov="scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080"
    if s.get('bg'): vf=f"{pre},scale=960:540:force_original_aspect_ratio=increase,crop=960:540,gblur=1.6,scale=1920:1080"
    elif s['fit']=='blur': vf=f"{pre},split[a][b];[a]scale=480:270:force_original_aspect_ratio=increase,crop=480:270,gblur=12,eq=brightness=-0.16,scale=1920:1080[x];[b]scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos[y];[x][y]overlay=(W-w)/2:(H-h)/2"
    else: vf=f"{pre},{cov}"
    jobs.append(["ffmpeg","-v","error","-y","-ss",str(s['ss']),"-i",src,"-t",f"{s['t1']-s['t0']+.5:.2f}","-an","-filter_complex",vf+",format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","17","-g","15","-threads","2",f"{O}/{s['id']}.mp4"])
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(subprocess.run,jobs))
print(len(jobs),"clips")
