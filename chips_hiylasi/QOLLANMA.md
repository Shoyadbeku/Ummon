# Chips hiylasi: qadoq nega yarim bo'sh (38.5 s, 1155 kadr)

Umumiy yo'l-yo'riq: `../sut_hiylasi/QOLLANMA.md` (`claude/festive-bell-koj11u` branchi). Bu papkadagi farqlar:

- `web/kit.js`: umumiy buyumlar (chips qadog'i `bag`, yuzli chips `hero`, `chip`, `cloud`).
- `web/world.js`: 13 ta joy, har biri `SX` dagi o'z x nuqtasida. `web/story.js`: sahnalar, kamera, personajlar.
- Ko'rik: `ln -s $(npm root -g) node_modules`, keyin `HASH="#s0.3" node render.mjs st 0,30,60 1 0.9`.
- Audio: `python3 audio.py ovoz.wav mix.wav`. Ovozga faqat bitta doimiy balandlik beriladi, siqish yo'q. `loudnorm` ishlatilmaydi.
- To'liq render: `RESUME=1 node render.mjs kadrlar 0-384 1 0.96` va hokazo, 4 ta parallel jarayon.
- Yig'ish: `bash yakunla.sh kadrlar mix.wav chips_hiylasi`. 4K va telefon versiyasi chiqadi (galereya uchun level 5.1).
