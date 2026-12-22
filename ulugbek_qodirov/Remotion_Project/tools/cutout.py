import onnxruntime as ort,numpy as np,cv2,sys
from PIL import Image,ImageFilter
P=sys.argv[1]
s=ort.InferenceSession("isnet.onnx",providers=["CPUExecutionProvider"])
def cut(src,name,maxh=2000,box=None):
    im=Image.open(src).convert("RGB")
    if box: im=im.crop(box)
    k=min(3,maxh/im.height) 
    if k!=1: im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    if k>1.3: im=im.filter(ImageFilter.UnsharpMask(3,60,2))
    a=np.asarray(im.resize((1024,1024),Image.BILINEAR),np.float32)/255-.5
    m=s.run(None,{s.get_inputs()[0].name:a.transpose(2,0,1)[None]})[0][0,0]
    m=(m-m.min())/(m.max()-m.min());m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize(im.size,Image.BICUBIC))
    m=np.clip((m.astype(np.float32)-40)*255/170,0,255).astype(np.uint8)
    fg=im.copy();fg.putalpha(Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.2)));fg.save(f"{P}/i/{name}_fg.webp",quality=88)
    sm=im.resize((im.width//4,im.height//4));mm=cv2.dilate((np.asarray(Image.fromarray(m).resize(sm.size))>12).astype(np.uint8)*255,np.ones((15,15)))
    bg=cv2.inpaint(np.asarray(sm),mm,6,cv2.INPAINT_TELEA);bg=Image.fromarray(bg).resize(im.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(5))
    # keep the sharp original outside the subject
    keep=Image.fromarray(255-cv2.resize(mm,im.size)).filter(ImageFilter.GaussianBlur(14));bg=Image.composite(im,bg,keep)
    bg.save(f"{P}/i/{name}_bg.jpg",quality=88);im.save(f"{P}/i/{name}.jpg",quality=90);print(name,im.size)
A="img2/";D="img/"
cut(A+"kp2","desert",2300);cut(A+"kp1","corridor",2300);cut(A+"sp2","young",1920);cut(A+"one2","suit",1920);cut(A+"af2","kazbek",1350)
cut(A+"sp1","lion",2000);cut(A+"kt4","khan",858);cut(A+"kt1","winter",1500);cut(D+"daryo_1","kids",2100);cut(D+"daryo_3","inst",1850);cut(D+"daryo_4","friends",1630)
cut(A+"y_3ty0ogLDGUw","singer",1920,(560,20,1175,720));cut(A+"kt2","car",1200);cut(A+"one1","today",1920)
for n,f in [("sarvinoz",A+"y_OwV5IC43jrs"),("baxt",A+"y_wrbHjwaxlCE"),("islom",A+"y_CSAS4Ipw1JE"),("baron",A+"y_bnX6-P85bxg"),("jasur",A+"y_8EdasvDM6g4"),("borilar",A+"y_VWNbZRyrqWg"),("oyin",A+"y_2GSRoh26Skg"),("arslon",A+"y_oV_I0vYu-4E"),("nafs",A+"y_nCozGWwUFZ8"),("af1",A+"af1"),("kt3",A+"kt3"),("kt6",A+"kt6"),("kt7",A+"kt7"),("kr",A+"kr"),("wed",A+"y_gtWNZcnPgOM"),("gym",D+"daryo_8")]:
    Image.open(f).convert("RGB").save(f"{P}/i/{n}.jpg",quality=90)
