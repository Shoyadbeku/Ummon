# YouTube_Download_Report

## Qidiruv
- Vosita: YouTube qidiruvi (yt-dlp `ytsearch`, faqat natijalar ro'yxati), sarlavha/kanal: YouTube oEmbed.
- So'rovlar (o'zbek, kirill, rus): "Sherali Jo'rayev konsert", "Шерали Жураев", "O'zbegim", "intervyu", "hujjatli film", "janoza", "vafot etdi", "film 1989 Barchin", "2011 televideniye", "Makka Haj 1990", "El-yurt hurmati", "Yozuvchilar uyushmasi", "Asaka", "Muhriddin Holiqov", "Sevara Nazarxon", "Shohjahon Zohirshoh", "Rumiy", "Karvon", "Birinchi muhabbatim", "Gulbadan", "Eski do'stlar", "Erkin Vohidov", "Rough Guide Central Asia" va boshqalar (~30 so'rov, ~250 nomzod).
- Har bir tanlangan video 16–24 kadrli vaqt kodli kontakt-varaq bilan ko'zdan kechirildi.

## Yuklab olish: snapyt.app
Har bir video uchun: www.snapyt.app ochildi → YouTube havolasi `#video-url` maydoniga joylandi → "Download" → preview sahifasida eng yaxshi H.264 MP4 (≤720p, uzunlarda 480p) tanlandi → "Download Video". Jarayon Playwright (headless Chromium) bilan avtomatlashtirildi (`tools/snapyt_dl.js`). Videolar ovozsiz (video-only) yuklandi — montajda asl ovoz baribir ishlatilmaydi.

| Video ID | Kanal | Natija |
|---|---|---|
| L8L0-qTniqk, 8CkXJwFt858, YBsW3p74Pgw, L7FdrSglfzk | Sherali Jo'rayev (rasmiy) | ✅ 720p |
| llyNNBCqoug, lndcZPmmY_M, txx_RYtC6E8 (360p), qHb2iejif84 (480p) | Sherali Juraev Team | ✅ |
| jVDbRAt1IQ0 | Daryo | ✅ 360p (yuqori H.264 yo'q edi) |
| Hgc4IFrlUhk | Qalampir UZ | ✅ 480p |
| ejNiM2XtAKU | Jasur Hamroyev | ✅ 720p |
| GciMQ1npP8M | Farhod M12 Retro Uz | ✅ 720p |
| x3Zp_zCkBUc | New Vizual | ✅ 720p |
| h6S_pRLBLvk, 7gJCJzJ7Stc | Sherali Jo'rayev (rasmiy) | ✅ 480p |
| k6LcuAI4fYc (MARALUZ, janoza), ici186D5KS4 (Vatandoshlar fondi) | — | ✅ yuklandi, lekin **ishlatilmadi** (birinchisining manbasi ishonchsiz, ikkinchisida sana 2018 — ovozdagi 2022 ga zid) |
| CgO-MrVxJbc, unt08VFERs8, KWLoJM1sOlo, G1-cCEHqc2k, 6VgqLgyYOtk, 7laEW2uXCT4, kdvJOtK7B6E, iF0mpwHVs5c | — | ❌ snapyt.app server xatosi (`x-vd-why: yt_403`) yoki navbatga yetmadi |

Ishlatilgan segmentlar va aniq vaqt kodlari: `YouTube_Footage_Sources.csv`.
