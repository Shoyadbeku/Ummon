# Quality_Report — "Sherali Jo'rayev" hujjatli videosi

## 1. Texnik ko'rsatkichlar
| Talab | Natija |
|---|---|
| Format | 16:9, 1920×1080, 30 fps |
| Kodek | H.264 (yuv420p, CRF 20) + AAC 192 kbit/s, `+faststart` |
| Davomiyligi | 9:07 (547 s); ovoz 8:55 da tugaydi, oxirida "VIDEO MANBALARI" titrlari |
| Ovoz | Asl ovoz so'zlari o'zgartirilmagan. Faqat tozalangan: highpass, afftdn (shovqin), EQ, de-esser, kompressor, loudnorm. Yakuniy miks taxminan −15.5 LUFS |
| Musiqa / SFX | Original: numpy bilan sintez qilingan pad va o'tish effektlari (49 ta). Begona musiqa ishlatilmagan. Musiqa ovoz ostida sidechain bilan pasaytiriladi |
| Subtitr | Videoga yozilmagan (foydalanuvchi talabi). Alohida `Subtitles.srt` bor (144 ta qator) |
| Qurilish | Remotion 4.0.380 + React + TypeScript. Xotira cheklovi sabab 6 bo'lakda render qilinib, ffmpeg bilan birlashtirilgan |

## 2. Kadrlar tarkibi
- 118 ta kadr: 72 ta YouTube video, 6 ta surat, 40 ta original grafika (sana, xarita, kitob, film, titrlar).
- 15 ta YouTube manbasi, hammasi snapyt.app orqali yuklab olingan (`YouTube_Download_Report.md`).
- Har bir video kadrda pastki chap burchakda "Manba: … / YouTube" yorlig'i bor.
- Klip uzunligi: 62 ta klip 1.1–5 s. 10 tasi 5 s dan uzun (s021, s032, s058, s078 9.5 s, s079, s087, s088, s101, s107, s115). Bu ovozdagi uzun gaplarga moslash uchun qilingan va 2–5 s qoidasidan chetga chiqadi.

## 3. Haqiqiylik tekshiruvi
- 72 ta video klipning har biridan 3 tadan kadr (boshi, o'rtasi, oxiri) olinib, kontakt varaqlarda ko'zdan kechirildi.
- **Topilgan va tuzatilgan xato:** s027 (1:30–1:34) da asosiy obyekt nay chaluvchi notanish odam edi. Manba vaqti 1:30:36 dan 1:30:50 ga ko'chirildi, endi kadrda hofizning o'zi. Shu bo'lak qayta render qilindi.
- Erkin Vohidov kadrlari (s048, s069) "Sherali Jo'rayev Erkin Vohidov bilan" nomli arxiv videosidan olingan.
- Tinglovchilar, sahna va film kadrlari faqat hofizning o'z konsertlari, davralari va "Sherali va Oybarchin" (1989) filmidan olingan.
- blackdetect: qora bo'shliqlar yo'q.

## 4. Ma'lum kamchiliklar va nomuvofiqliklar
1. **Orden sanasi:** ovozda "El-yurt hurmati" ordeni 12.04.2022 deyilgan. Topilgan YouTube videosida esa "2018 yil 31 avgust" yozuvi bor. Video ishlatilmadi, ekranda faqat ovozdagi sana berildi. Sanani alohida tekshirish kerak.
2. **2004-yil 23-aprel tantanasi:** asl kadr topilmadi. O'rniga 2004-yilgi boshqa tadbir ("Tavallud kuni") kadri qo'yilgan va yorliqda shunday deb ko'rsatilgan.
3. **Sevara Nazarxon bilan sahna:** 2019-yilgi konsert kadri ishlatilgan, yorliqda "2019" deb yozilgan. 2004-yilgi kadr topilmadi.
4. **2005-yilgi Buyuk Britaniya albomi:** albom nomi va muqovasi tasdiqlanmadi. O'rniga illyustrativ grafika qo'yilgan va shunday deb belgilangan.
5. **Rasmlar:** Navoiy, Nizomiy va orden rasmlari Wikimedia so'rov cheklovi (429) sabab yuklanmadi. Bobur va Oripov uchun mos rasm topilmadi. Ularning o'rniga faqat ism yozilgan grafika qo'yilgan.
6. **snapyt.app yuklay olmagan 8 ta video:** server YouTube 403 xatosini qaytardi. Ro'yxat `Missing_Authentic_Footage.md` faylida.
7. **Makka safari:** hofizning o'sha safari videosi yo'q. Ka'ba va Masjid al-Haramning bugungi suratlari ko'rsatilgan va "bugungi ko'rinish" deb belgilangan.
8. **Asaka:** shaharning bugungi kadri ishlatilgan (uy-joy reklamasi videosidan). 1947-yilgi arxiv kadr yo'q.

## 5. Huquqiy holat
Kadrlar uchun huquq egalaridan litsenziya olinmagan. Qisqa, sharhlovchi hujjatli foydalanish asosida Fair Use da'vosi qilinadi (`Fair_Use_Assessment.md`). Bu kafolat emas: YouTube Content ID yoki mualliflik huquqi shikoyati xavfi saqlanib qoladi. Yuklashdan oldin rasmiy kanallardan ruxsat so'rash tavsiya qilinadi.
