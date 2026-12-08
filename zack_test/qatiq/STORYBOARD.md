# Ko'z qatig'i (ertalabki sariq qobiq) — Zack D. Films uslubida (27.9 s, 9:16, 24 fps, 669 kadr)

Ovoz: foydalanuvchi yuklagan wav (`koinotdagi_ovoz_quyosh_aslida_qancha_jarang_studio_27.wav`, 27.87 s). Fayl nomi
koinot/quyosh haqida, lekin Whisper (`medium`, `language="uz"`, so'z vaqtlari) bilan o'girilganda matn **ertalab ko'z
burchagidagi qotgan sariq modda** haqida chiqdi — sahna ovoz matniga qurildi. Har kesish so'z vaqtiga bog'langan. Subtitr yo'q.

Matn: «Har kuni ertalab uyg'onganingizda ko'zingiz burchagida qotib qolgan sariq moddani ko'rasiz. Aslida bu ko'zingizning
tungi tozalash tizimi natijasidir. Kunduzi siz har bir necha soniyada ko'z qovog'ingizni pirpiratib, ko'z yoshi yordamida
chang, o'lik hujayralar va bakteriyalarni yuvib tashlaysiz. Kechasi uxlayotganingizda esa ko'zingiz yumuq turadi va bu
chiqindilar yuvilmaydi. Ular ko'z yoshi va yog' bilan aralashib, ko'z burchagida to'planadi va havoda qurib, ushoq qattiq
qobiqqa aylanadi.»

Zack D. montaji: 11 kadr, har 1.2–4 s da kesish; kamera hech qachon bir joyda turmaydi (crash zoom, push-in, aylanma kran,
yonlama siljish, qo'l kamerasi silkinishi); "Aslida", "Kunduzi", "Kechasi" da oq chaqnash, "yuvilmaydi" da qizil chaqnash,
kesishlarda whoosh; past burchakdan keng ob'ektiv, DOF, motion blur, AgX Punchy. Ikki dunyo: **yotoqxona** (tong / kunduz /
tun) va **makro ko'z** (real o'lchamdagi ko'z: qovoqlar, kipriklar, ko'z yoshi, zarralar, yog' bezlari, qobiq).

| # | Kadrlar | Vaqt (s) | Ovoz | Kadr / kamera |
|---|---------|----------|------|---------------|
| 1 | 1–47 | 0.0–1.95 | "Har kuni ertalab uyg'onganingizda" | **ILGAK**: tong, poldan 16 mm — budilnik silkinib jiringlaydi (oldingi plan), Megan boshini yostiqdan ko'taradi; kamera tez oldinga |
| 2 | 48–129 | 1.95–5.35 | "ko'zingiz burchagida qotib qolgan sariq moddani ko'rasiz" | Makro ko'zga **crash zoom**: ichki burchakda sariq qattiq qobiq; kamera burchakka yaqinlashib aylanadi |
| 3 | 130–211 | 5.35–8.8 | "Aslida bu ko'zingizning tungi tozalash tizimi natijasidir" | Oq chaqnash -> **tun**: tepadan aylanib tushuvchi kran, Megan uxlayapti, oy nuri |
| 4 | 212–262 | 8.8–10.9 | "Kunduzi siz har bir necha soniyada" | Oq chaqnash -> kunduz: Megan stolda noutbukda, past burchakdan yoy |
| 5 | 263–291 | 10.9–12.1 | "ko'z qovog'ingizni pirpiratib" | Makro: ko'z ikki marta tez pirpiraydi, yon tomondan push-in |
| 6 | 292–381 | 12.1–15.9 | "ko'z yoshi yordamida chang, o'lik hujayralar va bakteriyalarni yuvib tashlaysiz" | Makro (yaqin): pastki qovoq chetidagi yosh yaltiraydi; shox parda ustida chang, o'lik hujayra parchalari, yashil bakteriyalar so'z bilan birga paydo bo'ladi; "yuvib" da qovoq yumilib, hammasini ichki burchakka surib yuvadi |
| 7 | 382–453 | 15.9–18.9 | "Kechasi uxlayotganingizda esa ko'zingiz yumuq turadi" | Oq chaqnash -> tun: uxlayotgan yuzga past burchakdan push-in (DOF) |
| 8 | 454–511 | 18.9–21.3 | "va bu chiqindilar yuvilmaydi" | Makro, ko'k tun: yumuq ko'z, qovoq chizig'ida qolib ketgan zarralar; crash zoom, "yuvilmaydi" da qizil chaqnash |
| 9 | 512–585 | 21.3–24.4 | "Ular ko'z yoshi va yog' bilan aralashib, ko'z burchagida to'planadi" | Makro: qovoq orasidan ko'k yosh tomchilari, yog' bezlari teshikchalaridan sariq yog' chiqadi, zarralar bilan ichki burchakka oqib, ho'l to'p kattalashadi; kamera burchak tomon yoy |
| 10 | 586–647 | 24.4–26.95 | "va havoda qurib, ushoq qattiq" | Ichki burchak ekstremal makro, **timelapse**: tun -> tong yorug'i, ho'l yaltiroq to'p qurib, xira, yorilgan sariq qobiqqa aylanadi, ushoqlar |
| 11 | 648–669 | 26.95–27.9 | "qobiqqa aylanadi" | Tong, makro ko'z ochiq: burchakda qobiq; kamera tez orqaga chekinadi, qorong'ilik |

Manbalar: Mixamo (HF `Linzhan/Mixamo-Animations-Characters`): Megan; harakatlar `Laying_Sleeping`, `Typing`.
Poly Haven (CC0): teksturalar `laminate_floor_02`, `painted_plaster_wall`, modellar `WoodenTable_01`, `modern_arm_chair_01`,
`desk_lamp_arm_01`, `alarm_clock_01`, `potted_plant_01`, `fancy_picture_frame_01`, `Shelf_01`, `book_encyclopedia_set_01`.
Makro ko'z (qovoq + kipriklar + shape key): `zack_test/yelim/eye.py`. Yotoqxona va Megan (yopiq ko'z qopqoqlari):
`zack_test/solak/solak.py` dan. Zarralar, ko'z yoshi, yog', qobiq (ho'l -> quruq "dry" materiali): Python kodi bilan (`qatiq.py`).
Assetlar: `zack_test/tools/get_solak.sh`. Render 432x768 (40%), ffmpeg bilan 1080x1920 ga; tovush effektlari sintez (`sfx.py`).
