# Katta aravacha (4K multfilm-short, 36.97 s, 1109 kadr)
- `web/story.js`: sahnalar, kamera, personajlar, muhim kadrlar (`K`). `web/world.js`: joylar va buyumlar (do'kon, hovli, ofis, spiral, ko'cha, tangalar, ikki o'lchamdagi aravacha).
- Ko'rik: `ln -s $(npm root -g) node_modules`, keyin `OUT=papka bash sheet.sh nom 0,30,60`.
- Ovoz: `python3 audio.py ovoz.wav mix.wav` (ovozga faqat bitta doimiy balandlik beriladi, musiqa va effektlar undan ~13 dB past).
- Render: `RESUME=1 node render.mjs out/frames 0-1108 3 0.96` (3 jarayon: 0-, 1-, 2- dan boshlab).
- Yig'ish: `bash ../sut_hiylasi/yakunla.sh out/frames mix.wav katta_aravacha`.
