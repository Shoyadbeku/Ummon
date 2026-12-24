# Kamar sovg'asi: ovozdan multfilm-short (4K, vertikal)

Hikoya: avtomobil kompaniyasi rahbari uch nuqtali xavfsizlik kamari patentini hammaga tekin ochib beradi. Usul `sut_hiylasi` dan olingan.

Tayyor namunalar: `../qattiq_stullar_4k.mp4`, `../sut_hiylasi_4k.mp4`, `../oq_chiziqlar_4k.mp4`. Mashina va yoʻl sahnalari kodi: `../oq_chiziqlar/web/road.js`. Yangi video uchun shu papkadan nusxa oling, eskisini oʻzgartirmang. Yuqoridagi namunalar `claude/festive-bell-koj11u` branchida.

## Uslub
- Siyoh konturli, yorqin 3D multfilm dunyosi va 2D "loviya bosh" personajlar (`web/toon.js`). Harakatlar: `web/mocap.json` (Mixamo).
- Subtitr va ekranda matn yo'q. 0-kadrdan kuchli hook. Sahna 1-4 soniya, kamera doim harakatda, har sahna aytilayotgan so'zni ko'rsatadi.
- 2160x3840, 30 fps, supersampling yo'q. Musiqa va effektlar ovoz ostida.

## Bosqichlar
1. `ffmpeg -i ovoz.wav -ar 16000 -ac 1 g16.wav`, keyin `python3 transcribe.py g16.wav words.json` (pip: faster-whisper). U so'zlarning boshlanish kadrini chiqaradi. Uzun ovozda oxiri tushib qolsa, qolgan qismini alohida o'tkazing.
2. `web/story.js`: `TOTAL`, `SHOTS`, `CAMS`, `actorsAt`, `fxAt` ni yangi hikoyaga yozing. Joy va buyumlar: `web/world.js` (11 ta joy: sinov zali, sahna, zavod darvozasi, kengash, laboratoriya, ko'cha, pul mashinasi, zavod, tarozi, patent, olomon; yangi hikoyaga yangi fayl). Restoran, ko'cha, ofis, miya, soat sahnalari: `../qattiq_stullar/web/sets.js`.
3. Avval bir marta `ln -s $(npm root -g) node_modules` (playwright shu orqali topiladi, repoga qo'shmang). Tez ko'rik: `bash ko_rik.sh PAPKA 0,30,60 8` (bitta jadval rasm chiqaradi). Har sahnaning boshi, o'rtasi, oxirini ko'ring: kamera devor yoki javon ichiga kirmasin, yuzlar to'silmasin.
4. `python3 audio.py ovoz.wav mix.wav v`: ovozga faqat doimiy daraja beriladi, to'silmaslik uchun fon pasayadi. Effektlar kadrlarini yangilang. Ovoz fondan kamida 6 dB baland bo'lsin.
5. To'liq render, 4 ta parallel jarayon, navbatma-navbat kadrlar (yuk teng bo'linadi): `RESUME=1 node render.mjs KADRLAR 0-1322 4 0.96`, `1-1322 4`, `2-1322 4`, `3-1322 4`. 44 soniyalik video taxminan 1.5-2 soat.
6. Yig'ish faqat `bash ../sut_hiylasi/yakunla.sh KADRLAR mix.wav NOM` bilan (telefon galereyasi qoidasi, `../CLAUDE.md`). Ikkala fayl ham yuboriladi.
