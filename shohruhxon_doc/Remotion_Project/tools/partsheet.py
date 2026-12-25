import subprocess,sys;from PIL import Image,ImageDraw;from io import BytesIO;from concurrent.futures import ThreadPoolExecutor
a,b,st,out=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),sys.argv[4];T=[a+i*st for i in range(int((b-a)/st))]
def g(t):
    p=min(9,int(t//50));o=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',f'{t-p*50:.2f}','-i',f'out/p{p}.mp4','-frames:v','1','-vf','scale=320:180','-f','image2pipe','-c:v','mjpeg','-'],capture_output=True).stdout;return Image.open(BytesIO(o)) if o else Image.new('RGB',(320,180),(255,0,0))
with ThreadPoolExecutor(3) as e:R=list(e.map(g,T))
C=6;im=Image.new('RGB',(C*320,(len(T)+C-1)//C*192));d=ImageDraw.Draw(im)
for i,(t,r) in enumerate(zip(T,R)):im.paste(r,(i%C*320,i//C*192+12));d.text((i%C*320,i//C*192),f'{t:.1f}',fill=(255,255,0))
im.save(out,quality=82)
