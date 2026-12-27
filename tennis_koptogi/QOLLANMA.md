# "Tennis koptogi" shorti (4K, vertikal, 43 s)

Tayyor video: `../tennis_koptogi_4k.mp4`, telefon uchun `../tennis_koptogi_telefon.mp4`. Uslub `sut_hiylasi` va `qattiq_stullar` bilan bir xil: siyoh konturli 3D multfilm dunyosi, 2D loviya bosh personajlar, subtitr yo'q.

- `web/story.js`: sahnalar jadvali (`SHOTS`, yonida ovozdagi so'zlar), kameralar, personajlar, koptok yo'llari.
- `web/court.js`: joylar: stadion, telestudiya, bo'yoq zavodi, federatsiya zali, bolalar xonasi, retro uy, ko'z laboratoriyasi, tungi shahar.
- `web/toon.js` oxirida: raketka, koptok, lupa, cho'tka, peshonabog', polo.

## Buyruqlar
1. `ln -s $(npm root -g) node_modules`
2. So'z vaqtlari: `ffmpeg -i ovoz.wav -ar 16000 -ac 1 g16.wav`, `python3 transcribe.py g16.wav words.json`. Hugging Face 429 bersa, `model.bin` ni `curl -r` bilan bo'laklab yuklab, papka yo'lini `WhisperModel` ga bering.
3. Tez ko'rik: `bash sheet.sh KORIK 0,30,60 0.25`, natija `KORIK/sheet.jpg`.
4. Ovoz: `python3 audio.py ovoz.wav mix_raw.wav`, keyin `volume` va `alimiter` bilan -14 LUFS, -2 dBTP. Fon ovozdan 8-14 dB past.
5. Render: `for k in 0 1 2; do RESUME=1 node render.mjs KADRLAR $k-1291 3 0.96 & done; wait`
6. Yig'ish: `bash yakunla.sh KADRLAR mix.wav tennis_koptogi`. Boshqa `ffmpeg` buyrug'i yozmang, telefon galereyasi qoidasi `../CLAUDE.md` da.
