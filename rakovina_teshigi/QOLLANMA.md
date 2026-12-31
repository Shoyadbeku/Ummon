# Rakovina teshigi (35.4 s, 1063 kadr, 4K)

Umumiy qoidalar: `claude/festive-bell-koj11u` branchidagi `sut_hiylasi/QOLLANMA.md`. Bu videoga xos fayllar:

- `web/hammom.js`: zavod (x=0), hammom (x=100), rakovina kesimi (x=300), suv bosgan xona (x=400), teshik ichi (x=500), sahna (x=600). `sink()` va `setSink()` suv sathi, jo'mrak, girdob, tiqin va o'rdakchani boshqaradi.
- `web/mahluq.js`: 2D tomchi, havo va mikrob personajlari.
- `web/story.js`: 22 sahna, kameralar, personajlar, effektlar.

## Yig'ish
1. `ln -s $(npm root -g) node_modules`
2. Tez ko'rik: `bash prev.sh out/st 0,100,200 600,700,800`
3. Ovoz: `bash ovoz.sh ovoz.wav mix.wav` (ovoz ustida effekt yo'q, faqat umumiy balandlik va cho'qqi cheklagich)
4. Render: `bash full.sh out/frames` (to'xtab qolsa, qayta ishga tushirilganda davom etadi)
5. `bash yakunla.sh out/frames mix.wav video`: `video_4k.mp4` va `video_telefon.mp4`
