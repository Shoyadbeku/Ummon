import sys,glob
from PIL import Image,ImageDraw
F=sorted(glob.glob(sys.argv[1]+'_*.jpeg'));n=5;im=Image.new('RGB',(n*384,(len(F)+n-1)//n*230))
for i,f in enumerate(F):
    x,y=i%n*384,i//n*230;im.paste(Image.open(f).resize((384,216)),(x,y+14));ImageDraw.Draw(im).text((x+3,y+1),str(int(f[-11:-5])/100),fill=(255,255,0))
im.save(sys.argv[2],quality=88)
