# Sifat nazorati hisoboti

## Texnik ko‘rsatkichlar (ffprobe / ffmpeg orqali yakuniy fayldan o‘lchangan)

| Parametr | Natija |
|---|---|
| Fayl | `Final_YouTube_Video_16x9.mp4`, 253 MB (GitHub 100 MB chegarasidan katta, shuning uchun git’ga qo‘shilmagan) |
| Video | H.264, **1920×1080**, DAR **16:9**, 30 fps, CRF 18 (~4,3 Mbit/s) |
| Audio | AAC 320 kbit/s, 48 kHz, stereo |
| Davomiylik | **7:19.7** = original audio 7:05.5 + 14 s yakuniy titrlar (“VIDEO MANBALARI”) |
| Ovoz balandligi | **−16,0 LUFS** integrated, true peak −1,5 dBFS (YouTube −14 LUFS gacha pasaytiradi, oshirmaydi) |
| Qora kadrlar | `blackdetect` (≥0,3 s): **0 ta** |
| Ovoz sinxronligi | Original ovoz bilan korrelyatsiya 0:05, 2:10, 5:00 va 6:55 da: barqaror **+43 ms** (AAC kodek kechikishi, siljish yo‘q) |
| Kadrlar | 13 188 ta, render xatosiz |

## Audio

- Original ovoz almashtirilmagan va o‘zgartirilmagan. Faqat yengil ishlov berildi: high-pass 70 Hz, yengil shovqin tozalash (afftdn nr=8), de-esser, EQ (−1,5 dB @220 Hz, +2 dB @3,2 kHz), kompressor 3:1, loudnorm.
- Musiqa original va sintez qilingan. Nutq paytida 0,11 ga, pauzalarda 0,2 ga pasaytiriladi (ducking).
- SFX (whoosh, impact, tick, ding, jingle, ruletka) ham original sintez, past darajada.

## Subtitrlar

- Whisper large-v3, so‘z darajasidagi vaqtlar bilan. 0:28–0:57 oralig‘ini VAD tashlab ketgan edi, u alohida qayta transkripsiya qilindi.
- Imlo qo‘lda to‘g‘rilandi (o‘zbek lotin yozuvi, o‘/g‘). Shubhali joylar maqsadli qayta tinglash bilan tekshirildi: “o‘nlab marta”, “qorni to‘ygach tinchib qolardi”, “Endi yo‘laklarga qarang”.
- 135 ta cue, `Subtitles.srt` va videoga kuydirilgan subtitrlar bitta manbadan (`src/data/subtitles.ts`).
- Cheklov: transkripsiya avtomatik + qo‘lda tahrir. Inson tomonidan to‘liq tinglab tasdiqlash tavsiya etiladi.

## Faktlar tekshiruvi

| Da’vo (audio) | Tekshiruv |
|---|---|
| Skinner, kaptarlar, tasodifiy (o‘zgaruvchan) rag‘batlantirish | ✔ Ferster & Skinner (1957). Arxiv filmlari diktori ham shuni aytadi |
| Near-miss miyada yutuqqa o‘xshash joylarni faollashtiradi | ✔ Clark va boshq., Neuron 2009 |
| “Yutuq niqobidagi yutqazish” | ✔ Dixon va boshq., Addiction 2010 |
| Dofamin kutish paytida ko‘proq | ✔ Fiorillo, Tobler & Schultz, Science 2003 (noaniq mukofotni kutish) — soddalashtirilgan ifoda |
| Yevropa ruletkasi 37 raqam, kazino ulushi ≈2,7% | ✔ 1/37 = 2,70% |
| Amerika ruletkasi 2 nol, ulush 5% dan ortiq | ✔ 2/38 = 5,26% |
| Monte-Karlo 1913, qora 26 marta ketma-ket | ✔ Gambler’s fallacy bo‘yicha klassik misol (18.08.1913) |
| 1000 o‘yindan keyin yutqazish | ✔ Simulyatsiya (1000 o‘yinchi × 1000 tikish): 78,9% zararda, o‘rtacha −264 940 (nazariya −270 270) |

## 22 bandlik QC ro‘yxati

1. Videodagi inson audiodagi insonmi? **Ha.** Faqat B. F. Skinner. Har bir parchada diktor matni bilan tasdiqlangan, boshlovchi bor kadrlar chiqarib tashlangan.
2. Voqea aynan audiodagi voqeami? **Ha.** 1913 Monte-Karlo uchun kadr mavjud emas, kazinoning 1890-yillar surati “1890-yillar surati” deb belgilangan.
3. Joy va sana to‘g‘rimi? **Ha.** Las-Vegas suratlari Las-Vegas kazinolari. Sanalar label’da.
4. Haqiqiylik tekshirilganmi? **Ha.** LoC katalog raqamlari, Commons tavsiflari, film narratsiyasi.
5. Manba ishonchlimi? **Ha.** Library of Congress, Internet Archive, Wikimedia Commons.
6. Foydalanish huquqi bormi? **PD/CC:** ha. **CBS 1959 va Prentice-Hall 1966:** fair use bahosi (`Fair_Use_Assessment.md`), xavflari bilan.
7. Begona inson asosiy qahramon sifatida yo‘qmi? **Ha, yo‘q.** Kazino suratlaridagi orqa fondagi mehmonlar hech kim sifatida taqdim etilmagan.
8. Aloqasiz stock footage? **Yo‘q.**
9. Har bir tasvir aytilayotgan jumlaga mosmi? **Ha.** Har bir sahna audio vaqtiga bog‘langan (`Storyboard.csv`).
10. Subtitrlar sinxronmi? **Ha** (±43 ms).
11. Animatsiyalar silliqmi? **Ha.** Spring/eased, 6 kadrlik crossfade.
12. Ovoz/musiqa balansi? **Ha.** Ducking bor, nutq ustun.
13. 16:9? **Ha**, 1920×1080.
14. Asl footage sifati saqlanganmi? Arxivlar past o‘lchamli (640×360 / 640×480 / 852×480). Lanczos bilan 1080p ga ko‘tarildi, cho‘zilmadi (4:3 → blur fon bilan).
15. Keraksiz qora ekran? **Yo‘q** (blackdetect = 0).
16. Professional hujjatli ko‘rinish? Kadrlar namunasi tekshirildi: grading, grain, vignette, lower-third, kinetik tipografiya.
17. Faqat qisqa parchalar? **Ha.** 10 ta parcha, 2,1–5,3 s.
18. Har bir parcha uchun huquqiy baho? **Ha.**
19. Ekranda manba? **Ha.** Har bir footage va surat ustida pastki o‘ng burchakda.
20. Manba va URL to‘g‘rimi? **Ha.** `sources.ts` dan avtomatik.
21. YouTube’da chuqur qidiruv? **Yo‘q.** YouTube qidiruvi va yuklab olish bajarilmadi (`YouTube_Download_Report.md`).
22. snapyt.app huquqiy holati? **Ishlatilmadi**, sababi hisobotda.

## Ma’lum cheklovlar

- Yakuniy davomiylik audiodan 14 s uzun (titrlar uchun). Kerak bo‘lsa `CREDITS_LEN` ni `0` ga qo‘ying.
- Fishkalar surati past o‘lchamli (352 px), shuning uchun ramka ichida ko‘rsatilgan.
- Fon musiqasi sintez qilingan ambient. Litsenziyali kino-musiqa kutubxonasi ishlatilmagan.
