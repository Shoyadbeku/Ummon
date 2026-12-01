import subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
name=sys.argv[1]; f=f'clips/{name}.mp4'
d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
n=24; W,H=320,180; sheet=Image.new('RGB',(W*6,H*4)); fnt=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
for i in range(n):
    ts=d*(i+0.5)/n
    p=subprocess.run(['ffmpeg','-loglevel','error','-ss',f'{ts:.2f}','-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','-f','image2pipe','-vcodec','png','-'],capture_output=True)
    try:
        import io; im=Image.open(io.BytesIO(p.stdout)).convert('RGB')
    except Exception: im=Image.new('RGB',(W,H))
    dr=ImageDraw.Draw(im); dr.rectangle([0,0,90,22],fill=(0,0,0)); dr.text((3,1),f'{ts:.1f}s',font=fnt,fill=(255,255,0))
    sheet.paste(im,((i%6)*W,(i//6)*H))
sheet.save(f'sheets/{name}.jpg',quality=80); print(name,round(d,1))
