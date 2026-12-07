# Dorini suvsiz yutish — Zack D. Films uslubida (27.9 s, 9:16, 24 fps, 670 kadr)

Ovoz: foydalanuvchi yuklagan wav (`koinotdagi_ovoz_quyosh_aslida_qancha_jarang_studio_23.wav`, 27.9 s). Fayl nomi koinot/quyosh
haqida, lekin Whisper (`medium`, `language="uz"`, so'z vaqtlari) bilan o'girilganda matn **dorini suvsiz yutish va qizilo'ngach
yarasi** (pill esophagitis) haqida chiqdi — sahna ovoz matniga qarab qurildi. Har bir kesish so'z vaqtiga bog'langan. Subtitr yo'q.

Matn: «Tabletkalarni suvsiz, quruq yutib yuborishga odatlangan bo'lsangiz, qizilo'ngachingizni jiddiy qiynab qo'yishingiz mumkin.
Suv yetishmagani sababli, dori oshqozonga yetib bormay, qizilo'ngachning nam devoriga yopishib qoladi. U yerda dori erishni
boshlaydi va tarkibidagi kuchli kimyoviy moddalar to'g'ridan-to'g'ri nozik shilliq qavatni yemiradi. Natijada ko'krak qafasida
kuchli achishish, og'riq va hatta yara paydo bo'ladi. Shuning uchun har qanday dorini kamida yarim stakan suv bilan iching.»

Zack D. montaji: 13 ta kadr, har 1.2–3.0 s da kesish; kamera hech qachon bir joyda turmaydi (push-in, crash zoom, aylanma,
yonlama siljish, qo'l kamerasi silkinishi); zarbalarda oq/qizil chaqnash; past burchakdan keng ob'ektiv, DOF, motion blur,
AgX Punchy. To'rt dunyo: **xona** (Megan, kapsula, stakan suv), **rentgen** (shaffof Megan, qizilo'ngach va oshqozon),
**qizilo'ngach ichi** (burmali pushti tunnel, ulkan kapsula, pastda oshqozonning yashil nuri), **devor kesimi**
(mushak, hujayralar, ko'k shilliq qavat, ustida erigan dori).

| # | Kadrlar | Vaqt (s) | Ovoz | Kadr / kamera |
|---|---------|----------|------|---------------|
| 1 | 1–37 | 0.0–1.5 | "Tabletkalarni suvsiz" | **ILGAK**: poldan (16 mm) Megan'ga tez push-in, u qizil-oq kapsulani og'ziga ko'taradi |
| 2 | 38–94 | 1.5–3.9 | "quruq yutib yuborishga odatlangan bo'lsangiz" | Yuzga yaqin plan (f/2, fon xira): kapsula og'izga, bosh orqaga — suvsiz yutadi; yutishda silkinish |
| 3 | 95–167 | 3.9–6.9 | "qizilo'ngachingizni jiddiy qiynab qo'yishingiz mumkin" | Oq chaqnash -> **rentgen**: kapsula qizilo'ngach bo'ylab sekin pastga sirpanadi; kamera u bilan pastga tushadi |
| 4 | 168–240 | 6.9–10.0 | "Suv yetishmagani sababli, dori oshqozonga yetib bormay" | **Qizilo'ngach ichi**: ulkan kapsula burmali tunnelda kameraga qarab sekinlashib tushadi; pastda oshqozonning yashil nuri |
| 5 | 241–307 | 10.0–12.8 | "qizilo'ngachning nam devoriga yopishib qoladi" | Yondan: kapsula devorga urilib yopishadi ("yopishib" da zarba + qizil chaqnash + crash zoom) |
| 6 | 308–348 | 12.8–14.5 | "U yerda dori erishni boshlaydi" | Makro: kapsula qobig'i teshilib eriydi, pufakchalar, sariq kimyoviy dog' devorga yoyiladi; aylanma |
| 7 | 349–400 | 14.5–16.6 | "va tarkibidagi kuchli kimyoviy moddalar" | **Kesim**: shilliq ustidagi dori bo'lagidan zaharli sariq zarralar pastga sizib tushadi; past burchak, yonlama siljish |
| 8 | 401–471 | 16.6–19.6 | "to'g'ridan-to'g'ri nozik shilliq qavatni yemiradi" | Kesim: ko'k shilliq qavat yemirilib teshiladi, hujayralar qorayib kuyadi; qizil yorug'lik, qo'l kamerasi |
| 9 | 472–507 | 19.6–21.1 | "Natijada ko'krak qafasida kuchli" | Xona: Megan ko'kragini changallab bukiladi; past burchak, qizil chaqnash |
| 10 | 508–536 | 21.1–22.3 | "achishish" | Rentgen ko'krak: qizilo'ngach qizil-olov bo'lib yonadi; crash zoom |
| 11 | 537–579 | 22.3–24.1 | "og'riq va hatta yara paydo bo'ladi" | Qizilo'ngach ichi: dori o'rnida qip-qizil yara (krater) urib turadi; push-in |
| 12 | 580–626 | 24.1–26.1 | "Shuning uchun har qanday dorini kamida" | Makro: stolda stakan suv va kapsula, kontr-nur; aylanma push-in |
| 13 | 627–670 | 26.1–27.9 | "yarim stakan suv bilan iching" | Megan stakandan suv ichadi; past burchak, sekin push-in, oxirida qorong'ilashish |

Manbalar: Mixamo (HF `Linzhan/Mixamo-Animations-Characters`): Megan; harakatlar `Breathing_Idle`, `Drinking`, `Big_Stomach_Hit`.
Poly Haven (CC0): HDRI `kloofendal_48d_partly_cloudy_puresky`, teksturalar `laminate_floor_02`, `painted_plaster_wall`, modellar
`Sofa_01`, `modern_coffee_table_01`, `potted_plant_01`, `fancy_picture_frame_01`. Xona, rentgen organlar, kesim: `oshqozon/oshqozon.py`
asosida. Kapsula, stakan, qizilo'ngach tunneli, yara: Python kodi bilan (`dori.py`). Render 432x768 (40%), ffmpeg bilan 1080x1920 ga
kattalashtiriladi; tovush effektlari sintez qilinadi (`sfx.py`).
