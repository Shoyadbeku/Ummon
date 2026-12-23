"""BiRefNet (ONNX) bilan odamni fondan ajratish: cutout.py <model> <in.jpg> <out.png>"""
import sys,numpy as np,onnxruntime as ort
from PIL import Image,ImageFilter
s=ort.InferenceSession(sys.argv[1],providers=["CPUExecutionProvider"]); n=s.get_inputs()[0].name
for a,b in zip(sys.argv[2::2],sys.argv[3::2]):
    im=Image.open(a).convert("RGB")
    x=np.asarray(im.resize((1024,1024),3)).astype("float32")/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype("float32")
    m=s.run(None,{n:x})[-1][0,0]; m=1/(1+np.exp(-m)) if m.min()<0 or m.max()>1 else m
    m=np.clip((m-.1)/.8,0,1)
    im.putalpha(Image.fromarray((m*255).astype("uint8")).resize(im.size,3).filter(ImageFilter.GaussianBlur(1))); im.save(b); print(b)
