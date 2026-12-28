import cv2,json,sys,numpy as np,mediapipe as mp
from multiprocessing import Pool
import os;S=os.environ.get('ROOT','..');from mediapipe.tasks.python import vision,BaseOptions
def rd(i):
    c=cv2.VideoCapture(f'{S}/remo/public/s/{i}.mp4')
    while 1:
        ok,f=c.read()
        if not ok:return
        yield cv2.cvtColor(f,cv2.COLOR_BGR2RGB)
def pose(i):
    m=vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path='pose_landmarker_heavy.task'),running_mode=vision.RunningMode.VIDEO,min_pose_detection_confidence=.3,min_tracking_confidence=.3));R=[]
    for n,f in enumerate(rd(i)):
        r=m.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.resize(f,(720,1280)).copy()),n*33).pose_landmarks
        R.append([[round(r[0][k].x*1080),round(r[0][k].y*1920),round(r[0][k].visibility,2)] for k in(0,11,12,15,16,23,24)] if r else None)
    return i,R
def face(i):
    m=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face_landmarker.task'),running_mode=vision.RunningMode.VIDEO,min_face_detection_confidence=.3));R=[]
    for n,f in enumerate(rd(i)):
        r=m.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=f.copy()),n*33).face_landmarks
        if r:
            L=r[0];p=lambda *k:[round(np.mean([L[q].x for q in k])*1080),round(np.mean([L[q].y for q in k])*1920)]
            R.append([p(33,133,159,145),p(362,263,386,374),p(1),[round(min(q.x for q in L)*1080),round(min(q.y for q in L)*1920),round(max(q.x for q in L)*1080),round(max(q.y for q in L)*1920)]])
        else:R.append(None)
    return i,R
def go(a):return (pose if a[0]=='p' else face)(a[1])
if __name__=='__main__':
    J=[('p',i) for i in 'h1 d1 d2 d3 d4 r1 r2 b1 b2 b4 24 30'.split()]+[('f',i) for i in '35 36 40 42 43 32 33 34'.split()]
    with Pool(4) as p:D=dict(p.imap_unordered(go,J))
    json.dump(D,open(f'{S}/remo/src/track.json','w'),separators=(',',':'))
    for k,v in D.items():print(k,len(v),'found',sum(x is not None for x in v),v[len(v)//2])
