# Adidas va Puma: aka-uka Dasslerlar (Remotion loyihasi)

1920×1080, 30 fps, 450 s. React + TypeScript + Remotion 4.0.380.

## Tuzilishi
- `src/storyboard.json` — 170 ta kadr: vaqt, manba, manba vaqti, kamera harakati, yorliq, tanlash sababi.
- `src/Documentary.tsx` — asosiy kompozitsiya. Ovoz kompozitsiyada yo'q, u ffmpeg bilan qo'shiladi.
- `src/components/` — `Media` (Ken Burns, xira fon), `Overlays` (`SourceLabel`, `LowerThird`), `Graphics` (xarita, sana, yerto'la, reyting, titrlar va boshqalar).
- `pipeline/` — ssenariy vaqtlari, storyboard, klip kesish, musiqa/SFX sintezi, audio miks, subtitr, hisobotlar.
- `tools/` — `ld.js` (loader.to), `iadl.sh` (archive.org), `map.js`, `stills.js` va `sheet.py` (kadr tekshiruvi).

## Qayta yig'ish
Klip, surat va audio fayllar repoda yo'q: ular katta va bir qismi begona mualliflik huquqi ostida. Manzillar: `../Authentic_Media_Sources.csv`.
Skriptlar quyidagi joylashuvni kutadi: `dl/`, `ia/`, `img/`, `voice.mp3` ish papkasida, `proj/pl/` = `pipeline/`, `proj/rp/` = shu loyiha.
1. `node tools/ld.js <youtube_id> dl/<id>.mp4 720` va `bash tools/iadl.sh`
2. `python3 storyboard.py`, `storyboard.json` ni `src/` ga ko'chiring, `python3 cut.py`
3. `python3 music.py && python3 mix.py && python3 subs.py`
4. `npm install && npx remotion render src/index.ts Documentary out.mp4 --muted`, so'ng ffmpeg bilan `mix.wav` va (xohlasangiz) `subs.ass` ni qo'shing. `tools/enc.py` bo'laklab render qilingan versiyani shu tarzda birlashtiradi.

Shriftlar: Montserrat, Playfair Display, Inter (SIL OFL).
