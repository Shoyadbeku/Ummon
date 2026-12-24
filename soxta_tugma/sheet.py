import sys,os
from PIL import Image,ImageDraw
d,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); w=int(sys.argv[4]) if len(sys.argv)>4 else 270
F=[f"f{int(x):04d}.jpg" for x in sys.argv[5].split(',')]
h=w*16//9; S=Image.new('RGB',(cols*w,-(-len(F)//cols)*h))
for i,f in enumerate(F):
    im=Image.open(os.path.join(d,f)).resize((w,h)); ImageDraw.Draw(im).text((4,4),f[1:5],fill='red'); S.paste(im,(i%cols*w,i//cols*h))
S.save(out,quality=88)
