# "Paxta pul" (4K, vertikal, 41.6 s)

Pul nega qog'ozdan emas, paxta va zig'irdan qilinadi. `../sut_hiylasi/QOLLANMA.md` (claude/festive-bell-koj11u) uslubida.

- `web/story.js`: sahnalar, kamera, personajlar, effektlar. So'zlar boshlanishi: `words.json` (soniyada).
- `web/bank.js`: joylar va buyumlar (bosmaxona, o'rmon, paxtazor, kengash, tikuvchi, maydon, laboratoriya, kirxona, katta sahna).
- `web/toon.js` oxirida yangi kiyim, soch va buyumlar.

1. `ln -s $(npm root -g) node_modules` (repoga qo'shilmaydi).
2. Ko'rik: `bash prev.sh <papka> 0,30,60` va `bash sheet.sh <papka> varaq.jpg 3x1`.
3. Ovoz: `python3 audio.py ovoz.wav mix.wav`. Ovozning o'ziga ishlov berilmaydi, faqat musiqa va effektlar pasayadi.
4. Render: `RESUME=1 node render.mjs <kadrlar> 0-311 1 0.96` va hokazo, 4 ta parallel.
5. `bash yakunla.sh <kadrlar> mix.wav paxta_pul` (telefon galereyasiga mos ikkita fayl).
