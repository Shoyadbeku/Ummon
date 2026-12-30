"""Kadrdan odamni kesib olish (BiRefNet): python3 cutout.py <dl> <biref.onnx> nom=video@soniya[:x,y,w,h] ... → public/cut/<nom>.png (kontur bo'yicha qirqilgan)"""
import sys,os,subprocess,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
from scipy.ndimage import label
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/cut');dl=sys.argv[1]
so=ort.SessionOptions();so.intra_op_num_threads=2
A=ort.InferenceSession(sys.argv[2],so)
for j in sys.argv[3:]:
    n,s=j.split('=');v,t=s.rsplit('@',1);cr=None
    if ':' in t:t,cr=t.split(':')
    f=f'{dl}/{v}.mp4';vf=(f"crop={':'.join([cr.split(',')[k] for k in(2,3,0,1)])}," if cr else '')+'scale=-2:1500:flags=lanczos,unsharp=5:5:.5'
    raw=subprocess.run(['ffmpeg','-v','error','-ss',t,'-i',f,'-frames:v','1','-vf',vf,'-f','image2pipe','-c:v','png','-'],capture_output=True).stdout
    import io;im=Image.open(io.BytesIO(raw)).convert('RGB')
    x=(np.asarray(im.resize((1024,1024),Image.LANCZOS),np.float32)/255-[.485,.456,.406])/[.229,.224,.225]
    m=A.run(None,{A.get_inputs()[0].name:x.astype(np.float32).transpose(2,0,1)[None]})[-1][0,0]
    if m.min()<-.01 or m.max()>1.01:m=1/(1+np.exp(-m))
    a=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize(im.size,Image.BICUBIC),np.float32)/255
    L,q=label(a>.35);k=1+np.argmax([(L==i+1).sum() for i in range(q)]);near=np.asarray(Image.fromarray(((L==k)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)))>0
    a=np.clip((a*near-.15)/.75,0,1);im.putalpha(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)));im=im.crop(im.getchannel('A').point(lambda z:255*(z>20)).getbbox())
    im.save(f'{O}/{n}.png');print(n,im.size,flush=True)
