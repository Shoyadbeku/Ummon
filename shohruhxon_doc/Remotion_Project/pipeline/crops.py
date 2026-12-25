"""Finds the picture area of every source (black bars, 4:3 frames) and the largest 16:9 window in it -> crop.json. Manual entries avoid burned-in logos."""
import re,subprocess,json,os,statistics as st
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s=open('storyboard.py').read();K=dict(re.findall(r"([A-Z0-9]{3})='([\w-]{11})'",s));T=re.search(r'T="""(.*?)"""',s,re.S)[1]
MAN={'SMS':'298:166:44:57','YAR':None,'YGT':None,'TXC':None,'MUH':None,'FHV':None}
def one(k):
    f=f'../../dl/{K[k]}.mp4'
    if not os.path.exists(f):return k,'missing'
    if k in MAN:return k,MAN[k]
    w,h=map(int,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip(',\n').split(',')[:2])
    B=[]
    for t in [float(x) for x in re.findall(rf'\b{k} ([\d.]+)',T)][:7]:
        o=subprocess.run(['ffmpeg','-hide_banner','-threads','1','-ss',str(t),'-i',f,'-t','2','-an','-vf','cropdetect=limit=26:round=2:reset=0','-f','null','-'],capture_output=True,text=True).stderr
        m=re.findall(r'x1:(\d+) x2:(\d+) y1:(\d+) y2:(\d+)',o)
        if m:B.append(list(map(int,m[-1])))
    x1,x2,y1,y2=min(b[0] for b in B),max(b[1] for b in B),st.median_low([b[2] for b in B]),st.median_high([b[3] for b in B])
    p=max(2,h//180);x1+=p*(x1>4);x2-=p*(x2<w-5);y1+=p*(y1>4);y2-=p*(y2<h-5)
    cw,ch=x2-x1+1,y2-y1+1;W2,H2=(ch*16/9,ch) if cw>ch*16/9 else (cw,cw*9/16)
    W2,H2=int(W2)//2*2,int(H2)//2*2;return k,f'{W2}:{H2}:{int(x1+(cw-W2)/2)//2*2}:{int(y1+(ch-H2)/2)//2*2}'
used={k:v for k,v in K.items() if re.search(rf'\b{k} [\d.]+',T)}
with ThreadPoolExecutor(4) as e:R=dict(e.map(one,used))
miss=[k for k in R if R[k]=='missing'];json.dump({k:v for k,v in R.items() if v!='missing'},open('crop.json','w'),indent=0);print(R,'missing',miss)
