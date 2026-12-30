# Krossovkadagi qo'shimcha teshik: multfilm-short

34,6 s, 1038 kadr, 30 fps, 2160x3840. Uslub va dvijok `sut_hiylasi` loyihasidan (claude/festive-bell-koj11u).

- `web/shoe.js`: 3 metrlik krossovka (shakl formulalari, teshiklar, bog'ich)
- `web/foot.js`: katta oyoq
- `web/world.js`: sahnalar (zavod, do'kon, stadion, yechinish xonasi, klinika va boshqalar)
- `web/story.js`: kadrlar jadvali, kamera, personajlar, effektlar (so'zlar vaqtiga bog'langan)
- `audio.py`: musiqa va effektlar; ovozga faqat bitta doimiy balandlik beriladi

## Tartib
1. `python3 audio.py voice.wav mix_raw.wav`
2. Tez ko'rish: `SC=0.5 bash prev.sh <papka> 0,30,60`
3. Render: `RESUME=1 node render.mjs frames 0-259` (4 ta oraliqni parallel yuriting, taxminan 1 soat)
4. Yig'ish: `bash yakunla.sh frames mix.wav ../krossovka_teshigi`. `_4k` va `_telefon` fayllari chiqadi, ikkalasini ham yuboring.
