# "Sariq bochkalar" (4K, vertikal, 41.4 s, 1242 kadr)

Umumiy qo'llanma `sut_hiylasi/QOLLANMA.md` da. Bu papkada faqat farqlar:

- `web/highway.js`: yangi joylar: trassa va beton ustunlar (x=0), kesilgan bochkalar (200), garaj (300), poyga treki (400), yo'l idorasi (500). Mashinalar: `open`, `sedan`, `van`, `race`; `wreck: 1` old qismini pachoqlaydi.
- `web/story.js`: sahnalar, kamera, personajlar. Bochkalar `barrelsAt(f)`, mashinalar `carsAt(f)`, qolgan buyumlar `propsAt(f)`. `burst` = bochka yorilganidan keyin o'tgan kadr.
- `audio.py ovoz.wav mix.f32`: ovozga faqat o'zgarmas balandlik beriladi, siqish va limiter yo'q. Keyin: `ffmpeg -f f32le -ar 48000 -ac 2 -i mix.f32 mix.wav`.
- Render: `ln -s $(npm root -g) node_modules`, so'ng `RESUME=1 node render.mjs out/frames 0-413 1 0.96` va hokazo, 3 ta parallel jarayon.
- Yig'ish faqat `bash yakunla.sh out/frames mix.wav sariq_bochkalar` bilan (H.264 daraja 5.1, telefon galereyasi uchun).
