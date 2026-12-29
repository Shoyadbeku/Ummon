import json,sys,subprocess,os
sys.path.insert(0,'WORKDIR')
from edl import *
import cv2,glob
B='WORKDIR/'
subprocess.run([B+'v/bin/python',B+'plan.py'],stdout=subprocess.DEVNULL,check=True)
info={}
for f in sorted(glob.glob(B+'cut/info_?.json')): info.update(json.load(open(f)))
sh=json.load(open(B+'shots.json'))
for s in sh:
    for j,c in enumerate(s['c']):
        k=f"{s['k']}_{j}"; i=info[k]; assert i['src']==c['s'],k
        p=B+f'proj/public/c/{k}.mp4'
        cap=cv2.VideoCapture(p); w,h=int(cap.get(3)),int(cap.get(4))
        c.update(key=k,m=i['mode'],w=w,h=h,fx=i['fx'],fy=i['fy'],id=C[c['s']][0],l=C[c['s']][1])
        if i['mode']=='film':
            cap.set(1,int(cap.get(7)*.4)); ok,x=cap.read()
            x=cv2.resize(x,(480,int(480*h/w))); H=x.shape[0]
            if H>270: y=(H-270)//3; x=x[y:y+270]
            x=cv2.GaussianBlur(cv2.resize(x,(480,270)),(0,0),16); cv2.imwrite(B+f'proj/public/c/{k}.jpg',(x*.55).astype('uint8'))
json.dump({'dur':446.352,'shots':sh,'sent':S},open(B+'proj/src/data/tl.json','w'),ensure_ascii=False)
