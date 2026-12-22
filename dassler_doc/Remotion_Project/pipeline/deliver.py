import json,csv,os,re,shutil,subprocess
sb=json.load(open('storyboard.json'));S=sb['shots'];SRC=sb['sources'];IMG=sb['images']
cm={k.replace(' ','_'):v for k,v in json.load(open('../../cmeta.json')).items()}
out='/home/user/Ummon/dassler_doc/';os.makedirs(out,exist_ok=True)
rows=[l.rstrip('\n').split('\t') for l in open('script.tsv',encoding='utf-8') if l.strip()]
said=lambda a,b:' '.join(r[2] for r in rows if float(r[0])<b-.2 and float(r[1])>a+.2)
tc=lambda x:f"{int(x//60):02d}:{x%60:05.2f}"
IA=json.load(open('ia_urls.json'))
isyt=lambda a:not SRC[a][0].startswith('ia:')
url=lambda a:f"https://www.youtube.com/watch?v={SRC[a][0]}" if isyt(a) else IA[SRC[a][0][3:]]
AUTH={
"AP":"Aynan 2009-yil 21-sentabr atrofidagi adidas–Puma o'yini (AP reportaji)","GBS":"Animatsiya — arxiv emas, yorliqda shunday yozilgan",
"OLY":"Jessi Ouensning o'zi, Berlin 1936 (rasmiy Olympics kanali)","MOV":"1936-yilgi kinoxronika: Ouens va Berlin stadioni",
"F54":"Aynan 1954-yil Bern finali","MIR":"Aynan 1954-yil Bern finali","PEL":"Aynan Braziliya–Peru, 1970-yil chorak final; ip bog'layotgan — Pele",
"G70":"Pele va Braziliya terma jamoasi, Meksika 1970","TX":"ZDF hujjatli dasturi: Dassler brendi poyabzallari, eski dastgohlar va 1936-yil xronikasi",
"H1":"Hersogenaurax muzeyi ko'rgazmasi: Dasslerlarning izohli asl suratlari","H3":"Hersogenaurax mahalliy telekanali: Dasslerlarning asl suratlari, fabrika, Puma ofisi",
"WALK":"Hersogenauraxning bugungi ko'chalari","PW":"Hersogenauraxdagi PUMA binosi","PGO":"PUMA'ning o'z kanali: Hersogenaurax ofisi",
"CBS":"Fil Nayt va Nike arxiv suratlari (CBS)","RW":"adidas bosh ofisi va arxivi, Hersogenaurax",
"ZDF":"ZDF hujjatli filmi: Dasslerlar oilasining asl suratlari, uy kinosi, shahar va fabrikalar. Kanal — qayta yuklovchi",
"INF":"Germaniya, 1920–30-yillar xronikasi; Hersogenaurax emas","OLY36":"Berlin Olimpiadasi, 1936","POST":"Germaniya, 1947 (asosan Berlin); Hersogenaurax emas",
"RAF":"Essen bombardimoni, 1943; Hersogenaurax EMAS — yorliqda 'illyustrativ' deb yozilgan"}
RISK={"ZDF":"YUQORI","TX":"YUQORI","F54":"YUQORI","MIR":"YUQORI","G70":"YUQORI","PEL":"YUQORI","OLY":"YUQORI","AP":"YUQORI","CBS":"O'RTA–YUQORI","MOV":"O'RTA–YUQORI","INF":"O'RTA–YUQORI","GBS":"O'RTA","H1":"O'RTA","H3":"O'RTA","WALK":"O'RTA","PW":"O'RTA","PGO":"O'RTA","RW":"O'RTA","OLY36":"PAST–O'RTA","POST":"PAST","RAF":"PAST"}
def lic(a): return f"Litsenziya yo'q; Fair Use bahosi, xavf: {RISK[a]}" if isyt(a) else f"archive.org ochiq arxivi; huquq holati alohida tasdiqlanmagan, xavf: {RISK[a]}"
W=lambda n:csv.writer(open(out+n,'w',newline='',encoding='utf-8-sig'))
w=W('Storyboard.csv');w.writerow(['shot','start','end','duration_s','type','source','source_timestamp','camera_move','transition','why_this_visual','on_screen_label','narration'])
for s in S:
    a=s['src'] if s['kind']=='video' else s.get('bg')
    w.writerow([s['id'],tc(s['t0']),tc(s['t1']),round(s['t1']-s['t0'],2),s['kind'],(SRC[a][1]+' — '+SRC[a][2] if s['kind']=='video' else s['src']+(' (original grafika)' if s['kind']=='graphic' else '')),tc(s['ss']) if a else '',s.get('fx',''),s.get('tr',''),s['why'],s['label'],said(s['t0'],s['t1'])])
w=W('YouTube_Footage_Sources.csv');w.writerow(['youtube_url','channel','video_title','original_timestamp','final_video_timestamp','duration_s','authenticity','license_fair_use','download_method','on_screen_label'])
use={}
for s in S:
    a=s['src'] if s['kind']=='video' else s.get('bg')
    if not a: continue
    if s['kind']=='video': u=use.setdefault(a,[0,0]);u[0]+=1;u[1]+=s['t1']-s['t0']
    if isyt(a): w.writerow([url(a),SRC[a][1],SRC[a][2],tc(s['ss']),f"{tc(s['t0'])}-{tc(s['t1'])}",round(s['t1']-s['t0'],2),AUTH[a] if s['kind']=='video' else 'Grafika foni sifatida xiralashtirilgan; '+AUTH[a],lic(a),'loader.to (MP4)',s['label']])
w=W('Authentic_Media_Sources.csv');w.writerow(['person_or_event','source_url','media_type','authenticity_evidence','license_or_right','used_at'])
T=lambda n,k:'; '.join(f"{tc(s['t0'])}-{tc(s['t1'])}" for s in S if (s['src']==n and s['kind']==k) or (k=='video' and s.get('bg')==n))
for a in SRC:
    if T(a,'video'): w.writerow([SRC[a][2],url(a),'video (YouTube)' if isyt(a) else 'video (Internet Archive)',AUTH[a],lic(a),T(a,'video')])
FROM={'tandem':'H3','family':'H1','rudolf':'H1','adi':'ZDF','poster':'H3','rudolf_poster':'H3','adi_poster':'H3'}
WHO={'tandem':"Adolf (chapda) va Rudolf (o'ngda) Dassler",'family':'Dasslerlar oilasi, taxm. 1905','rudolf':'Rudolf Dassler','adi':'Adolf (Adi) Dassler, 1915','poster':'Dassler afishasi','rudolf_poster':'Rudolf Dassler (afisha)','adi_poster':'Adi Dassler (afisha)','kathe':'Käthe va Adi Dassler','wm54':'1954-yil terma jamoasi va Adi Dassler','spikes':'Dassler yugurish butsasi','whatad':'Daily Sketch gazetasi, 1954','adiboot':'Adi Dassler butsa bilan','owensad':"Jessi Ouens (adidas arxivi izohiga ko'ra)",'villa':'Dasslerlar uyi'}
GI={'tandem':['Rip'],'rudolf':['Portrait','Roles','Thoughts','Quote','Paths'],'adi':['Roles','Thoughts','Paths'],'rudolf_poster':['Fifty','Versus','Dates'],'adi_poster':['Fifty','Versus','Dates'],'aerial':['SplitTown'],'villa':['Crack']}
used_img=[]
for n,(p,lab) in IMG.items():
    t=[f"{tc(s['t0'])}-{tc(s['t1'])}" for s in S if (s['kind']=='image' and s['src']==n) or (s['kind']=='graphic' and s['src'] in GI.get(n,[]))]
    if not t: continue
    b=os.path.basename(p);used_img.append(n)
    if n in FROM: r=[WHO[n],url(FROM[n]),'surat (videodan olingan kadr)','Videodagi izoh/hikoya orqali aniqlangan','Alohida litsenziya yo\'q; Fair Use bahosi']
    elif b in cm: m=cm[b];r=[b.replace('_',' '),m['page'],'surat (Wikimedia Commons)',f"Commons tavsifi; muallif: {m['author']}",m['license']]
    elif 'img/ad/' in p: r=[WHO.get(n,n),'https://www.adidassler.org/','surat (adi & käthe dassler memorial foundation)','Jamg\'arma saytidagi izoh','Huquq jamg\'armada; litsenziya yo\'q, Fair Use bahosi']
    else: r=[WHO.get(n,n),'https://www.adidas-group.com/en/about/history','surat/hujjat (adidas arxivi)','adidas sayti fayl nomi va izohi','Huquq adidas AG da; litsenziya yo\'q, Fair Use bahosi']
    w.writerow(r+['; '.join(t)])
w.writerow(['Germaniya xaritasi','https://www.naturalearthdata.com/','vektor xarita','Natural Earth (world-atlas)','Public domain','; '.join(f"{tc(s['t0'])}-{tc(s['t1'])}" for s in S if s['src']=='MapGer')])
with open(out+'YouTube_Description_Sources.txt','w',encoding='utf-8') as f:
    f.write("Ikki aka-uka, bitta janjal va ikkita dunyo brendi: Adidas va Puma qanday paydo bo'lgan?\n\nBOBLAR\n")
    for t,n in [(0,'Kirish'),(30.6,'Hersogenaurax'),(80.3,'1936: Jessi Ouens'),(113,"Oiladagi darz"),(144.2,"Yerto'ladagi gap"),(212.2,"1948: bo'linish"),(246,"Ikkiga bo'lingan shahar"),(268.6,'1954: Bern finali'),(293.1,"1970: Pelening ipi"),(332.1,'Nike'),(362.1,'Yarashdimi?'),(384.2,"2009: aralash o'yin"),(412.4,'Bitta gapning narxi')]: f.write(f"{int(t//60)}:{int(t%60):02d} {n}\n")
    f.write("\nVIDEO MANBALARI / FOOTAGE SOURCES\n")
    for a in use: f.write(f"• {SRC[a][2]} — {SRC[a][1]}\n  {url(a)}\n")
    f.write("\nRASMLAR\n")
    for n in used_img:
        b=os.path.basename(IMG[n][0])
        if b in cm: m=cm[b];f.write(f"• {b.replace('_',' ')} — {m['author']}, {m['license']}\n  {m['page']}\n")
    f.write("• adidas arxivi (adidas-group.com); adi & käthe dassler memorial foundation (adidassler.org)\n\nXarita: Natural Earth (public domain). Musiqa va tovush effektlari: original sintez.\nBombardimon kadrlari (1943) Essen shahriga tegishli va illyustrativ. Yerto'la, hibs va yukxona sahnalari — original grafika, arxiv emas.\n\nVideo hujjatli-sharhlovchi maqsadda tayyorlangan. Parchalarning mualliflik huquqi o'z egalariga tegishli.\n")
json.dump({a:[u[0],round(u[1],1),SRC[a][0],SRC[a][1],RISK[a]] for a,u in use.items()},open('use.json','w'),ensure_ascii=False)
shutil.copy('Subtitles.srt',out)
from collections import Counter
print(Counter(s['kind'] for s in S));print(sorted(use.items(),key=lambda x:-x[1][1]));L=sorted([(round(s['t1']-s['t0'],1),s['id'],s['src']) for s in S if s['kind']!='graphic'])[-6:];print(L);print('graphics >5s',[(s['id'],s['src'],round(s['t1']-s['t0'],1)) for s in S if s['kind']=='graphic' and s['t1']-s['t0']>5]);print('images w/o meta',[n for n in used_img if n not in WHO and os.path.basename(IMG[n][0]) not in cm]);print('unused img',[n for n in IMG if n not in used_img])
yt=[s for s in S if s['kind']=='video' and isyt(s['src'])];print(len(yt),sum(s['t1']-s['t0'] for s in yt))
