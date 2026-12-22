"""Edit decisions -> src/data/timeline.json + public/img (cropped authentic frames).
Usage: python3 tools/plan.py <research_dir>   (research_dir has fr/ = YouTube frames, ph/ = photos)
A token is alias:n  (n = t,1,2,3 -> YouTube frame of that video) or ph:name.
A shot becomes a moving clip when tools/clips.json has its id and public/clips/<shotId>.mp4 exists (find_clips.py + cut_clips.py)."""
import json,os,sys,pathlib
from PIL import Image,ImageEnhance,ImageFilter,ImageOps
D=pathlib.Path(sys.argv[1]);ROOT=pathlib.Path(__file__).resolve().parents[1]
CH=json.load(open(ROOT/'tools/sources.json'))
CLIPS=json.load(open(ROOT/'tools/clips.json')) if (ROOT/'tools/clips.json').exists() else {}
PH={'stage':('commons2.jpg','Surat: UmirovaDilshoda / Wikimedia Commons, 2022',[70,25]),
 'stage2':('munisa_tall.jpg','Surat: UmirovaDilshoda / Wikimedia Commons, 2022',[50,25]),
 'birth':('birth.webp','Surat: Daryo.uz, 2024',[50,12]),'baby':('afisha.png','Surat: Afisha.uz, 2025',[60,40]),
 'tvu':('tvu.jpg','Surat: Sansmalrst / Wikimedia Commons, 2010',[45,60]),'tvu2':('tvu2.jpg','Surat: Sansmalrst / Wikimedia Commons, 2010',[50,45]),
 'lon1':('london1.jpg','Surat: reverendlukewarm / Wikimedia Commons, 2007',[50,50]),'lon2':('london2.jpg','Surat: mattbuck / Wikimedia Commons, 2013',[40,50])}
SENT=json.load(open(ROOT/'src/data/transcript.json'));WORDS=[w for s in SENT for w in s['words']]
CROP={ # manual crops as fractions l,t,r,b (thumbnails with big captions, vertical inserts)
 'ona:t':(.07,.27,.45,.70),'car:t':(.22,0,1,.56),'boy:t':(.0,.30,1,.72),'sho:t':(0,0,1,.74),'mal:t':(.52,0,.99,1),'kel:t':(.06,0,.98,.68),'uy:t':(.28,.18,.8,.66),
 'nat:t':(0,.0,.93,1),'hom:t':(.05,0,.95,.6),'dar:t':(0,0,1,.8),'toy:t':(0,0,1,.8),'xor:t':(0,0,1,.55),'zor:t':(.15,0,.85,.72),'liv:t':(.05,.05,.95,.72),'arm:t':(0,0,.93,.72),
 'bev:t':(.1,.02,.9,.66),'yom:t':(0,0,.94,1),'jon:t':(0,0,.93,.75),'oil:t':(0,0,.33,.75),'ado:t':(.1,.12,.9,.7),'aka:t':(0,0,.94,.72),'oka:t':(.02,0,.93,.7),'uxl:t':(.48,0,1,1),'gap:t':(.3,0,.7,.6)}
for k in ('sho:1','sho:3','hom:1','hom:2','hom:3','kel:1','kel:2','kel:3','bob:1','bob:2','bob:3'): CROP[k]=(.345,0,.655,1)
def trim(im):
    """remove burned-in black bars"""
    g=im.convert('L');w,h=g.size;px=g.load()
    row=lambda y:max(px[x,y] for x in range(0,w,9))<26;col=lambda x:max(px[x,y] for y in range(0,h,9))<26
    t=0
    while t<h*.35 and row(t):t+=1
    b=h
    while b>h*.65 and row(b-1):b-=1
    l=0
    while l<w*.45 and col(l):l+=1
    r=w
    while r>w*.55 and col(r-1):r-=1
    m=3;return im.crop((l+(m if l else 0),t+(m if t else 0),r-(m if r<w else 0),b-(m if b<h else 0)))
used={}
def media(tok):
    if tok in used:return used[tok]
    a,n=tok.split(':')
    if a=='ph':
        f,src,fo=PH[n];im=Image.open(D/'ph'/f).convert('RGB');vid=None
    else:
        vid,ch,title=CH[a];im=trim(Image.open(D/'fr'/f'{vid}_{n}.jpg').convert('RGB'))
        if tok in CROP:
            w,h=im.size;l,t,r,b=CROP[tok];im=im.crop((int(l*w),int(t*h),int(r*w),int(b*h)))
        src=f'Manba: {ch} / YouTube';fo=[50,35]
    if im.width<1920: im=im.resize((1920,round(im.height*1920/im.width)),Image.LANCZOS) if im.width/im.height>=1.3 else im.resize((round(im.width*1080/im.height),1080),Image.LANCZOS)
    name=tok.replace(':','_')+'.jpg';im=ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.05)).enhance(1.05);im.save(ROOT/'public/img'/name,quality=92)
    o=dict(type='photo',file='img/'+name,fit='cover' if im.width/im.height>=1.3 else 'contain',focus=fo,source=src,tok=tok)
    if o['fit']=='contain':
        b=ImageOps.fit(im,(480,270)).filter(ImageFilter.GaussianBlur(10)).resize((1920,1080),Image.BICUBIC);ImageEnhance.Brightness(b).enhance(.45).save(ROOT/'public/img'/('b_'+name),quality=85);o['back']='img/b_'+name
    used[tok]=o;return o
shots=[];overlays=[]
def snap(t): return min((w['s'] for w in WORDS),key=lambda x:abs(x-t))
def seg(a,b,toks,trans='cut',dim=0,**k):
    toks=toks.split() if isinstance(toks,str) else toks;n=len(toks);cuts=[a]+[snap(a+(b-a)*i/n) for i in range(1,n)]+[b]
    for i,t in enumerate(toks):
        o=dict(type='bg') if t=='bg' else dict(media(t))
        o.update(id=f's{len(shots):03}',start=round(cuts[i],3),end=round(cuts[i+1],3),trans=trans if i==0 else ('cut' if i%3 else 'zoom') ,**k)
        if dim:o['dim']=dim
        shots.append(o)
def ov(type,start,end,**k): overlays.append(dict(type=type,start=round(start,3),end=round(end,3),**k))
exec(open(ROOT/'tools/edit.py').read())
END=529.5
for s in shots:
    if s['id'] in CLIPS and (ROOT/f"public/clips/{s['id']}.mp4").exists():
        for k in ('back','focus','shift','pan','zoom'):s.pop(k,None)
        al=CLIPS[s['id']]['alias']
        if al!=s['tok'].split(':')[0]:s.update(tok=al+':clip',source=f'Manba: {CH[al][1]} / YouTube')
        q=ROOT/f"public/seq/{s['id']}"
        if (q/'.ok').exists():s['frames']=len(list(q.glob('*.jpg')))
        s.update(type='video',file=f"clips/{s['id']}.mp4",fit='cover')
for a,b in zip(shots,shots[1:]):
    assert abs(a['end']-b['start'])<.002,(a,b)
    assert b['end']-b['start']>.5,(b,)
u=[CH[a][0] for a in CH if any(s.get('tok','').split(':')[0]==a for s in shots)]
by={}
for a in CH:
    if any(s.get('tok','').split(':')[0]==a for s in shots): by.setdefault(CH[a][1],[]).append(CH[a][2])
cred=[dict(group=g,items=v) for g,v in by.items()]+[dict(group='Suratlar',items=['UmirovaDilshoda, Sansmalrst, reverendlukewarm,','mattbuck (Wikimedia Commons)','Daryo.uz, Afisha.uz'])]
for i,o in enumerate(overlays):
    if o['type']=='credits':o['groups']=cred
json.dump(dict(duration=END,fps=30,narrationEnd=517.9,shots=shots,overlays=overlays,sentences=SENT,flashes=FLASH,letterbox=[dict(start=0,end=20)],credits=cred),open(ROOT/'src/data/timeline.json','w'),ensure_ascii=False,indent=1)
n=[s['end']-s['start'] for s in shots];print(len(shots),'shots, avg',round(sum(n)/len(n),2),'max',round(max(n),1),'| video:',sum(s['type']=='video' for s in shots),'| used videos',len(u))
