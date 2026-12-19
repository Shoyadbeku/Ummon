# Sherali Jo'rayev — 10 ta fakt (Remotion loyihasi)

1920×1080, 30 fps, H.264/AAC. React + TypeScript + Remotion 4.

## Tuzilishi
- `src/storyboard.json` — har bir kadr: vaqt, manba, kamera harakati, manba yorlig'i, nima uchun tanlangani.
- `src/Documentary.tsx` — asosiy kompozitsiya (kadrlar, pastki yozuvlar, manba yorliqlari, grain).
- `src/components/` — `Media` (Ken Burns, blur-fon), `Overlays` (SourceLabel, LowerThird), `Graphics` (fakt kartalari, xarita, hisoblagich, vaqt chizig'i, titrlar).
- `pipeline/` — transkripsiya, storyboard, klip kesish, musiqa/SFX sintezi, audio miks skriptlari.
- `tools/snapyt_dl.js` — YouTube havolasini snapyt.app'ga joylab yuklab oluvchi Playwright skripti.

## Qayta yig'ish
Media fayllar (`public/clips/*.mp4`, `public/audio/mix.wav`) repoga qo'shilmagan (hajmi katta).
1. `node tools/snapyt_dl.js <youtube_url> dl/<id>.mp4 720` — `storyboard.json` dagi har bir manba uchun.
2. `python pipeline/cut.py` — kliplarni kesish; `pipeline/music.py`, `pipeline/mix.py` + ffmpeg — audio.
3. `npm install && npm run render`.

Shriftlar: Montserrat, Playfair Display, Inter (SIL OFL).
