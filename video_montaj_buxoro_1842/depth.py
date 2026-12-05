import onnxruntime as ort, numpy as np, cv2, glob, os
so=ort.SessionOptions(); so.intra_op_num_threads=2
s=ort.InferenceSession("depth/onnx/model.onnx",so)
inp=s.get_inputs()[0].name
for f in sorted(glob.glob("../imgs/*.jpg")):
    im=cv2.imread(f)[:,:,::-1].astype(np.float32)/255
    x=cv2.resize(im,(518*2//14*14 if False else 924,518),interpolation=cv2.INTER_CUBIC)
    x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225]
    x=x.transpose(2,0,1)[None].astype(np.float32)
    d=s.run(None,{inp:x})[0][0]
    d=(d-d.min())/(d.max()-d.min()+1e-6)
    d=cv2.resize(d,(1376,768),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite("depthmaps/"+os.path.basename(f).replace(".jpg",".png"),(d*65535).astype(np.uint16))
    print(f,flush=True)
