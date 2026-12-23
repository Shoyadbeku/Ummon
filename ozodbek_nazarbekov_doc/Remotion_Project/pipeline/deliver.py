"""CSV / TXT / MD hisobotlar storyboard.json dan yaratiladi."""
import json,csv,os,shutil,subprocess,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));out=sys.argv[1].rstrip('/')+'/';os.makedirs(out,exist_ok=True)
D=json.load(open('../src/storyboard.json'));S=D['shots'];SRC=D['sources'];WD=json.load(open('words.json'))['w']
said=lambda a,b:' '.join(w['w'] for w in WD if w['a']<b-.05 and w['b']>a+.05)
tc=lambda x:f"{int(x//3600):02d}:{int(x%3600//60):02d}:{x%60:05.2f}"
url=lambda k:f"https://www.youtube.com/watch?v={SRC[k][0]}"
HIGH='PAR R98 RBN RET YUR XOR UMI FAR YIG OSB Z25 KEL C09 C10 C11 MX'.split();LOW='VGI OPR VIS INS PRF UST SRU SCR'.split()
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
    if s['src']=='Split':
        for e in D['extra']:row(e['src'],e['ss'],s['t0'],s['t1'],s['label'],False)
    elif key(s):row(key(s),s['ss'],s['t0'],s['t1'],s['label'] or 'VIDEO MANBALARI sahnasi',s['kind']!='video')
w=W('Authentic_Media_Sources.csv');w.writerow('person_or_event source_url media_type authenticity_evidence license_or_right used_at'.split())
for k in use:w.writerow([SRC[k][2],url(k),'video (YouTube)' if k not in('ALB','SHB','USA','VIS','SHH') else 'surat/slayd-shou (YouTube)',SRC[k][3],lic(k),'; '.join(use[k][2])])
w.writerow(["O'zbekiston viloyatlari xaritasi",'https://www.naturalearthdata.com/','vektor xarita','Natural Earth admin-1','Public domain','; '.join(f"{tc(s['t0'])}-{tc(s['t1'])}" for s in S if s['src']=='MapUz')])
CH=[(0,'Kirish')]+[(s['t0'],f"{s['props']['n']}-fakt: "+' '.join(s['props']['title'])) for s in S if s['src']=='Chapter']+[(436.65,'Xulosa'),(479.6,'Video manbalari')]
with open(out+'YouTube_Description_Sources.txt','w') as f:
    f.write("Ozodbek Nazarbekov haqida ko'pchilik bilmaydigan 10 ta fakt: Shahrixondagi bolalikdan bir oylik konsert rekordi, vazirlik va professorlikkacha.\n\nBOBLAR\n"+''.join(f"{int(t//60)}:{int(t%60):02d} {n}\n" for t,n in CH)+"\nVIDEO MANBALARI / FOOTAGE SOURCES\n")
    for k in use:f.write(f"• {SRC[k][2]} — {SRC[k][1]}\n  {url(k)}\n")
    f.write("\nXarita: Natural Earth (public domain). Musiqa va tovush effektlari: original sintez.\nInstitut binosi kadrlari 2007-yilniki emas, bugungi institut haqidagi hujjatli filmdan.\nVideo sharhlovchi-ma'rifiy maqsadda tayyorlangan. Parchalarning mualliflik huquqi o'z egalariga tegishli.\n")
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

**Eng xavfli guruh:** RizaNova kliplari, NevoFilms filmlari, ZO'R TV konserti va rasmiy kanaldagi 2009–2011 konsertlar. Content ID kadr bo'yicha da'vo qo'yishi mumkin (monetizatsiya yo'qolishi yoki bloklash). Kamaytirish yo'li: YouTube'ga avval **"Unlisted"** qilib yuklab, Copyright tekshiruvini kutish; da'vo chiqsa, o'sha parchani almashtirish.

| Manba | Kanal | Parcha | Jami, s | Xavf |
|---|---|---|---|---|
"""+''.join(f"| [{SRC[k][2].replace('|','/')[:70]}]({url(k)}) | {SRC[k][1]} | {u[0]} | {u[1]:.1f} | {risk(k)} |\n" for k,u in top))
sz=lambda k:subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',f"../../dl/{SRC[k][0]}.mp4"],capture_output=True,text=True).stdout.strip()
open(out+'YouTube_Download_Report.md','w').write(f"""# YouTube yuklab olish hisoboti

- **Usul:** foydalanuvchi ko'rsatgan `loader.to` saytining veb-shakli (MP4). Qidiruv va metama'lumot uchun `yt-dlp` qidiruvi ishlatildi, yuklash uchun emas.
- Kirish paroli, cookie, yosh yoki hudud cheklovini aylanib o'tish ishlatilmagan.
- loader.to YouTube'ning o'z vositasi emas. YouTube shartlari ruxsatsiz yuklab olishni cheklaydi, shuning uchun bu usul bo'yicha tavakkal foydalanuvchida.
- Sifat manbaga bog'liq: eski arxivlar 360–480p, ular kattalashtirilgan.
- Rad etilganlar: AI bilan yaratilgan (DIej24wT-x0, r_pmn6yLi0c), boshqa odam yoki mavzu ko'ringan (fquIcPnoljM, ri8lBsK9ic8, BlnCY5UWLoc, Wz49Wl1IZmQ) va shaxsiy oilaviy lavhalar.

| Video | O'lcham | Ishlatilgan joylar soni |
|---|---|---|
"""+''.join(f"| [{SRC[k][2].replace('|','/')[:70]}]({url(k)}) | {sz(k)} | {len(u[2])} |\n" for k,u in use.items()))
open(out+'Missing_Authentic_Footage.md','w').write("""# Topilmagan haqiqiy kadrlar

| Vaqt | Matn | Nima topilmadi | O'rniga nima berildi |
|---|---|---|---|
| 0:57–1:13 | 1974-yil, bolalik, ishchi oila | Bolalik va ota-ona uyi kadrlari | Sana grafikasi, xarita, Shahrixon shahri (2017), o'zi o'qigan maktab, o'z intervyusi |
| 1:14–1:39 | 2007-yil, Mannon Uyg'ur nomidagi institut | Diplom yoki o'sha yilgi institut kadri | Institut vorisi haqidagi film; ekranda "bugungi institut" deb yozilgan |
| 1:44–1:48 | 1994-yil, ijod boshlanishi | Aynan 1994-yil videosi | Kanal 1995-yil deb ko'rsatgan "Salom yoshlar" kadri va sana grafikasi |
| 2:06–2:12 | "O'zbeknavo" birlashmasi | Birlashmaning o'zi haqidagi video | 2002-yilgi "Xotira" sahnasi (2:09 dan keyin 2009-yilgi konsert) |
| 3:20–3:31 | Albomlar | "Yuragimdan kuylaganim sen"dan boshqa muqovalar | Original grafik kartalar (haqiqiy muqova emas) |
| 4:02–4:10 | Barcha viloyatlardagi konsertlar | Har bir viloyatdan sanasi aniq kadr | Xarita va stadiondagi ijro (viloyati videoda ko'rsatilmagan) |
| 6:12–6:25 | 2007, 2010, 2012 unvonlari | O'sha topshirish marosimlari | 2010 va 2011-yil konsert kadrlari va mukofotlar ro'yxati |
| 6:34–6:38 | Qirg'iziston xalq artisti | Topshirish marosimi videosi | O'shdagi kutib olish (alohida tashrif) va Daryo xabaridagi surat |
| 6:40–6:47 | 2025-yil unvoni | Topshirish marosimi | Uning suratlari va yozuv |
| 6:52–7:10 | Oila va besh farzand | Ataylab ishlatilmadi | Original grafika: matn uning oilasini asrashini aytadi |
""")
shutil.copy('Subtitles.srt',out);print(st);print([(SRC[k][1],k,round(u[1],1)) for k,u in top[:8]])
