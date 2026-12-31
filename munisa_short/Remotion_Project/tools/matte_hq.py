"""Aniqroq (sekin) niqob, hook uchun: python3 matte_hq.py <biref.onnx> klip kadr — har 2-kadr hisoblanadi, oradagisi interpolyatsiya"""
import sys,subprocess,os,numpy as np,onnxruntime as ort
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/clips');so=ort.SessionOptions();so.enable_cpu_mem_arena=False;so.enable_mem_pattern=False;so.intra_op_num_threads=3;A=ort.InferenceSession(sys.argv[1],so);c=sys.argv[2];n=int(sys.argv[3])
raw=subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{c}.mp4','-frames:v',str(n),'-vf','scale=1024:1024','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
F=np.frombuffer(raw,np.uint8).reshape(-1,1024,1024,3);K={}
for i in sorted(set(list(range(0,len(F),2))+[len(F)-1])):
    m=A.run(None,{A.get_inputs()[0].name:((F[i]/255-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]})[-1][0,0]
    if m.min()<-.01 or m.max()>1.01:m=1/(1+np.exp(-m))
    K[i]=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((540,960)),np.float32)
M=[K[i] if i in K else (K[i-1]+K[i+1])/2 for i in range(len(F))]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s','540x960','-r','30','-i','-','-i',f'{D}/{c}.mp4','-filter_complex','[0]scale=1080:1920:flags=bicubic[a];[1][a]alphamerge=shortest=1,format=yuva420p','-frames:v',str(len(M)),'-c:v','libvpx','-b:v','8M','-crf','8','-deadline','realtime','-cpu-used','5','-auto-alt-ref','0',f'{D}/{c}_m.webm'],stdin=subprocess.PIPE)
p.stdin.write(np.clip((np.array(M)/255-.15)/.7*255,0,255).astype(np.uint8).tobytes());p.stdin.close();p.wait();print(c,len(M))
