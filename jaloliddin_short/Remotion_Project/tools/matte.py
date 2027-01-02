"""Odam niqobi (matn bosh ortida turishi uchun): python3 matte.py <seg.onnx> klip..."""
import sys,subprocess,os,numpy as np,onnxruntime as ort
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/clips');
s=ort.InferenceSession(sys.argv[1]);n=s.get_inputs()[0].name
from scipy.ndimage import zoom,gaussian_filter
for c in sys.argv[2:]:
    OW,OH=map(int,subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0',f'{D}/{c}.mp4'],text=True).strip().split(',')[:2]);W,H=OW//2,OH//2
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{c}.mp4','-vf','scale=320:320','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    f=np.frombuffer(raw,np.uint8).reshape(-1,320,320,3).astype(np.float32)
    M=[]
    for x in f:
        y=(x/x.max()-[.485,.456,.406])/[.229,.224,.225]
        m=s.run(None,{n:y.transpose(2,0,1)[None].astype(np.float32)})[0][0,0];M.append((m-m.min())/(m.max()-m.min()+1e-6))
    M=gaussian_filter(np.array(M),(1,0,0))
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','30','-i','-','-i',f'{D}/{c}.mp4','-filter_complex',f'[0]scale={OW}:{OH}:flags=bicubic[a];[1][a]alphamerge,format=yuva420p','-c:v','libvpx','-b:v','8M','-crf','8','-deadline','realtime','-cpu-used','5','-auto-alt-ref','0',f'{D}/{c}_m.webm'],stdin=subprocess.PIPE)
    for m in M:
        m=np.clip((zoom(m,(H/320,W/320),order=1)-.4)/.35,0,1);p.stdin.write((m*255).astype(np.uint8).tobytes())
    p.stdin.close();p.wait();print(c,len(M))
