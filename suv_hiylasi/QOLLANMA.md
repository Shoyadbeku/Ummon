# Ovozdan multfilm-short qilish (4K, vertikal)

Tayyor namuna: `../suv_hiylasi_4k.mp4`. Boshqa namunalar (`sut_hiylasi`, `qattiq_stullar`, `oq_chiziqlar`) `claude/festive-bell-koj11u` branchida. Yangi video uchun shu papkadan nusxa oling, eskisini oʻzgartirmang.

## Uslub
- Siyoh konturli, yorqin 3D multfilm dunyosi va 2D "loviya bosh" personajlar (`web/toon.js`). Harakatlar: `web/mocap.json` (Mixamo).
- Subtitr va ekranda matn yo'q. 0-kadrdan kuchli hook. Sahna 1-4 soniya, kamera doim harakatda, har sahna aytilayotgan so'zni ko'rsatadi.
- 2160x3840, 30 fps, supersampling yo'q. Musiqa va effektlar ovoz ostida, tayyor mp4 -14 LUFS atrofida.

## Bosqichlar
1. `ffmpeg -i ovoz.wav -ar 16000 -ac 1 g16.wav`, keyin `python3 transcribe.py g16.wav words.json` (pip: faster-whisper). U so'zlarning boshlanish kadrini chiqaradi. Uzun ovozda oxiri tushib qolsa, qolgan qismini alohida o'tkazing.
2. `web/story.js`: `TOTAL`, `SHOTS`, `CAMS`, `actorsAt`, `fxAt` ni yangi hikoyaga yozing. Joy va buyumlar: `web/veg.js` (yangi hikoyaga yangi fayl). Restoran, ko'cha, ofis, miya, soat sahnalari o'sha branchdagi `qattiq_stullar/web/sets.js` da.
3. Avval bir marta `ln -s $(npm root -g) node_modules` (playwright shu orqali topiladi, repoga qo'shmang). Tez ko'rik: `HASH="#s0.3" node render.mjs st 0,30,60 1 0.9`. Har sahnaning boshi, o'rtasi, oxirini ko'ring: kamera devor yoki javon ichiga kirmasin, yuzlar to'silmasin.
4. `audio.py` (ovozni `../work/voice.wav` dan o'qiydi, tayyor miksni `../work/mix.wav` ga yozadi): `DUR`, fayl yo'llari va effektlar kadrlarini yangilang. Ovozga faqat doimiy kuch beriladi, fon undan 13 dB past; `loudnorm` ishlatmang, u ovozni o'zgartiradi.
5. To'liq render, 3 ta parallel jarayon: `RESUME=1 node render.mjs out/frames 0-459 1 0.96` va hokazo. 45 soniyalik video taxminan 1-1.5 soat.
6. **Faqat shu bilan yig'ing:** `../video_yigish.sh out/frames/f%04d.jpg mix.wav video.mp4`. U H.264 level 5.1 qiladi, shunda video telefon galereyasida ko'rinadi. Qo'lda `ffmpeg` yozmang: `-level` berilmasa level 6.0 chiqadi va galereya videoni ko'rsatmasligi mumkin.
7. **Yuborishdan oldin:** `../video_yigish.sh --tekshir video.mp4`. `TAYYOR` chiqmasa, yubormang. Fayl 100 MB dan kichik bo'lsin (GitHub chegarasi).
