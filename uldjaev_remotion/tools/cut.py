"""Cut, crop to 9:16 and grade every clip in clips.json. usage: cut.py MEDIA_DIR [names...]
entry: [source, start, length(out), speed, crop centre x, crop zoom, grade]"""
import json,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
here=os.path.dirname(os.path.abspath(__file__)); media=sys.argv[1]; names=sys.argv[2:]
C=json.load(open(here+"/clips.json"))
G={"none":"null",
"cold":"eq=saturation=0.62:contrast=1.10:brightness=-0.03,colorbalance=rs=-.07:bs=.09:rm=-.05:bm=.06:rh=-.02:bh=.03",
"metro":"eq=saturation=0.75:contrast=1.08:brightness=0.05:gamma=1.15,colorbalance=rs=-.08:bs=.08:rm=-.05:bm=.05",
"cctv":"eq=saturation=0.25:contrast=1.2:brightness=-0.03,colorbalance=rm=-.08:gm=.0:bm=.08",
"cctvblur":"gblur=sigma=15,eq=saturation=0.1:contrast=1.2:brightness=-0.12,colorbalance=rm=-.06:bm=.08",
"night":"eq=saturation=0.7:contrast=1.15:brightness=-0.05,colorbalance=rs=-.04:bs=.08:rh=.08:bh=-.06",
"warm":"eq=saturation=1.08:contrast=1.07,colorbalance=rs=.02:bs=-.02:rh=.04:bh=-.04"}
def one(n):
    src,ss,d,sp,cx,z,g,*cy=C[n]; f=f"{media}/{src}.mp4"
    w,h=map(int,subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-show_entries","stream=width,height","-of","csv=p=0",f],text=True).strip().strip(",").split(",")[:2])
    ch=h*z; cw=min(w,ch*9/16); ch=cw*16/9 if cw*16/9<=h else h
    x=max(0,min(w-cw,cx*w-cw/2)); y=(h-ch)*(cy[0] if cy else .5)
    vf=f"crop={int(cw)//2*2}:{int(ch)//2*2}:{int(x)}:{int(y)},scale=1080:1920:flags=lanczos,setsar=1,setpts=(PTS-STARTPTS)/{sp},fps=30,{G[g]},unsharp=5:5:0.6,format=yuv420p"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(ss),"-t",str(d*sp+.4),"-i",f,"-an","-vf",vf,"-t",str(d),"-c:v","libx264","-preset","veryfast","-crf","16","-g","15","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"{here}/../public/clips/{n}.mp4"],check=True); return n
with ThreadPoolExecutor(3) as ex: print(*ex.map(one,names or C))
