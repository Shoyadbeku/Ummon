import cv2,numpy as np,onnxruntime as ort
B='WORKDIR/'; O=B+'proj/public/i/'
so=ort.SessionOptions(); so.intra_op_num_threads=4
S=ort.InferenceSession(B+'mdl/u2h.onnx',so)
def matte(x):
    h,w=x.shape[:2]; z=cv2.resize(x,(320,320),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32); z/=z.max()
    z=((z-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    m=S.run(None,{S.get_inputs()[0].name:z})[0][0,0]; m=(m-m.min())/(m.max()-m.min())
    m=cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC); g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    r=max(6,w//110); m=cv2.ximgproc.guidedFilter(g,m.astype(np.float32),r,1e-4) if hasattr(cv2,'ximgproc') else m
    return np.clip((m-.35)/.45,0,1)
def up(x,H): 
    s=H/x.shape[0]; return cv2.resize(x,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4)
def L(n): return cv2.imread(B+f'st/{n}.png')
cr={'nabi':('nabi2',360,25,555,540),'nabifull':('nabi1',400,20,480,700),'otabek':('ota3',138,0,575,478),'tamara':('tam1',0,47,330,385),'tamara70':('tam2',152,0,545,395),
 'kid':('kid1',0,0,940,720),'ray24':('ray2',0,0,1920,1080),'rayblue':('ray4',0,0,1920,1080),'raysil':('ray3',0,0,1920,1080),'ray02':('ray6',160,0,960,720)}
for k,(f,x,y,w,h) in cr.items():
    im=L(f)[y:y+h,x:x+w]; im=cv2.fastNlMeansDenoisingColored(im,None,3,3,5,15) if h<600 else im
    H=1080; im=up(im,H); cv2.imwrite(O+k+'.jpg',im,[1,93])
    a=matte(im); cv2.imwrite(O+k+'_cut.png',np.dstack([im,(a*255).astype(np.uint8)]))
import os
T={'sensiz':('fP72TMf9Uz4',88,0,497,720),'baxtli':('_SO9OTXkxnE',0,107,480,268),'sevgilim':('lsi-oUMz5G8',280,0,720,720),'faqat':('JJLZ2vviozw',0,0,1280,720),'sogindim':('uBOB4ob_y90',0,10,1280,690),'doimo':('CzIfBfgXIZ4',0,72,1280,570),'izlama':('X-ijSYY7dYc',0,22,1280,660),'javob':('TWRXFi7uQhY',0,0,1280,720),'tomchi':('opE5I5iRmVU',0,0,1280,720),'mayli':('OzOUnUyFRQU',0,0,1280,720)}
for k,(f,x,y,w,h) in T.items():
    im=cv2.imread(B+f'th/{f}.jpg')
    if k=='baxtli': print(im.shape); w=min(w,im.shape[1])
    cv2.imwrite(O+'al_'+k+'.jpg',im[y:y+h,x:x+w],[1,93])
W=['sIGZgU5wqKw','WWa-aCc7oFc','KnN_069Morg','TWRXFi7uQhY','X-ijSYY7dYc','opE5I5iRmVU','WCZhVtBtsFI','4pFmmljjqoc','CzIfBfgXIZ4','iTorl2kg7nE','gMtd_nrmZdo','oBCoPAfXbJo','Ke2lsDQXu_E','uBOB4ob_y90','PqU6p2k-IQQ']
for k,f in enumerate(W):
    im=cv2.imread(B+f'th/{f}.jpg'); cv2.imwrite(O+f'w{k}.jpg',cv2.resize(im,(640,360),interpolation=cv2.INTER_AREA),[1,90])
