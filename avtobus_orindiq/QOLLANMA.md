# Avtobus oʻrindigʻi (4K, vertikal, 39.87 s)

Tayyor video: `../avtobus_orindiq_4k.mp4`. Umumiy uslub va bosqichlar: `claude/festive-bell-koj11u` branchidagi `sut_hiylasi/QOLLANMA.md`.

## Fayllar
- `web/story.js`: sahnalar, kamera, personajlar, effektlar (1196 kadr).
- `web/city.js`: yangi joylar. Avtobus saloni, koʻcha, mato ustaxonasi, metro, hakamlar sahnasi, yashirin koʻz, yaqin oʻrindiq, depo.
- `web/toon.js` oxiri: yangi bosh kiyim, kiyim, buyum va chang maxluqchalari.
- `audio.py`: musiqa va effektlar. Ovozga faqat bitta doimiy balandlik koeffitsiyenti beriladi, siqish va limiter yoʻq.

## Qayta yigʻish
1. `ln -s $(npm root -g) node_modules` (repoga qoʻshilmaydi).
2. Koʻrik: `HASH="#s0.25" node render.mjs st 0,30,60 1 0.9`.
3. Render, 3 ta parallel jarayon: `RESUME=1 node render.mjs frames 0-398 1 0.96`, `399-797`, `798-1195`.
4. `python3 audio.py ovoz.wav mix.wav`.
5. `bash yakunla.sh frames mix.wav ../avtobus_orindiq` (4K level 5.1 va 1080p telefon nusxasi).
