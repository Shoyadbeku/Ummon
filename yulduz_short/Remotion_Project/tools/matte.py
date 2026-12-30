"""Klip uchun odam niqobi (matn bosh ortida turishi uchun): python3 matte.py <u2h.onnx> <modnet.onnx> klip:kadr ..."""
import sys,subprocess,os,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter1d
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/clips')
so=ort.SessionOptions();so.intra_op_num_threads=2
A=ort.InferenceSession(sys.argv[1],so);B=ort.InferenceSession(sys.argv[2],so)
for j in sys.argv[3:]:
    c,n=j.split(':');raw=subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{c}.mp4','-frames:v',n,'-vf','scale=512:896','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    F=np.frombuffer(raw,np.uint8).reshape(-1,896,512,3);M=[]
    for f in F:
        im=Image.fromarray(f);x=np.asarray(im.resize((320,320),Image.LANCZOS),np.float32);x=((x/x.max()-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
        m=A.run(None,{A.get_inputs()[0].name:x})[0][0,0];m=(m-m.min())/(np.ptp(m)+1e-6);m=Image.fromarray((m*255).astype(np.uint8)).resize((512,896),Image.BICUBIC)
        k=B.run(None,{B.get_inputs()[0].name:((f/127.5-1).transpose(2,0,1)[None]).astype(np.float32)})[0][0,0]
        wide=np.asarray(m.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(4)),np.float32)/255;core=np.asarray(m.filter(ImageFilter.MinFilter(15)),np.float32)/255
        M.append(np.maximum(k*wide,np.clip(core*1.3-.3,0,1)))
    M=np.clip((gaussian_filter1d(np.array(M),1,axis=0)-.2)/.65,0,1)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','512x896','-r','30','-i','-','-i',f'{D}/{c}.mp4','-filter_complex','[0]scale=1080:1920:flags=bicubic[a];[1][a]alphamerge=shortest=1,format=yuva420p','-frames:v',str(len(M)),'-c:v','libvpx','-b:v','8M','-crf','8','-deadline','realtime','-cpu-used','5','-auto-alt-ref','0',f'{D}/{c}_m.webm'],stdin=subprocess.PIPE)
    p.stdin.write((M*255).astype(np.uint8).tobytes());p.stdin.close();p.wait();print(c,len(M),flush=True)
