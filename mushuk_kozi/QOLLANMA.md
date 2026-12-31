# Mushuk ko'zi (yo'l qaytargichlari ixtirosi)

Asosiy qo'llanma `claude/festive-bell-koj11u` branchidagi `sut_hiylasi/QOLLANMA.md`. Bu papkadagi farqlar:

- `web/yol.js`: barcha joy va buyumlar (tungi yo'l, ustaxona, vazirlik, yuk mashinasi, makro g'ildirak, qismlarga ajratish, egri yo'l). Joylar `story.js` dagi `set` nomi bilan yoqiladi.
- `web/story.js`: `SHOTS`, `CAMS`, `carsAt` (mashinalar), `macroAt` (g'ildirak, bosilish, qovoq), `actorsAt`, `fxAt`.
- `web/main.js`: bir tekislikdagi uzoq yo'l qoraymaydi, kontur tumanda so'nadi, yorug' joylar rangi buzilmaydi.

## Buyruqlar
1. `ln -s $(npm root -g) node_modules`
2. Ko'rik: `bash korik.sh st 0,30,60 8` (3 jarayon, `st/varaq.jpg`). Butun video: `SC=0.15 WD=160 bash korik.sh all $(seq -s, 3 8 1141) 24`.
3. Ovoz: `python3 audio.py ovoz.wav mix.wav`. Asl ovoz o'zgarmaydi, faqat ostiga musiqa va effekt qo'shiladi. `loudnorm` ishlatilmaydi.
4. Render: `for k in 0 1 2; do RESUME=1 node render.mjs out/frames $k-1141 3 0.96 & done; wait` (taxminan 40 daqiqa).
5. Yig'ish: `bash yakunla.sh out/frames mix.wav mushuk_kozi` (4K va telefon nusxasi, daraja va hajm tekshiruvi bilan).
