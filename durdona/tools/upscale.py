"""Real-ESRGAN (general x4v3, ONNX) bilan lavha/rasmlarni 1080x1920 ga oshirish.
upscale.py clip <model> <src> <ss> <dur> <crop w:h:x:y> <out.mp4> | still <model> <src> <out.jpg>"""
import sys,subprocess as sp,numpy as np,onnxruntime as ort
from PIL import Image
W,H=1080,1920
mode,model=sys.argv[1:3]
so=ort.SessionOptions(); so.intra_op_num_threads=4 if mode=="still" else 2
s=ort.InferenceSession(model,so,providers=["CPUExecutionProvider"]); n=s.get_inputs()[0].name
def up(a,size=(W,H),mix=.7):
    x=a.astype("float32").transpose(2,0,1)[None]/255
    o=(s.run(None,{n:x})[0][0].transpose(1,2,0).clip(0,1)*255).astype("uint8")
    p=Image.fromarray(o).resize(size,Image.LANCZOS); q=Image.fromarray(a).resize(size,Image.LANCZOS)
    return Image.blend(q,p,mix)
if mode=="still":
    a=np.asarray(Image.open(sys.argv[3]).convert("RGB")); h,w=a.shape[:2]
    up(a,(int(w*2.7),int(h*2.7))).save(sys.argv[4],quality=93)
else:
    src,ss,dur,crop,out=sys.argv[3:]; w,h=map(int,crop.split(":")[:2]); w,h=round(w*576/h/2)*2,576
    r=sp.Popen(["ffmpeg","-v","error","-ss",ss,"-i",src,"-t",dur,"-vf",f"crop={crop},scale=-2:576:flags=lanczos","-pix_fmt","rgb24","-f","rawvideo","-"],stdout=sp.PIPE)
    e=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","25","-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p","-g","5",out],stdin=sp.PIPE)
    k=0
    while len(b:=r.stdout.read(w*h*3))==w*h*3:
        e.stdin.write(up(np.frombuffer(b,"uint8").reshape(h,w,3)).tobytes()); k+=1
    e.stdin.close(); e.wait(); print(out,k,flush=True)
