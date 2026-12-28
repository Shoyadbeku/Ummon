# Pul siri (38 s, 1146 kadr)

Banknotadagi 5 ta yashirin halqacha haqidagi multfilm-short. Tayyor video: `../pul_siri_4k.mp4`, telefon uchun `../pul_siri_telefon.mp4`.
Banknota to'qima: matn va raqamsiz, halqachalar joylashuvi ham haqiqiy naqsh nusxasi emas.

- `web/money.js`: 9 ta joy (studiya, bank, maydon, galereya, nusxa xonasi, dunyo xaritasi, foto dastur, chip ichi, sex).
- `web/story.js`: sahnalar, kamera, personajlar. Koordinatalar har joyning o'ziga nisbatan.
- `audio.py ovoz.wav mix.wav`: musiqa va effektlar. Ovozga faqat bitta doimiy balandlik koeffitsiyenti qo'llanadi.

Yig'ish:
1. `ln -s $(npm root -g) node_modules` (repoga qo'shilmaydi)
2. Ko'rik: `HASH="#s0.25" node render.mjs st 0,30,60 1 0.9`
3. Render, 4 ta parallel jarayon: `RESUME=1 node render.mjs out/frames 0-286 1 0.96` va hokazo
4. `bash yakunla.sh out/frames mix.wav ../pul_siri`
