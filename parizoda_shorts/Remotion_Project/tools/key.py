from PIL import Image,ImageFilter
import numpy as np,glob
from multiprocessing import Pool
def go(f):
    a=np.asarray(Image.open(f)).astype(float).copy();r,g,b,al=a.transpose(2,0,1);k=np.clip((b-r-4)/22,0,1)*(np.maximum(np.maximum(r,g),b)>45)
    m=Image.fromarray(np.uint8(al*(1-k))).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.GaussianBlur(1.3));a[...,3]=np.asarray(m);Image.fromarray(a.astype(np.uint8)).save(f,quality=86)
if __name__=='__main__':
    with Pool(4) as p:p.map(go,glob.glob('../remo/public/m/b4_*.webp'))
