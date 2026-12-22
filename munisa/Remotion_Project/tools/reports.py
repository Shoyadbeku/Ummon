"""timeline.json -> CSV/TXT deliverables. Usage: python3 tools/reports.py <deliverables_dir>"""
import json,csv,sys,pathlib
R=pathlib.Path(__file__).resolve().parents[1];O=pathlib.Path(sys.argv[1]);tl=json.load(open(R/'src/data/timeline.json'));CH=json.load(open(R/'tools/sources.json'))
CL=json.load(open(R/'tools/clips.json')) if (R/'tools/clips.json').exists() else {}
PH={'stage':'https://commons.wikimedia.org/wiki/File:Munisa.jpg','stage2':'https://commons.wikimedia.org/wiki/File:Munisa_Rizayeva.jpg','birth':'https://daryo.uz/2024/11/24/xonanda-munisa-rizayeva-ilk-marta-ona-boldi','baby':'https://www.afisha.uz/uz/celebrities/2025/01/16/jonimbolam',
'tvu':'https://commons.wikimedia.org/wiki/File:TVU_Campus_St_Marys_Road.jpg','tvu2':'https://commons.wikimedia.org/wiki/File:TVU_Walpole_House_Ealing.jpg','lon1':'https://commons.wikimedia.org/wiki/File:London_Westminster_Skyline.jpg','lon2':'https://commons.wikimedia.org/wiki/File:London_MMB_»025_River_Thames_and_London_Eye.jpg'}
LIC={'stage':'Wikimedia Commons, fayl sahifasidagi erkin litsenziya (muallif UmirovaDilshoda)','stage2':'Wikimedia Commons, fayl sahifasidagi erkin litsenziya (muallif UmirovaDilshoda)','birth':'Mualliflik huquqi himoyasida; litsenziya olinmagan','baby':'Mualliflik huquqi himoyasida; litsenziya olinmagan','tvu':'Public domain','tvu2':'Public domain','lon1':'CC BY-SA 2.0','lon2':'CC BY-SA 4.0'}
WHO={'mal':'Malika Ahmedova','mad':'Malika Ahmedova','jay':'Malika Ahmedova','ona':'Munisaning onasi (Diloromxon Bo‘rihojayeva, manba yozuvi bo‘yicha)','hay':'“Hay-hay, qizaloq” filmi','nat':'“Salom, Natasha” filmi','tvu':'Thames Valley University','tvu2':'Thames Valley University (Walpole House)','lon1':'London','lon2':'London'}
def f(t): return f"{int(t//60):02}:{t%60:05.2f}"
def say(a,b): return ' '.join(w['w'] for s in tl['sentences'] for w in s['words'] if a-.05<=w['s']<b-.05)
def wr(n,h,rows):
    with open(O/n,'w',newline='',encoding='utf-8-sig') as fh: w=csv.writer(fh);w.writerow(h);w.writerows(rows)
sb=[];ms={};yt=[]
for s in tl['shots']:
    tok=s.get('tok');ovs=[o for o in tl['overlays'] if o['start']<s['end'] and o['end']>s['start']]
    gfx='; '.join(o['type']+(': '+str(o.get('title') or o.get('text') or o.get('name') or o.get('label') or '') if any(o.get(k) for k in('title','text','name','label')) else '') for o in ovs)
    url='';a=n=''
    if tok:
        a,n=tok.split(':');url=PH[n] if a=='ph' else 'https://www.youtube.com/watch?v='+CH[a][0]
    kind={'video':'video parcha','photo':'surat' if a=='ph' else 'YouTube videosining ochiq kadri (still)','bg':'original motion graphics'}[s['type']]
    ot=f(CL[s['id']]['in']) if s['type']=='video' else ''
    sb.append([s['id'],f(s['start']),f(s['end']),round(s['end']-s['start'],2),say(s['start'],s['end']),kind,WHO.get(n if a=='ph' else a,'Munisa Rizayeva') if tok else 'xarita / titr',url,ot,s.get('source',''),gfx,s.get('trans','cut'),'sekin zoom / pan, 2.5D (blur fon)' if s.get('fit')=='contain' else 'sekin zoom / pan'])
    if tok:
        k=(a,n) if a=='ph' else (a,'');ms.setdefault(k,[url,kind,[]])[2].append(f(s['start'])+'-'+f(s['end']))
        if a!='ph': yt.append([url,CH[a][1],CH[a][2],ot or 'aniqlanmadi (YouTube avtomatik kadri)' if n!='t' else 'video muqovasi',f(s['start'])+'-'+f(s['end']),round(s['end']-s['start'],2),kind,'kanal va sarlavha bo‘yicha tekshirilgan','litsenziya olinmagan; sharhlash/hujjatlashtirish maqsadidagi qisqa iqtibos (Fair_Use_Assessment.md)','loader.to' if s['type']=='video' else 'YouTube ochiq kadr rasmi (i.ytimg.com)',s['source']])
wr('Storyboard.csv',['Sahna','Boshlanish','Tugash','Davomiylik (s)','Original nutq','Vizual turi','Shaxs / obyekt','Manba URL','Manbadagi vaqt','Ekrandagi manba yozuvi','Grafika','O‘tish','Kamera'],sb)
wr('YouTube_Footage_Sources.csv',['Original YouTube URL','Kanal','Video nomi','Original timestamp','Yakuniy video timestamp','Davomiylik (s)','Media turi','Autentiklik','Litsenziya / Fair Use','Olish usuli','Ekrandagi yozuv'],yt)
wr('Authentic_Media_Sources.csv',['Shaxs / voqea','Manba URL','Media turi','Autentiklik dalili','Litsenziya','Videoda ishlatilgan vaqt'],
 [[WHO.get(k[1] if k[0]=='ph' else k[0],'Munisa Rizayeva'),v[0],v[1],'Commons / nashr sahifasidagi tavsif' if k[0]=='ph' else f'{CH[k[0]][1]} kanali: “{CH[k[0]][2]}”',LIC[k[1]] if k[0]=='ph' else 'Mualliflik huquqi himoyasida; litsenziya olinmagan','; '.join(v[2])] for k,v in ms.items()])
us=[a for a in CH if (a,'') in ms]
t='VIDEO MANBALARI\n\n'+'\n'.join(f'{CH[a][2]}\nKanal: {CH[a][1]}\nhttps://www.youtube.com/watch?v={CH[a][0]}\n' for a in us)+'\nSURATLAR\n\n'+'\n'.join(f'{LIC[k[1]]}\n{PH[k[1]]}\n' for k in ms if k[0]=='ph')+'\nMatn: unvon berilganlar ro‘yxati, Anhor.uz\nhttps://anhor.uz/uzl/madaniyat/ozbekistonda-xizmat-ko-rsatgan-artist\n\nXarita: Natural Earth (public domain)\nMusiqa va SFX: loyiha uchun sintez qilingan original audio\n\nManba ko‘rsatish mualliflik huquqi egasining ruxsatini almashtirmaydi.\n'
(O/'YouTube_Description_Sources.txt').write_text(t)
print(len(sb),'shots',len(yt),'yt uses',len(us),'videos')
