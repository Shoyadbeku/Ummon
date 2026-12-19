# Quality Report — Final_Video.mp4

**Parametrlar:** 1080×1920 (9:16), 30 fps, H.264 High, AAC 160 kbps, 62.78 s, 18.5 MB (crf 25, maxrate 3 Mbit/s — kichik hajm uchun). Remotion master (crf 16, 76 MB) qayta render bilan istalgan vaqtda olinadi.

| # | Tekshiruv | Natija |
|---|-----------|--------|
| 1 | Footage audio mazmuniga mosmi? | ✅ Har bir fakt o‘z footage'i bilan: Toshkent dron + xarita, oila daraxti (Ma’murjon Uzoqov portreti), futbol + sahna, film kadrlari, "Mendirman Jaloliddin" treyleri + Turkiya xaritasi, intervyular, "hech kim" — o‘tloqda yotgan odam. |
| 2 | Subtitle timing | ✅ Videoga subtitr qo‘yilmadi (siz so‘raganidek). Alohida `Subtitles.srt` Whisper large-v3 so‘z vaqtlari asosida. |
| 3 | Motion graphics silliqmi? | ✅ Spring/easing animatsiyalar, kadr-asosli interpolatsiya; still kadrlar bilan tekshirildi. |
| 4 | Keraksiz qora ekranlar | ✅ `blackdetect` (0.1 s, 5%) — hech narsa topilmadi. |
| 5 | Ovoz/musiqa balansi | ✅ Integrated −14.0 LUFS, true peak −1.3 dBTP; musiqa ovozga sidechain-ducking bilan; "hech kim" oldidan musiqa to‘xtaydi. |
| 6 | Vizual ritm | ✅ O‘rtacha 1.5–2.5 s'da vizual yangilanish; 13 sahna, 36 ta noyob klip, har sahnada o‘tish effekti (punch-in, whip-pan, glitch, rewind, split). |
| 7 | Takrorlanish | ✅ Har bir klip fayli asosan bir marta; faqat CTA'dagi poster devorida film kadrlari qisqacha qaytariladi (eslatma sifatida). |
| 8 | Mobil ekranda matn | ✅ Matnlar 36–760 px, kontrast plashkalarda; Shorts UI zonalaridan (pastki ~300 px, o‘ng ikonalar) asosan uzoqda. |
| 9 | Hook kuchi | ✅ 0-kadrdan footage + impact, 1 s ichida 4 cut, 1.0 s'da "7 FAKT" slam + shake + flash; 3.6 s'da "5?" sir-hook. |
| 10 | Studio darajasi | Grain, vinyetka, grading, light leak, xarita/infografika — slayd-shou emas. |

## Ochiq qoldirilgan / e’tibor bering
- **Transkripsiyadagi noaniqliklar:** "…futbol o‘ynagan va **o‘ndan(?) ortiq** qo‘shiq kuylagan" — Whisper "undan arti" deb eshitdi; videoda shu sababli qo‘shiqlar soni ko‘rsatilmadi. Fakt 2 jumlasining bir qismi ham aniq eshitilmadi ("…chaqaloqligida … uy videosida chiqqan"); SRT'ni tekshirib chiqing.
- **Fakt 2 vizuali:** Alisherning haqiqiy 1984-yilgi uy videosi topilmadi; CRT televizor ichida "Tundan tonggacha" filmidagi chaqaloqli kadr VHS uslubida ko‘rsatildi (illyustratsiya).
- **Muhammadjon Uzoqov:** ishonchli fotosurati topilmadi — oila daraxtida siluet ikona.
- **Fakt 4 film kadrlari:** "Uylanish" va "Qorako‘z" filmlaridagi aktyor Alisher ekanini yuzidan aniqladim, titrlardan tasdiqlamadim.
- **Fakt 3 futbol:** "Ana haqiqiy futbol" (Alisherning o‘z kanali, Like Cup turniri) — professional klub davridagi arxiv kadr emas.
- **Mualliflik huquqi:** footage YouTube'dagi turli kanallarga tegishli (ochiq litsenziyali emas) — `Media_Sources.md`ga qarang. Musiqa va SFX original (sintez).
