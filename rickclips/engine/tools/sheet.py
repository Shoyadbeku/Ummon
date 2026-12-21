import sys,glob
from PIL import Image, ImageDraw
d=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 8
fs=sorted(glob.glob(d+'/f*.jpg')); ims=[Image.open(f) for f in fs]
w,h=ims[0].size; tw=w//4; th=h//4; rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*tw,rows*th),'white'); D=ImageDraw.Draw(S)
for i,(f,im) in enumerate(zip(fs,ims)):
    x=(i%cols)*tw; y=(i//cols)*th; S.paste(im.resize((tw,th)),(x,y)); D.rectangle([x,y,x+60,y+18],fill='black'); D.text((x+3,y+3),f[-8:-4],fill='white')
S.save(out)
