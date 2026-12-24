# "Sariq plitka" (4K, vertikal multfilm-short)

Taktil (bo'rtma) sariq plitkalar tarixi. Umumiy tartib: `claude/festive-bell-koj11u` branchidagi `sut_hiylasi/QOLLANMA.md`. Bu papka mustaqil ishlaydi.

- `web/story.js`: 29 sahna, kameralar, personajlar (`CAST`), harakat va effektlar. Kadrlar aytilgan so'zlarga bog'langan.
- `web/sets.js`: yapon ko'chasi, metro, kengash zali, chorraha, temir yo'l kesishmasi, ustaxona, kichik sayyora, zamonaviy shahar. `path()` bo'rtma plitkalarni yasaydi (`dots` yoki `bars`).
- `web/kit.js`: shakllar uchun kichik yordamchi. `web/main.js` da yassi yuzalar ufqda qorayib ketmasligi uchun kontur hisobi tuzatilgan.
- Tez ko'rik: `ln -s $(npm root -g) node_modules`, keyin `HASH="#s0.2" node render.mjs st 0,30,60 1 0.9`.
- Tovush: `python3 audio.py ovoz.wav raw.wav`, keyin `ffmpeg -i raw.wav -af volume=-0.5dB mix.wav`. Ovozga `loudnorm` qo'llanmaydi, u ovoz dinamikasini o'zgartiradi.
- To'liq render: 4 ta parallel jarayon, `RESUME=1 node render.mjs out/frames <kadrlar> 1 0.95`.
- Yakun: `bash yakunla.sh out/frames mix.wav sariq_plitka` (4K va telefon fayli).
