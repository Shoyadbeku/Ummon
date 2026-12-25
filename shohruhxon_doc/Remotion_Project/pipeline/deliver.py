"""CSV / TXT / MD hisobotlar storyboard.json dan yaratiladi."""
import json,csv,os,shutil,subprocess,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));out=sys.argv[1].rstrip('/')+'/';os.makedirs(out,exist_ok=True)
D=json.load(open('../src/storyboard.json'));S=D['shots'];SRC=D['sources'];WD=json.load(open('words.json'))['w']
said=lambda a,b:' '.join(w['w'] for w in WD if w['a']<b-.05 and w['b']>a+.05)
tc=lambda x:f"{int(x//3600):02d}:{int(x%3600//60):02d}:{x%60:05.2f}"
url=lambda k:f"https://www.youtube.com/watch?v={SRC[k][0]}"
HIGH='LUV KEG SMS MOD LOL YUR KIN XAT QOG BRK YIL YIG SHO ZOR ALL UZB QOS BR1 QUV ROM YAR YGT ONA'.split();LOW='FHV PAX NOV JHL'.split()
risk=lambda k:'YUQORI' if k in HIGH else "PAST–O'RTA" if k in LOW else "O'RTA"
lic=lambda k:f"Litsenziya yo'q (standart YouTube); Fair Use bahosi, xavf: {risk(k)}"
key=lambda s:s['src'] if s['kind']=='video' else s.get('bg')
W=lambda n:csv.writer(open(out+n,'w',newline='',encoding='utf-8-sig'))
w=W('Storyboard.csv');w.writerow('shot start end duration_s type source source_timestamp camera_move transition why_this_visual on_screen_label narration'.split())
for s in S:
    k=key(s);w.writerow([s['id'],tc(s['t0']),tc(s['t1']),round(s['t1']-s['t0'],2),s['kind'],f"{SRC[k][1]} — {SRC[k][2]}" if s['kind']=='video' else s['src']+' (original grafika)',tc(s['ss']) if k else '',s['fx'],s['tr'],s['why'] or 'original grafika: '+json.dumps(s.get('props',{}),ensure_ascii=False)[:160],s['label'],said(s['t0'],s['t1'])])
w=W('YouTube_Footage_Sources.csv');w.writerow('youtube_url channel video_title original_timestamp final_video_timestamp duration_s authenticity license_fair_use download_method on_screen_label'.split())
use={}
def row(k,ss,t0,t1,lab,bg):
    u=use.setdefault(k,[0,0.,[]]);u[2].append(f"{tc(t0)}-{tc(t1)}")
    if not bg:u[0]+=1;u[1]+=t1-t0
    w.writerow([url(k),SRC[k][1],SRC[k][2],tc(ss),f"{tc(t0)}-{tc(t1)}",round(t1-t0,2),('Grafika foni (qoraytirilgan); ' if bg else '')+SRC[k][3],lic(k),'loader.to (MP4)',lab])
for s in S:
    if key(s):row(key(s),s['ss'],s['t0'],s['t1'],s['label'] or 'VIDEO MANBALARI sahnasi',s['kind']!='video')
w=W('Authentic_Media_Sources.csv');w.writerow('person_or_event source_url media_type authenticity_evidence license_or_right used_at'.split())
for k in use:w.writerow([SRC[k][2],url(k),'video (YouTube)' if k!='TXC' else 'surat/slayd-shou (YouTube)',SRC[k][3],lic(k),'; '.join(use[k][2])])
at=lambda f:'; '.join(f"{tc(s['t0'])}-{tc(s['t1'])}" for s in S if f(s))
for n,u,ty,ev,li,f in[('Shohruhxon rasmiy YouTube kanali sahifasi','https://www.youtube.com/@ShohruhxonYuldashev','veb-sahifa skrinshoti','Kanal nomi va surati ko\'rinadi',"Skrinshot, iqtibos maqsadida; ruxsat olinmagan",lambda s:'ShohruhxonYuldashev' in s['label']),
 ('Asia-Plus: "Топ-10 певцов Центральной Азии…"','https://asiaplus.news/2021/05/30/top-10-pevczov-czentralnoj-azii-kotoryh-znayut-ne-tolko-na-rodine/','veb-maqola skrinshoti (surati bilan)','Maqolada «Шохруххон» bo\'limi va surati bor','Skrinshot, iqtibos maqsadida; ruxsat olinmagan',lambda s:'Asia-Plus' in s['label']),
 ('afisha.uz: xizmat ko\'rsatgan artist unvoni xabari','https://www.afisha.uz/uz/celebrities/2026/08/24/title','veb-maqola skrinshoti','Sarlavhada ismi va unvoni yozilgan','Skrinshot, iqtibos maqsadida; ruxsat olinmagan',lambda s:'afisha' in s['label']),
 ('Markaziy Osiyo va Rossiya xaritasi','https://www.naturalearthdata.com/','vektor xarita','Natural Earth (world-atlas 50m)','Public domain',lambda s:s['src']=='Tour')]:w.writerow([n,u,ty,ev,li,at(f)])
CH=[(0,'Kirish')]+[(s['t0'],f"{s['props']['n']}-fakt: "+' '.join(s['props']['title'])) for s in S if s['src']=='Chapter' and abs(s['t0']-313.93)>1]+[(445.8,'Xulosa'),(480.2,'Video manbalari')]
with open(out+'YouTube_Description_Sources.txt','w') as f:
    f.write("Shohruhxon haqida ko'pchilik bilmaydigan 10 ta fakt: asl ismi va san'atkorlar sulolasi, «Bo'rilar» filmi, Lola va Shahzoda bilan duetlar, 2016-yilgi to'y, paxta dalasidagi konsert va 2026-yilgi unvon.\n\nBOBLAR\n"+''.join(f"{int(t//60)}:{int(t%60):02d} {n}\n" for t,n in CH)+"\nVIDEO MANBALARI / FOOTAGE SOURCES\n")
    for k in use:f.write(f"• {SRC[k][2]} — {SRC[k][1]}\n  {url(k)}\n")
    f.write("\nXarita: Natural Earth (public domain). Musiqa va tovush effektlari: original sintez.\nSahifa skrinshotlari: Asia-Plus (asiaplus.news), afisha.uz, YouTube.\n«Sen ketma» nomi aytilganda film kadri emas, shu nomli qo'shiq ijrosi ko'rsatilgan.\nVideo sharhlovchi-ma'rifiy maqsadda tayyorlangan. Parchalarning mualliflik huquqi o'z egalariga tegishli.\n")
vid=sum(u[1] for u in use.values());g=[s for s in S if s['kind']!='video'];top=sorted(use.items(),key=lambda x:-x[1][1])
ln=[s['t1']-s['t0'] for s in S if s['kind']=='video']
st=dict(shots=len(S),video=len(ln),graphic=len(g),vid_s=round(vid,1),src=len(use),ch=len(D['credits']),mean=round(sum(ln)/len(ln),2),mx=round(max(ln),2));json.dump(st,open('stats.json','w'))
open(out+'Fair_Use_Assessment.md','w').write(f"""# Fair Use bahosi

> Bu yuridik maslahat emas, tahririy xavf bahosi. Hech bir parcha uchun huquq egasidan **ruxsat olinmagan** va hech bir video "Creative Commons" deb tasdiqlanmagan. Yakuniy qaror va javobgarlik — kanal egasida.

**Umumiy holat:** {st['src']} ta YouTube manbasi, {st['video']} ta parcha, jami ≈{st['vid_s']} s; o'rtacha parcha {st['mean']} s, eng uzuni {st['mx']} s. Asl ovoz va musiqa hech bir parchadan olinmagan.

| Omil | Baho |
|---|---|
| 1. Maqsad | Foydali: diktor hikoyasini tasdiqlovchi sharh, sarlavha, sana va infografika bilan o'zgartirilgan |
| 2. Asar tabiati | Aralash: yangilik va rasmiy lavhalar — foydaliroq; klip, konsert va badiiy filmlar — noqulay |
| 3. Hajm | Foydali: qisqa bo'laklar, ovozsiz |
| 4. Bozorga ta'sir | Past: konsert, klip yoki film o'rnini bosmaydi |

**Eng xavfli guruh:** rasmiy kanal va RizaNova kliplari hamda UzbekFilmsHD'dagi badiiy filmlar. Content ID kadr bo'yicha da'vo qo'yishi mumkin (monetizatsiya yo'qolishi yoki bloklash). Kamaytirish yo'li: YouTube'ga avval **"Unlisted"** qilib yuklab, Copyright tekshiruvini kutish; da'vo chiqsa, o'sha parchani almashtirish.

| Manba | Kanal | Parcha | Jami, s | Xavf |
|---|---|---|---|---|
"""+''.join(f"| [{SRC[k][2].replace('|','/')[:70]}]({url(k)}) | {SRC[k][1]} | {u[0]} | {u[1]:.1f} | {risk(k)} |\n" for k,u in top))
sz=lambda k:subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',f"../../dl/{SRC[k][0]}.mp4"],capture_output=True,text=True).stdout.strip()
open(out+'YouTube_Download_Report.md','w').write(f"""# YouTube yuklab olish hisoboti

- **Usul:** foydalanuvchi ko'rsatgan `loader.to` saytining veb-shakli (MP4). Qidiruv YouTube'ning ochiq qidiruv sahifasida qilindi.
- Kirish paroli, cookie, yosh yoki hudud cheklovini aylanib o'tish ishlatilmagan.
- loader.to YouTube'ning o'z vositasi emas. YouTube shartlari ruxsatsiz yuklab olishni cheklaydi, shuning uchun bu usul bo'yicha tavakkal foydalanuvchida.
- Sifat manbaga bog'liq: eski videolar 200–480p, ular kattalashtirilgan.
- «Yigitlar» filmining yuklanishi oxirida uzildi (67 daqiqasi ochiladi); undan faqat bitta qisqa lavha olingan.
- Yuklab olingan, lekin ishlatilmagan: farzandlarining yuzi ko'ringan videolar (nYGtjoWw46M, 8q87n4Chu_w, cUTDl8H7Fvo) va kerak bo'lmagan konsertlar.

| Video | O'lcham | Ishlatilgan joylar soni |
|---|---|---|
"""+''.join(f"| [{SRC[k][2].replace('|','/')[:70]}]({url(k)}) | {sz(k)} | {len(u[2])} |\n" for k,u in use.items()))
open(out+'Missing_Authentic_Footage.md','w').write("""# Topilmagan haqiqiy kadrlar

| Vaqt | Matn | Nima topilmadi | O'rniga nima berildi |
|---|---|---|---|
| 1:02–1:07 | 1985-yil, Toshkent | Bolalik kadrlari | Sana grafikasi, «Qo'g'irchoq» klipidagi Toshkent manzarasi |
| 1:47–1:57 | 2003–2007, institut | O'qish davri yoki diplom kadri | Sana va vaqt chizig'i, «Bo'rilar» filmlari fonida |
| 2:27–2:29 | «Sen ketma» filmi | Film kadri | Shu nomli qo'shiq ijrosi; ekranda "Kadrda qo'shiq ijrosi" deb yozilgan |
| 2:37–2:39 | «Vahshiy» filmi | To'liq film | Filmning rasmiy saundtrek klipidagi lavhalar |
| 3:18–3:21, 3:34–3:48 | 44 mln, 300 mln, yarim milliard | Raqamlarni tasdiqlovchi hujjat | Matndagi raqamlar bilan grafika |
| 4:39–4:50, 5:26–5:35 | Ikki o'g'li | Ataylab ishlatilmadi: bolalarning yuzi ko'rsatilmadi | Ism va sana kartalari |
| 4:55–5:03, 5:41–5:47 | Maktub | Asl post skrinshoti | Grafik xat, matni ovozdan olingan |
| 5:57–6:10 | 2018-yilgi ro'yxat | 2018-yil nashri | Asia-Plus maqolasi skrinshoti |
| 6:10–6:14 | Moskva, 2017 | Sanasi aniq 2017 kadr | Moskvadagi haqiqiy konsert; u YouTube'ga taxminan 10 yil oldin, ya'ni 2017-yildan ilgari qo'yilgan ko'rinadi, shuning uchun ekranda yil yozilmagan |
| 6:17–6:22 | Yekaterinburg, Samara, Sankt-Peterburg | Bu shaharlardagi konsertlar | Original xarita |
| 7:04–7:16 | «Nihol», «E'tirof», «Do'stlik» | Topshirish marosimlari | Uning klip va konsertlari, mukofotlar ro'yxati. 2011-yil uchun M&TVA marosimi |
| 7:16–7:26 | Xizmat ko'rsatgan artist | Topshirish videosi | Grafika va afisha.uz sarlavhasi |

M&TVA 2011 kadridagi qizil kamzulli kishi Shohruhxon ekani yuzidan aniqlandi, videoda ismi yozilmagan.
""")
shutil.copy('Subtitles.srt',out);print(st);print([(SRC[k][1],k,round(u[1],1)) for k,u in top[:8]])
