"""Render tezligi: kichik oynali kliplarni 640x360 ga, fon uchun oldindan xiralashtirilgan nusxa (<id>_b.mp4)"""
import json,os,subprocess as s
from concurrent.futures import ThreadPoolExecutor
P=os.path.dirname(os.path.abspath(__file__))+'/../public/clips/';D=json.load(open(P+'../../src/data/shots.json'))['shots'];J=[]
E=['-c:v','libx264','-preset','ultrafast','-g','15','-an']
for q in D:
    ids=[f"{q['id']}_{i}" for i in range(len(q['c']))]
    if q['kind'] in('wall','ytgone','ten','quiz'):J+=[(i,'s') for i in ids]
    if q['kind'] in('song','photo','mon','nominee','subscribe'):J.append((ids[0],'b'))
    if q['kind']=='title':J.append((ids[1],'b'))
def g(a):
    i,m=a;f=P+i+'.mp4'
    if m=='b':s.run(['ffmpeg','-v','error','-y','-i',f,'-vf','scale=480:270,gblur=sigma=7,eq=saturation=1.2',*E,'-crf','14',P+i+'_b.mp4'],check=True)
    else:
        w=int(s.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width','-of','csv=p=0',f],text=True).strip().strip(','))
        if w>800:s.run(['ffmpeg','-v','error','-y','-i',f,'-vf','scale=720:404:flags=lanczos',*E,'-crf','12',P+i+'.t.mp4'],check=True);os.replace(P+i+'.t.mp4',f)
with ThreadPoolExecutor(4) as p:list(p.map(g,J))
s.run(['ffmpeg','-v','error','-y','-ss','0.9','-i',P+'h5_0.mp4','-frames:v','1','-q:v','2',P+'../cut/h5.jpg'],check=True);print(len(J))
