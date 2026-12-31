# "Temir yo'l ostidagi toshlar" (37.26 s, 1118 kadr)

Uslub va umumiy bosqichlar `sut_hiylasi/QOLLANMA.md` (claude/festive-bell-koj11u branchi) bilan bir xil. Farqlari:
- `web/kit.js`: umumiy shakllar. `web/rail.js`: hamma sahnalar (dala, qurilish, bekat, orzu yo'li, kesim, jarlik, ustaxona, cho'l), poyezd, toshlar (instanced).
- `web/story.js`: kadrlar rejasi, kamera, personajlar. Harakatlanuvchi narsalar (`trainZ`, `tiltAt`, `bendAt` va h.k.) shu yerda, `rail.js` ularni import qiladi.
- `web/main.js`: kontur shader qiya tekisliklarni hisobga oladi, uzoq yer va shpallar qora dog'ga aylanmaydi.
- Tez ko'rik: `./prev.sh 0,30,60 chiqish.jpg 6`.
- To'liq render: 4 jarayon, har biri har to'rtinchi kadrni oladi: `F=$(seq -s, $i 4 1117); RESUME=1 node render.mjs out/frames $F 1 0.96`.
- Ovoz: `audio.py`, keyin `volume` + `alimiter=...:latency=1` (dinamik loudnorm emas). Ovoz fon musiqasidan 8-10 dB baland.
- Yakun: `bash yakunla.sh out/frames mix.wav ../temir_yol` -> `_4k.mp4` va `_telefon.mp4`.
