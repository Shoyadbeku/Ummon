import sys,glob,os
from multiprocessing import Pool
R=sys.argv[1]; F=sorted(glob.glob(R+'/m_in/*.jpg')); os.makedirs(R+'/remo/public/m',exist_ok=True)
def go(k):
    import onnxruntime as ort
    from rembg import new_session,remove
    from PIL import Image,ImageFilter
    o=ort.SessionOptions();o.intra_op_num_threads=1
    s=new_session('u2net_human_seg',sess_options=o)
    for f in F[k::4]:
        im=Image.open(f).convert('RGB'); m=remove(im,session=s,only_mask=True).filter(ImageFilter.GaussianBlur(1.5))
        im.putalpha(m); im.resize((720,1280)).save(R+'/remo/public/m/'+os.path.basename(f)[:-4]+'.webp',quality=88)
if __name__=='__main__':
    with Pool(4) as p:p.map(go,range(4))
