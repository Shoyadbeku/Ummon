"""Kadrdan odamni kesib olish (MODNet): cutout.py <modnet.onnx> nom=klip@soniya ... -> public/cut/nom.png"""
import sys,os,subprocess,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
from scipy.ndimage import label,binary_dilation
R=os.path.dirname(os.path.abspath(__file__))+'/..';os.makedirs(R+'/public/cut',exist_ok=True);B=ort.InferenceSession(sys.argv[1])
for j in sys.argv[2:]:
    n,q=j.split('=');c,t=q.split('@')
    raw=subprocess.run(['ffmpeg','-v','error','-ss',t,'-i',f'{R}/public/clips/{c}.mp4','-frames:v','1','-vf','scale=1920:1080','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    im=Image.fromarray(np.frombuffer(raw,np.uint8).reshape(1080,1920,3))
    y=((np.asarray(im.resize((896,512),Image.LANCZOS),np.float32)/255-.5)/.5).transpose(2,0,1)[None].astype(np.float32)
    k=B.run(None,{B.get_inputs()[0].name:y})[0][0,0]
    a=np.asarray(Image.fromarray((np.clip(k,0,1)*255).astype(np.uint8)).resize((1920,1080),Image.BICUBIC),np.float32)/255
    a=np.clip((a-.1)/.8,0,1);L,m=label(a>.4);a=a*binary_dilation(L==1+np.argmax([(L==i+1).sum() for i in range(m)]),iterations=4)
    im.putalpha(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1)));im.save(f'{R}/public/cut/{n}.png');print(n,round(float((a>.5).mean()),2))
