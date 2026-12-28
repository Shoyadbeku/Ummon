"""Kadrdan odamni kesib olish: python3 cutout.py <seg.onnx> <modnet.onnx> <nom=klip@soniya> ... → public/cut/<nom>.png"""
import sys,os,subprocess,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
from scipy.ndimage import label,binary_dilation
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');O=R+'/public/cut';os.makedirs(O,exist_ok=True)
A=ort.InferenceSession(sys.argv[1]);B=ort.InferenceSession(sys.argv[2])
for j in sys.argv[3:]:
    n,s=j.split('=');c,t=s.split('@')
    raw=subprocess.run(['ffmpeg','-v','error','-ss',t,'-i',f'{R}/public/clips/{c}.mp4','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    im=Image.fromarray(np.frombuffer(raw,np.uint8).reshape(1920,1080,3))
    x=np.asarray(im.resize((320,320),Image.LANCZOS),np.float32);x=x/max(1,x.max());x=((x-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
    m=A.run(None,{A.get_inputs()[0].name:x})[0][0,0];m=(m-m.min())/(m.max()-m.min()+1e-6)
    y=((np.asarray(im.resize((512,896),Image.LANCZOS),np.float32)/255-.5)/.5).transpose(2,0,1)[None].astype(np.float32)
    k=B.run(None,{B.get_inputs()[0].name:y})[0][0,0]
    m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((1080,1920),Image.BICUBIC),np.float32)/255
    k=np.asarray(Image.fromarray((np.clip(k,0,1)*255).astype(np.uint8)).resize((1080,1920),Image.BICUBIC),np.float32)/255
    wide=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(8)),np.float32)/255
    core=np.asarray(Image.fromarray(((m>.8)*255).astype(np.uint8)).filter(ImageFilter.MinFilter(41)).filter(ImageFilter.GaussianBlur(10)),np.float32)/255
    a=np.clip((np.maximum(k*wide,core)-.12)/.76,0,1)
    L,q=label(a>.4);a=a*(binary_dilation(L==1+np.argmax([ (L==i+1).sum() for i in range(q)]),iterations=4))
    a=np.asarray(Image.fromarray((a*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.1)))
    im.putalpha(Image.fromarray(a));im.save(f'{O}/{n}.png')
    al=im.getchannel('A');o=al.filter(ImageFilter.GaussianBlur(9)).point(lambda v:min(255,int(max(0,v-14)*9))).filter(ImageFilter.GaussianBlur(1))  # oq stiker hoshiyasi
    st=Image.new('RGBA',im.size,(255,246,230,0));st.putalpha(o);st.alpha_composite(im);st.save(f'{O}/{n}_s.png');print(n,round(float((a>128).mean()),2))
