# Banka gumbazi (43.2 s, 1297 kadr)

Umumiy qo'llanma: `../sut_hiylasi/QOLLANMA.md`. Bu papkadagi yangi fayllar:
- `web/kit.js`: umumiy quruvchilar va parametrik alyumin banka (`k` gumbaz, `b` bo'rtish, `s` shishish, `cut` kesma ko'rinish).
- `web/world.js`: zavod, ichimlik do'koni bor maydon, fizika laboratoriyasi, banka ichi, tosh ko'prik, kesma sahna.
- `web/story.js`: sahnalar, kameralar, personajlar, effektlar. `words.json`: so'zlar vaqti.
- `audio.py ovoz.wav raw.wav`: musiqa va effektlar, keyin `loudnorm=I=-14:TP=-2`.
- Render: `ln -s $(npm root -g) node_modules`, so'ng `RESUME=1 node render.mjs KADRLAR 0-1296 4 0.96` (0, 1, 2, 3 dan boshlab 4 ta jarayon). Yig'ish: `bash ../sut_hiylasi/yakunla.sh KADRLAR mix.wav NOM`.
