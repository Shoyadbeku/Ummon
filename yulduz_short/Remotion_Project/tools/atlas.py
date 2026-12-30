"""Atlas (ikat) teksturasi: naqsh iplar bo'yicha tasodifiy suriladi — ikatning o'ziga xos "xiralashgan" qirrasi."""
import numpy as np,os
from PIL import Image
from scipy.ndimage import gaussian_filter
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../public/tex')
h=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],float)
def make(name,pal,seed):
    R=np.random.default_rng(seed);W,H=1080,1920;y,x=np.mgrid[0:H,0:W].astype(float)
    th=np.repeat(R.normal(size=W//3+1),3)[:W]*13+np.repeat(R.normal(size=W//12+1),12)[:W]*9
    y2=y+th;CW=360;RH=640
    col=(x//CW).astype(int);u=(x%CW)/CW*2-1;v=((y2+(col%2)*RH/2)%RH)/RH*2-1
    img=np.empty((H,W,3));img[:]=pal[0]
    def put(mask,c):img[mask]=pal[c]
    d=np.abs(u)*1.05+np.abs(v)*1.0
    for r,c in((.98,1),(.86,2),(.70,0),(.58,3),(.42,4),(.27,1),(.14,3)):put(d+.05*np.sin(v*22)<r,c)
    e=((np.abs(u)-.98)/.30)**2+((np.abs(v)-1)/.34)**2
    for r,c in((1,4),(.6,3),(.25,1)):put(e<r,c)
    t=np.abs(u)*1.6-(.25-.22*np.abs(v));put((np.abs(v)>.62)&(np.abs(v)<.95)&(t<0),2)
    im=gaussian_filter(img,(5,.5,0))
    fib=1+.055*np.repeat(R.normal(size=W//2),2)[None,:,None]+.03*np.sin(y*2.1)[...,None]
    Image.fromarray(np.clip(im*fib,0,255).astype(np.uint8)).save(f'{O}/{name}.jpg',quality=92)
make('atlas',[h('#f3e3c0'),h('#b5122f'),h('#1a1440'),h('#f2b01e'),h('#0f6f6a')],3)
make('atlas_dark',[h('#140c26'),h('#4d0f2c'),h('#231546'),h('#a8781c'),h('#153a4a')],5)
