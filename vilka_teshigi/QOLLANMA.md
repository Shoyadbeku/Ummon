# Vilkadagi ikki teshik (4K, vertikal)

Shu papka `vilka_teshigi_4k.mp4` ni yigʻadi. Joylar va buyumlar: `web/plug.js` (ustaxona, xonadon, rozetka ichi, tok yoʻli, tangalar, zavod). Yangi personaj va qahramonlar (`spark`, `flame`): `web/toon.js` oxirida.

Tayyor namunalar: `qattiq_stullar_4k.mp4`, `sut_hiylasi_4k.mp4`, `oq_chiziqlar_4k.mp4` (`claude/festive-bell-koj11u` branchida). Yangi video uchun shu papkadan nusxa oling, eskisini oʻzgartirmang.

## Uslub
- Siyoh konturli, yorqin 3D multfilm dunyosi va 2D "loviya bosh" personajlar (`web/toon.js`). Harakatlar: `web/mocap.json` (Mixamo).
- Subtitr va ekranda matn yo'q. 0-kadrdan kuchli hook. Sahna 1-4 soniya, kamera doim harakatda, har sahna aytilayotgan so'zni ko'rsatadi.
- 2160x3840, 30 fps, supersampling yo'q. Musiqa va effektlar ovoz ostida, -14 LUFS.

## Bosqichlar
1. `ffmpeg -i ovoz.wav -ar 16000 -ac 1 g16.wav`, keyin `python3 transcribe.py g16.wav words.json` (pip: faster-whisper). U so'zlarning boshlanish kadrini chiqaradi. Uzun ovozda oxiri tushib qolsa, qolgan qismini alohida o'tkazing.
2. `web/story.js`: `TOTAL`, `SHOTS`, `CAMS`, `actorsAt`, `fxAt`, vaqtlar. Joylar: `web/plug.js`.
3. Bir marta `ln -s $(npm root -g) node_modules`. Tez koʻrik varagʻi: `bash sheet.sh varaq.jpg 0,30,60 7`.
4. `python3 audio.py ovoz.wav mix.wav`: ovozga ishlov berilmaydi, faqat musiqa va effektlar ostiga qoʻshiladi.
5. Render, 3 ta parallel jarayon: `RESUME=1 node render.mjs out/frames 0-341 1 0.96` va hokazo.
6. `bash yakunla.sh out/frames mix.wav ../nom`: telefon galereyasiga mos `_4k.mp4` va `_telefon.mp4`. Qoʻlda `ffmpeg` yozmang.
