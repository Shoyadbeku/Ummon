# Ovozdan multfilm-short qilish (4K, vertikal)

Tayyor namunalar: `../qattiq_stullar_4k.mp4`, `../sut_hiylasi_4k.mp4`, `../oq_chiziqlar_4k.mp4`. Mashina va yoʻl sahnalari kodi: `../oq_chiziqlar/web/road.js`. Yangi video uchun shu papkadan nusxa oling, eskisini oʻzgartirmang.

## Uslub
- Siyoh konturli, yorqin 3D multfilm dunyosi va 2D "loviya bosh" personajlar (`web/toon.js`). Harakatlar: `web/mocap.json` (Mixamo).
- Subtitr va ekranda matn yo'q. 0-kadrdan kuchli hook. Sahna 1-4 soniya, kamera doim harakatda, har sahna aytilayotgan so'zni ko'rsatadi.
- 2160x3840, 30 fps, supersampling yo'q. Musiqa va effektlar ovoz ostida, -14 LUFS.

## Bosqichlar
1. `ffmpeg -i ovoz.wav -ar 16000 -ac 1 g16.wav`, keyin `python3 transcribe.py g16.wav words.json` (pip: faster-whisper). U so'zlarning boshlanish kadrini chiqaradi. Uzun ovozda oxiri tushib qolsa, qolgan qismini alohida o'tkazing.
2. `web/story.js`: `TOTAL`, `SHOTS`, `CAMS`, `actorsAt`, `fxAt` ni yangi hikoyaga yozing. Joy va buyumlar: `web/market.js` (yangi hikoyaga yangi fayl), umumiy buyumlar `kit` (`web/room.js`). Restoran, ko'cha, ofis, miya, soat sahnalari: `../qattiq_stullar/web/sets.js`.
3. Avval bir marta `ln -s $(npm root -g) node_modules` (playwright shu orqali topiladi, repoga qo'shmang). Tez ko'rik: `HASH="#s0.3" node render.mjs st 0,30,60 1 0.9`. Har sahnaning boshi, o'rtasi, oxirini ko'ring: kamera devor yoki javon ichiga kirmasin, yuzlar to'silmasin.
4. `audio.py` (ovozni `../work/full3.wav` dan o'qiydi, `../work/mix3_raw.wav` ga yozadi): `DUR`, fayl yo'llari va effektlar kadrlarini yangilang, so'ng `loudnorm=I=-14:TP=-2`.
5. To'liq render, 3 ta parallel jarayon: `RESUME=1 node render.mjs out/frames 0-459 1 0.96` va hokazo. 45 soniyalik video taxminan 1-1.5 soat.
6. `ffmpeg -framerate 30 -i out/frames/f%04d.jpg -i mix.wav -c:v libx264 -crf 19 -maxrate 15M -bufsize 30M -tune animation -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart video.mp4`. Fayl 100 MB dan kichik bo'lsin (GitHub chegarasi).
