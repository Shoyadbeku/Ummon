# Klaviatura chiziqlari

F va J tugmalaridagi ikki kichik chiziq haqida multfilm short (1268 kadr, 30 fps, 2160x3840).
Uslub: `sut_hiylasi/QOLLANMA.md` (siyoh konturli 3D dunyo, 2D loviya bosh personajlar). Ekranda yozuv yo'q, shuning uchun tugmalar ham harfsiz.

## Fayllar
- `web/world.js`: joylar (ulkan klaviatura, zavod, chizma xonasi, idora, tungi xona), qo'llar, buyumlar
- `web/story.js`: sahnalar (`SHOTS`), kamera (`CAMS`), personajlar, barmoq harakati
- `web/toon.js`: 2D personajlar; `web/mocap.json`: Mixamo harakatlari
- `audio.py`: sintez qilingan musiqa va effektlar; ovozga faqat bitta doimiy balandlik beriladi
- `words.json`: ovozdagi so'zlar vaqti (`transcribe.py` natijasi)

## Yig'ish
```
ln -s "$(npm root -g)" node_modules            # commit qilinmaydi
HASH="#s0.4" node render.mjs korish 0-1267 40  # tez ko'rish
bash grid.sh korish2 0,224,577 0.3 3           # kontakt varaq
for k in 0 1 2 3; do RESUME=1 node render.mjs KADRLAR $k-1267 4 0.96 & done; wait
python3 audio.py ovoz.wav mix.wav
cd .. && bash sut_hiylasi/yakunla.sh KADRLAR mix.wav klaviatura_chiziqlari
```
4K kadr 7 soniya atrofida; 4 ta jarayon bilan to'liq render bir soatga yaqin.
RESUME=1 bor kadrlarni tashlab o'tadi: sahna tuzatilsa, avval o'sha kadrlarni o'chiring.
