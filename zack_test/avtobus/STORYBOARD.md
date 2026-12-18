# Avtobusga ulgurmaslik — Zack D. Films uslubida (32.5 s + 2.5 s logo, 9:16, 24 fps)

Ovoz: foydalanuvchi yuklagan wav (`koinotdagi_ovoz_quyosh_aslida_qancha_jarang_studio_42.wav`, 32.5 s). Fayl nomi koinot/quyosh
haqida, lekin Whisper (`medium`, `language="uz"`, so'z vaqtlari, `words.json`) bilan o'girilganda matn **avtobusga ulgurmaslik**
haqida chiqdi — sahna ovoz matniga qurildi. Har kesish so'z vaqtiga bog'langan (kadr = round(t·24)+1). Subtitr yo'q.

Matn: «Agar avtobusga ulgurish uchun yugursangiz-u, u ketib qolsa, ko'pchilik sekinlashib, go'yo shunchaki yugurib mashq
qilayotgandek ko'rsatadi. Bu xato. Bilasizmi, haydovchi sizni ko'zgudan ko'rib bo'lgan. Buning uchun uchta qadam bor.
Birinchisi, yugurishda davom eting. Avtobusga umuman qaramang. Ikkinchisi, undan oldinroq keyingi bekatga yetib boling.
U yerda turing, biroz cho'zilib badantarbiya qiling. Uchinchisi, avtobusni o'zingiz haydang. Haydovchini bekatda qoldirib
keting. Ko'zguga aslo qaramang. Endi shunchaki yugurib mashq qilayotgandek ko'rinishga urinadigan odam u bo'ladi.»

Qahramonlar: **Brian** (yuguruvchi, oq futbolka, jinsi), **Lewis** (haydovchi, havorang ko'ylak). Joy: kunduzgi shahar ko'chasi
(ikki tomonda binolar, daraxtlar, chiroq ustunlari), ikki bekat (A va B), ikki qavatli avtobus.
Zack D. montaji: 15 kadr, har 1.4–3.5 s da kesish; kamera hech qachon bir joyda turmaydi (orqaga yugurish, crash zoom, dron,
aylanma, push-in, qo'l kamerasi silkinishi); past burchakdan keng ob'ektiv, DOF, motion blur, AgX Punchy.

| # | Kadrlar | Vaqt (s) | Ovoz | Kadr / kamera |
|---|---------|----------|------|---------------|
| 1 | 1–55 | 0.0–2.3 | "Agar avtobusga ulgurish uchun yugursangiz-u," | **ILGAK**: past burchak, 16 mm, kamera orqaga yuguradi — Brian jon-jahdi bilan kameraga qarab chopadi, silkinish |
| 2 | 56–89 | 2.3–3.7 | "u ketib qolsa," | Brian yelkasi ortidan, past: avtobus bekatdan qo'zg'aladi, chiqindi gaz buluti, uzoqlashadi |
| 3 | 90–148 | 3.7–6.1 | "ko'pchilik sekinlashib, go'yo" | Yon tomondan kuzatuv, 50 mm, orqa fon xira: Brian sprintdan sekin yugurishga o'tadi |
| 4 | 149–196 | 6.1–8.1 | "shunchaki yugurib mashq qilayotgandek ko'rsatadi." | Yuzga yaqin plan (DOF): bamaylixotir yengil yugurish, atrofga qaraydi — "men shunchaki sportchiman" |
| 5 | 197–222 | 8.1–9.2 | "Bu xato." | Tepadan crash zoom Brian'ga, "xato" da qizil chaqnash + silkinish |
| 6 | 223–286 | 9.2–11.9 | "Bilasizmi, haydovchi sizni ko'zgudan ko'rib bo'lgan." | Avtobusning o'ng ko'zgusi: push-in, ko'zguda orqada "sport qilayotgan" Brian; old oynada haydovchi Lewis |
| 7 | 287–319 | 11.9–13.3 | "Buning uchun uchta qadam bor." | Dron: ko'cha ustidan ko'tarilib aylanadi — avtobus va kichkina Brian |
| 8 | 320–371 | 13.3–15.4 | "Birinchisi, yugurishda davom eting." | Past burchak, 16 mm: Brian yana sprintga o'tadi, kamera orqaga chekinadi, silkinish |
| 9 | 372–408 | 15.4–17.0 | "Avtobusga umuman qaramang." | Yon kuzatuv: oldinda Brian to'g'riga qarab chopadi, orqada yo'lda avtobus yonma-yon ketadi |
| 10 | 409–485 | 17.0–20.2 | "Ikkinchisi, undan oldinroq keyingi bekatga yetib boling." | Keng plan, kran pastga: Brian B bekatiga yetib keladi va keskin to'xtaydi; avtobus uzoqda |
| 11 | 486–557 | 20.2–23.2 | "U yerda turing, biroz cho'zilib badantarbiya qiling." | Bekatda aylanma o'rta plan: Brian bamaylixotir qo'l cho'zadi; orqada avtobus kelib to'xtaydi |
| 12 | 558–610 | 23.2–25.4 | "Uchinchisi, avtobusni o'zingiz haydang." | Old oyna orqali, past burchak push-in: rulda Brian, avtobus yuradi |
| 13 | 611–651 | 25.4–27.1 | "Haydovchini bekatda qoldirib keting." | Bekatda Lewis ortidan past burchak: avtobus uni qoldirib ketadi, Lewis hayron |
| 14 | 652–693 | 27.1–28.9 | "Ko'zguga aslo qaramang." | Ko'zgu push-in: ko'zguda bekatda qolgan kichkina Lewis; rulda Brian to'g'riga qaraydi |
| 15 | 694–781 | 28.9–32.5 | "Endi shunchaki yugurib mashq qilayotgandek ko'rinishga urinadigan odam u bo'ladi." | Endi Lewis ko'chada "sport qilib" yuguradi, atrofga qaraydi; past burchak, sekin chekinish |
| — | 782–841 | 32.5–35.0 | (logo) | **ZUCK FILMS** logosi: oxirgi kadr xiralashadi, logo zarb, nur va yaltirash bilan chiqadi |

Montaj (ffmpeg): kesishlarda tez "whoosh", "xato" da qizil chaqnash, crash zoom'larda oq chaqnash, vinyetka, kino donadorligi;
tovush effektlari (qadamlar, avtobus dvigateli/pnevmatik eshik "pssh", shahar shovqini) ovoz ostida (sidechain).
Logo: butun video davomida yuqori o'ng burchakda kichik yarim shaffof belgi + boshida logo "zarb"i + oxirida 2.5 s animatsion karta.

Manbalar: Mixamo (HF `Linzhan/Mixamo-Animations-Characters`): Brian, Lewis; harakatlar `Sprint`, `Jogging`, `Slow_Run`,
`Run_To_Stop_3`, `Arm_Stretching`, `Driving`, `Looking_Around`, `Disappointed`. Poly Haven (CC0): HDRI
`kloofendal_48d_partly_cloudy_puresky`, teksturalar `asphalt_02`, `concrete_pavement`, fasadlar, `street_lamp_01`,
`tree_small_02`, `fire_hydrant`, `metal_trash_can`. BlenderKit (bepul): Neoplan Skyliner avtobusi `a30c8001`, bekat `ea490077`.
Binolar, derazalar, yo'l chiziqlari, ko'zgu: Python kodi bilan. Render 432x768 (40%), ffmpeg bilan 1080x1920 ga kattalashtiriladi.
