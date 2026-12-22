# Qora nuqtalar

Nega avtomobil old oynasi chetida qora chiziq va nuqtalar bor: 40,4 soniyalik vertikal multfilm (`../qora_nuqtalar_4k.mp4`). Umumiy tartib: `../sut_hiylasi/QOLLANMA.md`.

- `web/world.js`: zavod, dizayn studiyasi, kanyon yo'li, yelim kesimi, issiqlik devori, hovli; mashina va old oyna modellari.
- `web/story.js`: 24 sahna, kameralar, personajlar. `web/toon.js` oxirida yangi bosh kiyimlar, yelim va quyosh personajlari.
- Ovoz: `python3 audio.py ovoz.wav mix_raw.wav`. Ovozning o'zi o'zgarmaydi, musiqa va effektlar undan taxminan 9 dB past; keyin faqat cho'qqilar uchun `alimiter=limit=0.87:level=false`.
