"""Subtitles.srt, Storyboard.md, Media_Sources.md ni yagona manbadan yozadi."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
from timeline import S,X,END
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../')
SUB="""0.00|3.10|Uning birinchi mashinasi oddiy Jiguli bo‘lgan.
3.34|8.40|25 yoshida esa u o‘zining birinchi million dollarini ishlab topdi.
8.52|11.50|Munisa Rizayeva 1986-yil
11.56|14.30|21-oktabrda Toshkentda tug‘ilgan.
14.44|18.15|U “Ko‘zlarim yana”, “Aha-oho”, “Hollywood”,
18.22|21.80|“Sekin-asta” va “Ey samo” qo‘shiqlari bilan tanilgan.
21.94|24.95|U beshta tilni biladi va prokurorning nevarasi.
25.06|27.90|Ko‘pchilik uni faqat qo‘shiqchi deb biladi.
28.02|31.60|Lekin u Angliyadagi nufuzli universitetda ikkinchi mutaxassislik
31.65|35.80|sifatida mehmonxona biznesi va turizmni o‘qigan.
35.92|39.70|Bugun esa Toshkentda o‘z mehmonxonasiga egalik qiladi.
39.88|42.10|Biroq avvallari hammasi boshqacha edi.
42.20|44.65|U to‘ylarga 600 dollarga borgan.
44.76|47.85|Shundan o‘ziga bor-yo‘g‘i 150 dollar qolgan.
48.00|50.50|Chunki jamoasida 10 kishi ishlagan.
50.62|53.50|Yillar o‘tib esa undan: “Birinchi millioningizni
53.55|56.35|nechi yoshda topgansiz?” deb so‘rashdi.
56.48|59.10|U: “25 yoshimda”, deb javob berdi.
59.30|62.70|“San’at orqali millioner bo‘lish mumkinmi?” degan savolga esa
62.80|66.00|ishonch bilan: “Ha, albatta”, dedi.
66.28|71.25|2023-yilda uning 1 million dollar sarflangan “yil to‘yi” bo‘lib o‘tdi.
71.42|74.20|Barcha xarajatlarni kuyovning o‘zi qopladi.
74.34|77.80|Munisa esa kelinlik ko‘ylagi, hatto pardozi uchun ham
77.88|79.10|cho‘ntagidan pul sarflamadi.
79.16|82.80|2024-yil 24-noyabrda
82.88|86.00|u ilk bor ona bo‘ldi va o‘g‘il ko‘rdi.
86.12|88.00|U o‘zi haqida shunday degandi:
88.10|92.40|“Iltimos, bizni Jennifer Lopez yoki Shakira bilan solishtirmanglar.
92.50|94.05|Men hech kimga o‘xshamayman,
94.12|96.10|Munisa Rizayeva bo‘lib qolaman”.
96.22|100.95|Sizningcha, Munisa Rizayeva o‘zbek estradasining eng boy xonandasimi?
101.04|102.30|Izohlarda yozing."""
SUB=[l.split('|') for l in SUB.split('\n')]
tc=lambda x:'%02d:%02d:%02d,%03d'%(int(x)//3600,int(x)//60%60,int(x)%60,round(x*1000)%1000)
open(O+'Subtitles.srt','w').write('\n'.join(f'{i+1}\n{tc(float(a))} --> {tc(float(b))}\n{t}\n' for i,(a,b,t) in enumerate(SUB)))
V={'V_hook':'Jiguli kadrga uchib kiradi, ortida Munisa va ulkan “BIRINCHI” — “MASHINASI?”','V_jig':'Jiguli osmondan tushib, prujinasida silkinadi; chang, ulkan “JIGULI”','V_age':'Motiv boshlanadi: spidometr strelkasi 0 → 25 yosh','V_mil':'Jiguli yo‘lda, odometr 0 → 1 000 000, pul yomg‘iri','V_birth':'Tug‘ilgan sana avtomobil odometri darchalarida: 1986 / 21 / OKTABR','V_radio':'5 klip karta bo‘lib yelpig‘ichdek ochiladi','V_lang':'5 tilda salom pufaklari','V_law':'Tarozi va “NEVARASI” muhri','V_fly':'“LEKIN…” → xaritada Toshkent–London parvozi','V_dip':'Diplom yozilyapti, imzo, “2” muhri','V_hotel':'Mehmonxona derazalari pastdan yuqoriga yonadi, kalit tushadi','V_rew':'VHS orqaga o‘rash: spidometr 1M dan 0 ga tushadi','V_600':'To‘y konverti: oltita 100 lik chiqadi','V_150':'Pullar birma-bir uchib ketadi: 600 → 150','V_team':'Musiqachilar birma-bir paydo bo‘ladi 1 → 10, har biriga tanga ketadi','V_split':'Diagonal split-screen: savol beruvchi va Munisa','V_ask':'To‘rt mikrofon va ulkan “?”','V_art':'Notalar oltin chiziqdan o‘tib tangaga aylanadi','V_yes':'Yashil portlash “HA! ALBATTA”','V_bill':'To‘y cheki chiqadi, “KUYOV TO‘LADI” muhri','V_wallet':'Pushti sumka va “0 $”','V_cal':'Taqvim kunlari o‘chib boradi, 24-noyabrga zoom','V_boy':'Aravacha va ko‘k sharlar','V_vs':'“ILTIMOS…” → ikki afisha (shartli siluet), qizil X','V_looks':'To‘rt xil obraz bir ekranda','V_queen':'Tojli obraz, “MUNISA RIZAYEVA BO‘LIB QOLAMAN”','V_rich':'Spidometr MAX yonida titraydi: “ENG BOY XONANDASIMI?”'}
C={'j1':'Sariq Jiguli yonboshdan, “ODDIY”','m1':'Suhbatdosh va uy ichi, “ISHLAB TOPDI”','k1':'Ism bosh ortida (matting)','t1':'Toshkent dron kadri','s1':'“Ko‘zlarim yana” klipi + avtomagnitola','s2':'Jonli ijro + magnitola “AHA-OHO”','s3':'“Hollywood” klipi + magnitola','s4':'“Sekin-asta” klipi + magnitola','s5':'“Ey samo” klipi + magnitola','l1':'Jonli ijro, “KO‘PCHILIK”','l2':'Mikrofon bilan yaqin plan, “FAQAT QO‘SHIQCHI?”','u1':'London, Tower Bridge','ho1':'Mehmonxona xonasi (illyustrativ)','tu1':'Mehmonxona bog‘i (illyustrativ)','t2':'Tungi Toshkent, “BUGUN”','w1':'To‘ydagi haqiqiy eski ijro','y1':'Televizorlar devori — vaqt o‘tishi','i2':'“25” bosh ortida, “YOSHIMDA”','g1':'Ishonchli nigoh','wd1':'To‘y zali, odometr 2023','wd2':'Kelin, “1 000 000 $”','wd3':'Kelin, “YIL TO‘YI”','wd4':'Kuyov','b1':'Kelinlik ko‘ylagi','b2':'Fata ostidagi yaqin plan','mb1':'Munisa farzandi bilan (chaqaloq yuzi ko‘rinmaydi)','i3':'Suhbatda qo‘l ishorasi','f1':'Hayratli nigoh, “SIZNINGCHA?”','c1':'“Izohlarda yozing!” izoh oynasi'}
m=lambda x:'%d:%05.2f'%(int(x)//60,x%60)
r=['# Storyboard','','**Motiv:** Jiguli paneli. Spidometr, odometr va magnitola butun hikoyani olib yuradi: strelka 25 yoshda ko‘tariladi, “avvallari” deganda 0 ga qaytadi, oxirgi savolda MAX yonida titraydi.','',f'{len(S)} kadr, o‘rtacha {END/len(S):.2f} s. Shundan {sum(s[1].startswith("V_") for s in S)} tasi noldan chizilgan maxsus sahna.','','| Vaqt | Ovozda | Kadr | O‘tish |','|---|---|---|---|']
for i,s in enumerate(S):
    e=S[i+1][0] if i+1<len(S) else END;mid=(s[0]+e)/2;t=min(SUB,key=lambda q:0 if float(q[0])<=mid<=float(q[1]) else min(abs(mid-float(q[0])),abs(mid-float(q[1]))))[2]
    r.append(f'| {m(s[0])}–{m(e)} | {t} | {V.get(s[1]) or C[s[1]]} | {s[7]} |')
open(O+'Storyboard.md','w').write('\n'.join(r)+'\n')
M={'ulxmo6lmVxU':('Munisa Rizayeva','Sekin-asta'),'4whXArgQAU8':('Munisa Rizayeva','Hollywood'),'aR07an7Pl1c':('Munisa Rizayeva','Oka'),'Tg28luiQ_7Q':('Munisa Rizayeva','Jonim bolam'),'xoNQccKXG4o':('Munisa Rizayeva','Ko‘zlarim yana'),'b0uRYNFdLaQ':('Munisa Rizayeva','Ey samo'),'JIQBTRjSY3E':('Munisa Rizayeva','Live 2022'),'8ZIw539zbXs':('Munisa Rizayeva','Yangi yil ertagi 2018'),'UUYJRCBMB7E':('Jahongir Latipov','Munisa Rizayeva bilan intervyu'),'eG9FwQXCLS0':('UZGLOBAL TV','To‘y'),'kFnZtKb5Bso':('Daryo Lifestyle','To‘y reportaji'),'g_ITNKED5KE':('Shou biznes','Jonli ijro, Farg‘onadagi to‘y'),'5lzGAix7szY':('За рулем','VAZ-2101'),'pjmolZkBcVk':('Drone Uz','Night Tashkent City'),'cdKx1Zv3YKs':('Jade and Jase','Luxury Hotel Reel'),'G5V4wBjR880':('Drone Snap','London 4K')}
U={}
for s in S:
    if s[2]:U.setdefault(s[2],[]).append(f'{m(s[0])} ({s[1]}, manbada {s[3]:.1f} s)')
H={'x_int':'0:51.95','x_her':'0:51.95','x_closet':'0:39.80','x_l1':'1:32.45','x_l2':'1:32.45','x_l3':'1:32.45','x_l4':'1:32.45'}
for x in X:U.setdefault(x[1],[]).append(f'{H[x[0]]} ({x[0]}, manbada {x[2]:.1f} s)')
for k,t in(('5lzGAix7szY','0:00, 0:02, 0:05 (Jiguli kesimi)'),('aR07an7Pl1c','0:00 (hook kesimi)'),('8ZIw539zbXs','1:34 (tojli kesim, video muqovasi)')):U.setdefault(k,[]).append(t)
miss=[k for k in U if k not in M];assert not miss,miss
r=['# Media manbalari','','## ⚠️ Huquq holati — avval shuni o‘qing','','Kadrlar YouTube’dan (loader.to orqali) olingan. Ularda Creative Commons litsenziyasi topilmadi, ya’ni **standart YouTube litsenziyasi** amal qiladi. **Mualliflardan ruxsat olinmagan.** Qisqa parchalar, qayta montaj va original grafika adolatli foydalanish ehtimolini oshiradi, lekin kafolat bermaydi: Content ID yoki shikoyat bo‘lishi mumkin. Tijoriy e’londan oldin pastdagi kanallardan ruxsat so‘rang.','','Kliplarning asl ovozi ishlatilmagan.','','## Video','','| Kanal | Video | Havola | Qayerda |','|---|---|---|---|']
for k,u in U.items():r.append(f'| {M[k][0]} | {M[k][1]} | https://www.youtube.com/watch?v={k} | {"; ".join(u)} |')
r+=['','Mehmonxona kadrlari (0:33–0:35.9) Munisaning mehmonxonasi emas, ekranda “Illyustrativ kadr” deb yozilgan. Jiguli ham uning shaxsiy mashinasi emas, shu rusumdagi avtomobil.','','## Audio','','| Nima | Manba | Huquq |','|---|---|---|','| Ovoz | Siz yuborgan mp3 | Sizniki |','| Musiqa va barcha effektlar | `audio/score.py` da noldan sintez qilingan | Uchinchi tomon materiali yo‘q |','','## Grafika va shrift','','- Spidometr, magnitola, pul, diplom, chek va boshqalar: kodda chizilgan (pul haqiqiy banknota nusxasi emas).','- Xarita: Natural Earth (`world-atlas`), ochiq mulk.','- Shriftlar: Anton, Montserrat (SIL OFL).','- Jennifer Lopez va Shakira: rasm ishlatilmagan, shartli siluet va ism.']
open(O+'Media_Sources.md','w').write('\n'.join(r)+'\n');print(len(SUB),len(U))
