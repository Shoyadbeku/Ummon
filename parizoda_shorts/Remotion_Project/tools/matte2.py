import sys,os,subprocess,numpy as np
from multiprocessing import Pool
import os;S=os.environ.get('ROOT','..')
def go(a):
    k,ids=a
    import onnxruntime as ort
    from rembg import new_session,remove
    from PIL import Image,ImageFilter
    o=ort.SessionOptions();o.intra_op_num_threads=1;s=new_session('u2net_human_seg',sess_options=o)
    for i in ids:
        d=f'{S}/v2/fr/{i}'
        for n,f in enumerate(sorted(os.listdir(d))):
            if n%4!=k:continue
            im=Image.open(d+'/'+f).convert('RGB');m=remove(im,session=s,only_mask=True,post_process_mask=False).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v:max(0,min(255,int((v-40)*1.35))))
            im.putalpha(m);im.save(f'{S}/remo/public/m/{i}_{n:03d}.webp',quality=86)
if __name__=='__main__':
    ids=sys.argv[1:]
    for i in ids:
        os.makedirs(f'{S}/v2/fr/{i}',exist_ok=True);subprocess.run(['ffmpeg','-v','error','-y','-i',f'{S}/remo/public/s/{i}.mp4','-vf','scale=810:1440','-q:v','2',f'{S}/v2/fr/{i}/%04d.jpg'])
    with Pool(4) as p:p.map(go,[(k,ids) for k in range(4)])
