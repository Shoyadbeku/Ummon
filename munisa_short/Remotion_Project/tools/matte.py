"""Tez niqob (MODNet), portret kadrlar uchun: python3 matte.py <modnet.onnx> klip:kadr ..."""
import sys,subprocess,os,numpy as np,onnxruntime as ort
from scipy.ndimage import gaussian_filter1d,label
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/clips')
so=ort.SessionOptions();so.intra_op_num_threads=2;B=ort.InferenceSession(sys.argv[1],so)
for j in sys.argv[2:]:
    c,n=j.split(':');raw=subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{c}.mp4','-frames:v',n,'-vf','scale=512:896','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    F=np.frombuffer(raw,np.uint8).reshape(-1,896,512,3);M=[]
    for f in F:
        k=B.run(None,{B.get_inputs()[0].name:((f/127.5-1).transpose(2,0,1)[None]).astype(np.float32)})[0][0,0]
        L,q=label(k>.3);M.append(k*(L==1+np.argmax(np.bincount(L.ravel())[1:])) if q else k)
    M=np.clip((gaussian_filter1d(np.array(M),1,axis=0)-.2)/.65,0,1)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','512x896','-r','30','-i','-','-i',f'{D}/{c}.mp4','-filter_complex','[0]scale=1080:1920:flags=bicubic[a];[1][a]alphamerge=shortest=1,format=yuva420p','-frames:v',str(len(M)),'-c:v','libvpx','-b:v','8M','-crf','8','-deadline','realtime','-cpu-used','5','-auto-alt-ref','0',f'{D}/{c}_m.webm'],stdin=subprocess.PIPE)
    p.stdin.write((M*255).astype(np.uint8).tobytes());p.stdin.close();p.wait();print(c,len(M),flush=True)
