"""Hujjatlarni timeline'dan avtomatik yaratadi: python3 tools/docs.py"""
import json,csv,os
H=os.path.dirname(os.path.abspath(__file__))+'/..';O=H+'/..'
L=lambda n:json.load(open(f'{H}/src/data/{n}.json'))
D=L('shots');SH=D['shots'];C={c['id']:c for c in L('cuts')};M=L('sources');SENT=L('sent')
tc=lambda t:f'{int(t//60):02d}:{t%60:05.2f}'
u=lambda i,t=None:f'https://www.youtube.com/watch?v={i}'+(f'&t={int(t)}s' if t is not None else '')
AUTH={'Q2bzWLpeLMU':'Fotolar kompilyatsiyasi: asl muallif ko‘rsatilmagan, shaxslar voice-over konteksti bilan mos (o‘rtacha ishonch)','Ka7NrGn7tds':'Asl klip, uchinchi tomon yuklagan; ekranda «Майя – Потерялись» yozuvi bor (yuqori)','Alyz7Mgr4-M':'Asl klip, uchinchi tomon yuklagan (yuqori)','pOJbyWuwqlI':'Lola klipining 2-qismi, RizaNovaUZ kanali (yuqori)','0Tm0i9QQEH0':'2011-yilgi konsert yozuvi, RizaNovaUZ (yuqori)','ywv2wnT-8ww':'Umumiy shahar kadri: Moskva 2001, xonandaning o‘zi kadrda YO‘Q','wMHA1oDpBD0':'Umumiy shahar kadri: London 1999, xonandaning o‘zi kadrda YO‘Q','B9OnWindzhg':'Festival rasmiy kanali; 2025-yil kadrlari (2026 emas) – ekranda yozilgan','jsD0a7T98JQ':'Shahzoda bilan intervyu, kanal yuklamasi (yuqori)','VOgFZfRVaww':'Rasmiy John Lennon kanali (yuqori)'}
OFF={'Lola','UNICEF Uzbekistan','johnlennon','Berlin Music Video Awards','Tashkent Law','ZO‘R TV',"ZO'R TV"}
HIGH={'VOgFZfRVaww':'YUQORI – yirik huquq egasi, Content ID ehtimoli katta','L_lriWFWdks':'YUQORI – to‘liq film huquq egasi','QOX-WAZZxsI':'YUQORI – to‘liq film huquq egasi','iF65KCovDj0':'YUQORI – to‘liq film huquq egasi','B9OnWindzhg':'O‘RTA','ywv2wnT-8ww':'O‘RTA – xususiy shaxs videosi, ruxsat so‘rash oson','wMHA1oDpBD0':'O‘RTA – xususiy shaxs videosi, ruxsat so‘rash oson'}
rows=[];tot={}
for s in SH:
    for i,k in enumerate(s['c']):
        c=C.get(f"{s['id']}_{i}")
        if not c:continue
        d=s['e']-s['t'];seg=c.get('segs') or [[c['st'],c['dur']]];src=c['src'];tot.setdefault(src,[0,0]);tot[src][0]+=d;tot[src][1]+=1
        rows.append([u(src),M[src].get('channel',''),M[src].get('title',''),' + '.join(f'{tc(a)}–{tc(a+b)}' for a,b in seg),f"{tc(s['t'])}–{tc(s['e'])}",round(d,2),AUTH.get(src,'Rasmiy/asl kanal (yuqori)' if M[src].get('channel') in OFF else 'Asl manbadan kanal yuklamasi (yuqori)'),'Standart YouTube litsenziyasi (sahifada Creative Commons ko‘rsatilmagan); huquq egasidan ruxsat olinmagan; fair use – baholash Fair_Use_Assessment.md da','loader.to veb-interfeysi',s['label'],s['id']])
def wr(n,h,r):
    with open(f'{O}/{n}','w',newline='',encoding='utf-8-sig') as f:w=csv.writer(f);w.writerow(h);w.writerows(r)
wr('YouTube_Footage_Sources.csv',['URL','Kanal','Sarlavha','Manbadagi vaqt','Yakuniy videodagi vaqt','Davomiylik (s)','Haqiqiylik','Litsenziya / fair use','Yuklash usuli','Ekrandagi manba yozuvi','Sahna'],rows)
say=lambda s:' '.join(a[0] for q in SENT for a in q['w'] if s['t']-.12<=a[1]<s['e']-.12)
GR={'sealed':'10 ta muhrlangan karta','vinyl':'Vinil plastinka','family':'Oila shajarasi (belgi + ism)','relation':'Qarindoshlik sxemasi','mapru':'Xarita: Rossiya / Moskva–Toshkent','mapuz':'O‘zbekiston xaritasi ichida klip','balance':'Tarozi: musiqa va huquq','diploma':'Illyustrativ diplom (asl emas deb yozilgan)','pillars':'Ikki ustun: iste’dod va ta’lim','names':'Ism kartalari (bolalar tasvirisiz)','house':'Uy va ro‘zg‘or grafikasi','permit':'Illyustrativ ruxsat hujjati (asl emas deb yozilgan)','globe':'Globus','licence':'Illyustrativ litsenziya + shtamp','doc':'Haqiqiy maqola skrinshoti, sariq marker','news':'Dunyo xaritasi','ytgone':'YouTube to‘ri: videolar yo‘qoladi/qaytadi','paths':'Ikki yo‘l ajralib qo‘shiladi','trophies':'Uch kubok','order':'Haqiqiy foto: orden topshirilishi','nominee':'berlinmva.com sahifasi + karta','quiz':'A/B/C kartalar','comment':'Izoh yozilmoqda','mystery':'Siluetlar','subscribe':'Obuna/layk animatsiyasi','credits':'VIDEO MANBALARI','full':'To‘liq ekran klip','shatter':'Kadr shisha kabi sinadi','title':'2.5D sarlavha','wall':'Video devor, silkinish','duel':'Olqish/tanqid bo‘lingan ekran','filmcard':'Xlopushka-titr','song':'Musiqa pleyeri','wipe':'Oq-qoradan rangga','ten':'«10 FAKT» odometr','chap':'Fakt kartasi','split2':'Ikki portret yonma-yon','calendar':'Kalendar','photo':'Polaroid foto','mon':'Arxiv kadr monitor ichida','flip':'LOLA → MAYYA harflari','tv':'Retro televizor','stamp':'Shtamp','filmstrip':'Kinolenta','cinema':'Kinozal siluetlari','player':'Pleyer va hisoblagich','darkstage':'Sahna chirog‘i o‘chadi','curtain':'Parda yopiladi','tear':'Foto yirtiladi','bars':'Panjara tushadi','rewind':'Yillar orqaga','question':'Savol'}
wr('Storyboard.csv',['#','Sahna','Boshlanish','Tugash','Davomiylik (s)','Ovozdagi matn','Vizual','O‘tish','Ekrandagi matn','Manba'],[[n+1,s['id'],tc(s['t']),tc(s['e']),round(s['e']-s['t'],2),say(s),GR.get(s['kind'],s['kind']),s['tr'],' / '.join(x[0] for x in s['x']),s['label'] or 'Original grafika'] for n,s in enumerate(SH)])
A=[]
W=[('Podrobno.uz maqola skrinshoti','https://podrobno.uz/','Litsenziya haqidagi 14.07.2015 xabar','k5','Sahifa brauzerda ochib olingan; reklama kesilgan'),('RFE/RL maqola skrinshoti','https://www.rferl.org/','«How One Singer Is Taking On Censorship In Uzbekistan», 24.11.2019','l8','Sahifa brauzerda ochib olingan'),('Anhor.uz fotosurati','https://anhor.uz/','«Do‘stlik» ordeni topshirilishi, 2025','n4','Maqola fotosurati; fotograf maqolada ko‘rsatilmagan'),('BMVA 2026 nominantlar sahifasi','https://www.berlinmva.com/','Best Concept ro‘yxati: Lola – O’zicha | Alina Pasok','n8','Sahifa brauzerda ochib olingan'),('Natural Earth xaritasi (world-atlas)','https://www.naturalearthdata.com/','Xarita chegaralari','b6,b7,b9,g9,k6','Public domain')]
X={s['id']:s for s in SH}
urls=json.load(open(H+'/src/data/pages.json')) if os.path.exists(H+'/src/data/pages.json') else {}
for t,l,d,ids,n in W:A.append(['Veb/hujjat',t,urls.get(t,l),d,', '.join(tc(X[i]['t']) for i in ids.split(',')),n,'Mualliflik huquqi manbaga tegishli; iqtibos sifatida' if 'Natural' not in t else 'Public domain'])
for i,(d,n) in sorted(tot.items(),key=lambda a:-a[1][0]):A.append(['YouTube video',M[i].get('title',''),u(i),f"Kanal: {M[i].get('channel','')}; {n} sahna, jami {d:.1f} s",', '.join(tc(s['t']) for s in SH if any(k[0]==i for k in s['c'])),AUTH.get(i,'Asl manba'),'Standart YouTube litsenziyasi'])
A.append(['Original','Musiqa va SFX','audio/score.py','Noldan sintez qilingan','butun video','Namuna (sample) ishlatilmagan','Original']);A.append(['Shrift','Anton, Montserrat, Playfair Display','https://fontsource.org/','','butun video','','SIL OFL 1.1'])
wr('Authentic_Media_Sources.csv',['Turi','Nomi','URL','Mazmuni','Yakuniy vaqt','Haqiqiylik izohi','Litsenziya'],A)
with open(O+'/YouTube_Description_Sources.txt','w') as f:
    f.write('LOLA YO‘LDOSHEVA: 10 TA HAYRATLANARLI FAKT\n\nLola Yo‘ldosheva haqida ko‘pchilik bilmagan o‘nta fakt: oilasi, «Mayya» taxallusi, huquqshunoslik diplomi, kino, litsenziya mojarosi, senzura haqidagi klip va jahon miqyosidagi nominatsiya.\n\nQaysi fakt sizni eng ko‘p ajablantirdi? Izohda yozing!\n\n⏱ BO‘LIMLAR\n00:00 Kirish\n')
    for s in SH:
        if s['kind']=='chap':f.write(f"{int(s['t']//60):02d}:{int(s['t']%60):02d} {s['p']['n']}-fakt: {(s['p']['a'].capitalize()+' '+s['p']['b'].lower()).replace('shahzoda','Shahzoda').replace('rossiya','Rossiya')}\n")
    f.write('\n🎬 VIDEO MANBALARI\n')
    for i,(d,n) in sorted(tot.items(),key=lambda a:-a[1][0]):f.write(f"• {M[i].get('channel','').strip()} — {M[i].get('title','')}: {u(i)}\n")
    f.write('\n📰 MAQOLA VA RASMLAR\n'+''.join(f"• {t}: {urls.get(t,l)}\n" for t,l,*_ in W)+'\nVideo va rasmlar huquqi o‘z egalariga tegishli; ular sharh va ma’lumot berish maqsadida qisqa parchalarda ishlatilgan. Huquq egasi bo‘lsangiz va e’tirozingiz bo‘lsa, biz bilan bog‘laning.\nMusiqa va ovoz effektlari shu video uchun original yaratilgan.\n\n#LolaYoldosheva #OzbekEstradasi #10Fakt\n')
with open(O+'/Fair_Use_Assessment.md','w') as f:
    f.write('''# Fair use baholash

**Muhim:** bu yuridik xulosa emas. Hech bir huquq egasidan yozma ruxsat olinmagan. Fair use avtomatik ruxsat bermaydi: YouTube Content ID yoki huquq egasi baribir da’vo qo‘yishi mumkin. O‘zbekiston qonunchiligida «fair use» emas, iqtibos keltirish istisnolari amal qiladi.

## Umumiy omillar
| Omil | Baho |
|---|---|
| Maqsad | Sharhli, ma’lumot beruvchi video; har parcha aytilgan jumlani ko‘rsatadi. Ijobiy, lekin kanal monetizatsiya qilinsa tijoriy maqsad salbiy ta’sir qiladi |
| Asar turi | Ko‘pi ijodiy asar (klip, film) – salbiy |
| Hajm | Har parcha qisqa, asl ovozi o‘chirilgan, ustiga original ovoz, matn, grafika qo‘yilgan – ijobiy |
| Bozorga ta’sir | Klip yoki film o‘rnini bosmaydi – ijobiy |

## Manbalar bo‘yicha
Ekran vaqti – sahna davomiyligi yig‘indisi (video devor va to‘rlarda kichik oynalar ham to‘liq hisoblangan).

| Manba | Kanal | Sahna | Ekran vaqti | Xavf |
|---|---|---|---|---|
''')
    for i,(d,n) in sorted(tot.items(),key=lambda a:-a[1][0]):f.write(f"| [{M[i].get('title','').replace('|','/')}]({u(i)}) | {M[i].get('channel','').strip()} | {n} | {d:.0f} s | {HIGH.get(i,'O‘RTA–YUQORI – ko‘p ishlatilgan rasmiy klip' if d>25 else 'O‘RTA')} |\n")
    f.write('''
## Tavsiya
1. Avval videoni YouTube’ga «Unlisted» qilib yuklang va «Checks» bo‘limida mualliflik tekshiruvini kuting.
2. Lola kanali, UzbekFilmsHD va Uzbekkino’dan yozma ruxsat so‘rang: eng ko‘p material shulardan.
3. «Imagine» sahnalariga da’vo tushsa, 03:59–04:02 va 04:11 atrofidagi Lennon kadrlarini almashtirish oson (sahnalar g3, g7).
''')
print(len(rows),'parcha',len(tot),'manba');print(sorted(((round(d),i) for i,(d,n) in tot.items()),reverse=1)[:6])
