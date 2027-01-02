"""Sahnalardagi suratlar: cut.json -> public/cut. python3 cutouts.py <dl>"""
import json,os,subprocess as P,sys,io,urllib.request as U
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__));O=H+'/../public/cut/'
for n,(v,t,*c) in json.load(open(H+'/../src/data/cut.json')).items():
    if t==0:
        for q in('maxresdefault','hqdefault'):
            try:im=Image.open(io.BytesIO(U.urlopen(f'https://i.ytimg.com/vi/{v}/{q}.jpg',timeout=20).read())).convert('RGB');break
            except Exception as e:print(n,q,e)
        im.save(O+n+'.jpg',quality=92);continue
    b=P.run(['ffmpeg','-nostdin','-v','error','-ss',str(t),'-i',f'{sys.argv[1]}/{v}.mp4','-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout;im=Image.open(io.BytesIO(b)).convert('RGB');w,h=im.size
    if c:x,y,a,d=c[0];im=im.crop((int(x*w),int(y*h),int(min(1,x+a)*w),int(min(1,y+d)*h)))
    if n=='hero':
        from rembg import remove
        im=im.resize((w*2,h*2),3) if h<1000 else im;im=remove(im);im=im.crop(im.getbbox());im.save(O+'hero.png')
    else:im.save(O+n+'.jpg',quality=93)
