import sys,subprocess
from io import BytesIO
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
f,out,a,b,st=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:6]);T=[a+i*st for i in range(int((b-a)/st))]
g=lambda t:Image.open(BytesIO(subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf','scale=318:179,format=rgb24','-f','image2pipe','-c:v','bmp','-'],capture_output=True).stdout))
with ThreadPoolExecutor(3) as e:I=list(e.map(g,T))
im=Image.new('RGB',(1920,(len(T)+5)//6*192));d=ImageDraw.Draw(im)
for i,(t,x) in enumerate(zip(T,I)):im.paste(x,(i%6*320,i//6*192+12));d.text((i%6*320+2,i//6*192),f'{t:.1f}',fill=(255,255,0))
im.save(out,quality=82)
