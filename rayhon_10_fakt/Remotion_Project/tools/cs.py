import json,glob,subprocess,numpy as np,cv2,sys
B='WORKDIR/'
info={}
for f in sorted(glob.glob(B+'cut/info_?.json'))+[]: info.update(json.load(open(f)))
json.dump(info,open(B+'cut/info.json','w'))
sh=json.load(open(B+'shots.json'))
keys=[(s,f"{s['k']}_{j}") for s in sh for j in range(len(s['c']))]
only=sys.argv[1].split(',') if len(sys.argv)>1 else None
if only: keys=[k for k in keys if k[1] in only]
per=42 
for p in range(0,len(keys),per):
    rows=[]
    im=np.zeros((14*150,3*640,3),np.uint8)
    for n,(s,k) in enumerate(keys[p:p+per]):
        cap=cv2.VideoCapture(B+f'proj/public/c/{k}.mp4'); d=s['d']
        for q,t in enumerate((.05,d/2,d-.1)):
            cap.set(0,t*1000); ok,x=cap.read()
            if not ok: continue
            h=118; w=min(212,int(x.shape[1]*h/x.shape[0])); x=cv2.resize(x,(w,h))
            y0=(n//3)*150; x0=(n%3)*640+q*212
            im[y0+22:y0+22+h,x0:x0+w]=x
        i=info[k]; cv2.putText(im,f"{k} {i['src']} {s['spec'].encode('ascii','ignore').decode()} d{d} {i['mode'][0]} nf{i['nf']} cut{[c for c in i['cuts'] if c<d]}",((n%3)*640+2,(n//3)*150+16),0,.45,(0,255,255),1)
    cv2.imwrite(B+f'sh/cuts{p//per}.jpg',im)
