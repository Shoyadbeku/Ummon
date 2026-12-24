# Soxta tugma (4K, vertikal multfilm-short)

Liftdagi hech narsaga ulanmagan "eshikni yopish" tugmasi haqidagi hikoya. 41,7 soniya, 1251 kadr. Uslub: siyoh konturli 3D dunyo va 2D personajlar, subtitr va ekran matni yo'q.

- `web/story.js`: sahnalar vaqti, kameralar, personajlar, effektlar.
- `web/lifts.js`: joylar (zavod, liftlar ombori, panel ichi, tugma yaqindan, foye, kengash xonasi, laboratoriya, uchar lift, asab o'lchagichi).
- `web/toon.js`: personajlar. `web/kit.js`: umumiy shakllar. `audio.py`: musiqa va effektlar.

## Ishga tushirish
1. `ln -s $(npm root -g) node_modules`
2. Tez ko'rik: `bash prev.sh st 0,100,200 0.2`, varaq: `python3 sheet.py st a.jpg 3 240 0,100,200`
3. Ovoz: `python3 audio.py ovoz.wav mix_raw.wav`, so'ng -14 LUFS ga keltiring (`mix.wav`).
4. Render (4 ta parallel jarayon): `RESUME=1 node render.mjs out/frames 0-312 1 0.95` va hokazo.
5. `bash yakunla.sh out/frames mix.wav ../soxta_tugma` ikkita fayl chiqaradi: `_4k.mp4` va `_telefon.mp4` (telefon galereyasi uchun level 5.1 dan oshmaydi).
