# Shina siri (shinadagi yeyilish belgisi)

31.2 soniya, 937 kadr. Umumiy uslub `sut_hiylasi` bilan bir xil: siyoh konturli 3D dunyo, 2D loviya bosh personajlar, subtitr va yozuv yo'q.

- `web/shina.js`: joylar (zavod, ariqcha ichi, yoqilg'i shoxobchasi, garaj, yo'l, sahna), shina (`tyre`, `userData.wear(0..1)` yeyilishni ko'rsatadi) va mashina (`jeep`).
- `web/story.js`: sahnalar vaqti, kamera, personajlar, effektlar.
- Tez ko'rik: `bash prev.sh out/st 0,60,120 0.25` (4 ta parallel jarayon).
- Ovoz: `python3 audio.py ovoz.wav out/mix.wav`. Ovozning o'zi ishlanmaydi, fon undan har joyda past.
- Render: `RESUME=1 node render.mjs out/frames 0-312 1 0.96` va hokazo, 4 ta jarayon.
- Yig'ish faqat `bash yakunla.sh out/frames out/mix.wav ../shina_siri` bilan: 4K va telefon fayllari chiqadi, daraja 5.1 dan oshmaydi.
