# Pitsa stolchasi (ovozdan multfilm-short, 4K, vertikal)

Hikoya: pitsa qutisidagi uch oyoqli plastik stolcha. 38.56 s, 1157 kadr. Sahnalar `web/story.js`, joy va buyumlar `web/pizza.js`.
So'zlar boshlanishi (kadr): pitsa yetkazib berish 0, qutisini 28, bir ayol 63, qoq o'rtasiga 98, qo'g'irchog'ining 141, tiqib 206, restoran egalari 258, axir har bir 333, kulgili 413, mijozlar 467, lekin 526, issiq bug' 600, natijada 670, yopishib 756, va mijoz 772, buzilib 851, o'sha kichkina 874, qopqoqni ko'tarib 958, va bugun dunyo 997, millionlab 1079, saqlab 1135.
Ovoz: `python3 audio.py ovoz.wav mix.wav` (ovoz o'zgartirilmaydi, musiqa undan kamida 11 dB past tutiladi, loudnorm kerak emas).

Quyida umumiy qo'llanma (`sut_hiylasi` dan).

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
6. `bash yakunla.sh out/frames mix.wav video` ikkita fayl chiqaradi: `video_4k.mp4` va `video_telefon.mp4` (1080x1920). Fayl 100 MB dan kichik bo'lsin (GitHub chegarasi).

## Telefon galereyasi (MAJBURIY)
Avvalgi videolar telefon galereyasiga saqlanmagan. Keyingi har bir videoda shunday bo'lmasin:
- Yakuniy videoni faqat `yakunla.sh` bilan yig'ing, qo'lda `ffmpeg` yozmang. `-level` va `-refs` siz `-tune animation` darajani 6.0 ga chiqaradi, ko'p telefonlar buni qabul qilmaydi.
- 4K fayl telefon kamerasi formatida bo'lsin: H.264 High, daraja 5.1 dan oshmasin, yotiq 3840x2160 + burish belgisi (pleyerda tik 2160x3840 ko'rinadi), `avc1`, yuv420p, bt709, stereo AAC 48 kHz, faststart.
- Chatga ikkala faylni ham yuboring: 4K (YouTube uchun) va `_telefon` (4K galereyaga tushmasa, shu tushadi).
- Yuborishdan oldin `ffprobe` bilan daraja, o'lcham, burish belgisi va kadrlar sonini tekshiring, bir kadrni ochib tik turganini ko'ring.
- Instagram Reels ga `_telefon` faylini qo'ying, 4K ni emas. U Instagram talablariga mos: 1080x1920, 8 Mbit/s gacha, yopiq GOP, B-kadr va edit list yo'q, AAC 128k. Bu sozlamalarni o'zgartirmang.
