# Aylanma eshik (4K, vertikal, 43.3 s)

Tayyor video: `../aylanma_eshik_4k.mp4` va `../aylanma_eshik_telefon.mp4`. Uslub: siyoh konturli yorqin 3D multfilm dunyosi, 2D loviya bosh personajlar.

- `web/story.js`: 23 ta sahna, kameralar, personajlar. Koordinatalar har joyning o'ziga nisbatan, siljish `OX` dan qo'shiladi.
- `web/tower.js`: osmono'par bino va ko'cha, foye, bino kesimi (issiq havo oqimi), tepadan aylanma eshik, qozonxona va tangalar. `flow`: shamol va issiq havo o'qlari.
- `web/toon.js` oxiri: qishki kiyimlar, me'mor, bino egalari, havo-bulut (`airGiant`).
- Bosqichlar: `ln -s $(npm root -g) node_modules`, tez ko'rik `./sheet.sh /tmp/k 0,60,120 0.25`, to'liq render `bash render4.sh out/frames` (4 jarayon, taxminan 50 daqiqa).
- Ovoz: `python3 audio.py ovoz.wav mix.wav`. Ovoz kesilmaydi va siqilmaydi, faqat bitta doimiy koeffitsiyentga ko'paytiriladi.
- Yig'ish faqat `bash yakunla.sh out/frames mix.wav ../aylanma_eshik` bilan (telefon galereyasi qoidasi: `../CLAUDE.md`). Chatga ikkala fayl yuboriladi.
