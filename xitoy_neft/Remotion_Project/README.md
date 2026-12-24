# Xitoy va neft: hujjatli video loyihasi (Remotion + React + TypeScript)

Montaj ro'yxati `edit/edit.py`, manbalar `edit/sources.py` ichida. Boshqa narsani o'zgartirish shart emas.

1. `npm install`
2. Asl videolarni `../YouTube_Footage_Sources.csv` bo'yicha `raw/<YouTube id>.mp4` qilib yuklang (hajmi va mualliflik huquqi sabab repoga qo'shilmagan)
3. `python3 edit/build.py raw` - `src/scenes.json` va `public/clips/` ni yasaydi
4. `python3 edit/mix.py ovoz.wav MUSIQA_PAPKASI` - `public/mix.m4a`
5. `npm run studio` - ko'rish; `node render.mjs` - 26 bo'lak render; `edit/yakunla.sh` - yakuniy MP4

`CHROME=/yo'l/chrome-headless-shell` berilsa, render taxminan 2 marta tezroq.
Musiqa: Kevin MacLeod (incompetech.com), CC BY 4.0.
