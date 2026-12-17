# Quality_Report

## 1. Muhim ogohlantirish: fayl nomi va mazmun mos emas
Yuklangan audio fayl nomi — `Neytron_yulduzining_aql_bovar_qilmas_og_irligi_SadoStudio_30.mp3` (“Neytron yulduzining aql bovar qilmas og‘irligi”). Lekin **audioning o‘zi** o‘zbek xonandasi **Yulduz Usmonova** haqidagi “10 fakt” hikoyasi (9:41). “Video audio bilan 100% mos bo‘lsin” qoidasiga ko‘ra video **Yulduz Usmonova** haqida tayyorlandi. Agar neytron yulduz haqidagi audio nazarda tutilgan bo‘lsa — boshqa fayl yuborilishi kerak.

## 2. Texnik ko‘rsatkichlar
| Parametr | Qiymat |
|---|---|
| Format | MP4, H.264 (CRF 18), AAC |
| O‘lcham / FPS | 1920×1080, 16:9, 30 fps |
| Davomiylik | 596.0 s (581.35 s asl hikoya + 14.65 s “VIDEO MANBALARI” titrlari); fayl hajmi 409 MB |
| Ovoz balandligi | Yakuniy MP4 da o‘lchandi: −14.6 LUFS integrated, true-peak −3.9 dBFS |
| Ovoz tozalash | highpass 75 Hz, FFT shovqin kamaytirish, EQ (−2 dB 250 Hz, +2.5 dB 3.2 kHz), de-esser, kompressor 3:1, loudnorm |
| Musiqa | Original (shu video uchun kodda generatsiya qilingan ambient), sidechain ducking — hikoya paytida ovozdan ~19 dB past |
| SFX | Original whoosh (sarlavha kartalarida, 32 ta) va impact (bo‘lim boshlarida, 11 ta) |
| Subtitr | **Videoga yozilmagan** (foydalanuvchi talabi bilan). Alohida `Subtitles.srt` (162 ta qator, word-level vaqt) |

## 3. Ovoz va matn sinxronligi
- Hikoya to‘liq faster-whisper large-v3 (uz) bilan so‘zma-so‘z vaqt belgilari bilan transkripsiya qilindi va qo‘lda tuzatildi.
- Har bir sahna (127 ta) shu vaqt belgilariga bog‘langan: masalan “Birinchi fakt” 52.6 s da 1-FAKT kartasi, “Tamaraxonim” 160.6 s da Tamaraxonim arxivi, “Muhammad Yusuf” 231.3 s da shoir kadri, “Serdar Ortaç va Fatih Erkoç” 394.8 s da tegishli duet kliplari.
- Asl ovoz o‘zgartirilmagan: hech qanday so‘z qo‘shilmagan/olib tashlanmagan, TTS ishlatilmagan, tezlik o‘zgartirilmagan.

## 4. Faktik ziddiyatlar va noaniqliklar (tekshirish tavsiya etiladi)
1. **«Osiyo ovozi» yili:** hikoyada “1990-yilda Olmaotada… birinchi «Osiyo ovozi»”. Rasmiy kanaldagi video “Азия даусы (1991)” deb nomlangan. Ekranda yil yozilmadi, faqat xaritada hikoya yili (1990) ko‘rsatildi.
2. **Ikki marta “2002-yil”:** hikoyada ikkala unvon ham 2002 deyilgan (qayta tinglab tasdiqlandi) — matnda shunday qoldirildi.
3. **Transkripsiyadagi noaniq so‘zlar:** ~231 s “U hamkorlashib” (so‘z aniq eshitilmaydi); ~408 s “Muhandis bo‘lgan” (ASR “Manusur bolgan” deb eshitgan, kontekst bo‘yicha tuzatildi); 72 s ota-ona ismlari “O‘raymaxon Usmonov va Rahimaxon Akbarova” — ASR bo‘yicha, rasmiy manba bilan tekshirilmagan.
4. **1999-yil Niderlandiya / qirolicha Beatriks:** haqiqiy kadr topilmadi. Videoda Tilburg 1995 festivali ko‘rsatilgan va ekranda aniq “Tilburg, 1995” deb yozilgan — 1999 voqeasi sifatida taqdim etilmagan.

## 5. Autentiklik nazorati
- Ishlatilgan 38 YouTube manbaning har biri kontakt-varaq (kadrlar to‘plami) orqali ko‘rib chiqildi; kadrdagi yozuvlar, kanal nomi, sarlavha va yuz bo‘yicha tasdiqlandi.
- Rad etilganlar: 90vOUeGAj3Y (faqat aktyorlar), cjvByDLkFb8 (Yulduz tasdiqlanmadi), u93g1UTImfQ (sifat past), Qo_MT8UqPdQ (aloqasiz).
- Ataylab chetlab o‘tilgan kadrlar: Saodat Qobulova filmidagi boshqa aktrisa (1:46 dan keyin), Tojikiston reportajidagi prezidentlar uchrashuvi, “Hamdo‘stlik yulduzlari” videosidagi boshlovchi/rasmiylar, 1980-yillar videosidagi nomi aniq bo‘lmagan keksa xonanda (nom berilmagan).
- Ota-ona, ustaxona va hokazo uchun **boshqa odamlar kadri “ular” sifatida ko‘rsatilmadi** — grafika ishlatildi (Missing_Authentic_Footage.md).
- AI bilan yaratilgan yoki “o‘xshash” odam tasviri ishlatilmagan.

## 6. Manba ko‘rsatish
- Har bir video parcha ekranda chap yuqorida “Manba / Arxiv: … / YouTube · sana” ko‘rinishida belgilangan.
- Oxirida “VIDEO MANBALARI · FOOTAGE SOURCES” titrlari, YouTube tavsifi uchun to‘liq havolalar — `YouTube_Description_Sources.txt`.
- Ba’zi arxiv manbalarida asl suv belgisi/taymkod (net-film.ru) bor — autentiklik uchun saqlangan.

## 7. Cheklovlar (halol hisobot)
- Fon musiqasi litsenziyalangan kutubxonadan emas — kodda generatsiya qilingan oddiy ambient. Professional musiqa xohlansa, `public/audio/mix.wav` ni almashtirish kerak.
- Ba’zi manbalar past sifatli (360p/480p — 1990-yillar arxivlari); ular blur-fon bilan joylandi, lekin 1080p darajasida tiniq emas.
- YouTube litsenziya maydonlari avtomatik tekshirilmadi (HTTP 429). Mualliflardan ruxsat olinmagan — Fair_Use_Assessment.md ga qarang.
- 3 ta video snapyt.app orqali yuklanmadi (YouTube_Download_Report.md).

## 8. Yakuniy QC (bajarilgan)
- Barcha 121 kesilgan parcha uchun boshi/o‘rtasi/oxiri kadrlari kontakt-varaqda tekshirildi. Topilgan va **tuzatilgan** xatolar: 193 s da konservatoriya kanalidagi stadion kadri (konservatoriya yozuvli kadr bilan almashtirildi); Gavhar Rahimova va Saodat Qobulova sahnalari boshidagi boshqa odamlar kadrlari; turk klipidagi raqqosalar kadrlari; Nilufar Usmonova sahnasidagi tomoshabin kadri.
- Render qilingan MP4 dan 13 ta nazorat kadri tekshirildi (manba yozuvlari, pastki titrlar, bo‘lim belgilari to‘g‘ri).
- Video va audio davomiyligi: 596.0 / 596.01 s — sinxron.
- Foydalanuvchi talabi bilan videoga subtitr yozilmagan.
