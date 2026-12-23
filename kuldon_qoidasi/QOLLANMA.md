# Samolyotdagi kuldon (4K, vertikal, 39.6 s)

Tayyor video: `../kuldon_qoidasi_4k.mp4` va `../kuldon_qoidasi_telefon.mp4`. Umumiy tartib: `../sut_hiylasi/QOLLANMA.md`. Bu yerda faqat yangi narsalar:

- `web/story.js`: 23 ta sahna. Kamera va personaj koordinatalari har joyning o'ziga nisbatan yoziladi, siljish `OX` dan qo'shiladi.
- `web/plane.js`: salon, hojatxona, eshik, angar, osmon, axlat qutisi va kuldon (yaqindan), qoida kitobi, dizayn studiyasi, spiral. Umumiy tutun va olov: `plume`, `puff`, `flame`.
- `web/toon.js`: yangi kiyim va buyumlar (`hawaii`, `stew`, `steward`, `beret`, `quiff`, `cig`, `hammer`, `ashP`).
- `web/main.js`: soyalashdan oldin rang 1 dan oshmaydi (olov ustidagi yashil dog'lar shu bilan yo'qoldi).
- Tez ko'rik: `./sheet.sh /tmp/k 0,60,120 0.25` (4 ta parallel jarayon).
- Ovoz: `python3 audio.py ovoz.wav mix.wav`. Ovoz siqilmaydi va kesilmaydi, faqat bitta doimiy koeffitsiyentga ko'paytiriladi, shuning uchun `loudnorm` kerak emas.
- **Galereya (majburiy):** yig'ish faqat `bash ../sut_hiylasi/yakunla.sh out/frames mix.wav kuldon_qoidasi` bilan, chatga ikkala fayl yuboriladi (`../CLAUDE.md`).
