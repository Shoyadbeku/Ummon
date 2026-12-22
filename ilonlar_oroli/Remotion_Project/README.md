# Ilonlar oroli — Remotion loyihasi

1920×1080, 30 fps, 421 s (412 s asl ovoz + 9 s manbalar titri). Remotion 4 + React 19 + TypeScript.

## Ishga tushirish
```bash
npm install
npx remotion studio                                   # ko‘rish
npx remotion render src/index.ts Documentary out.mp4  # render
```

`public/clips/` (kesilgan video va foto kliplar) GitHub’ga qo‘yilmagan: hajmi katta va ichida uchinchi tomon materiallari bor. Ular chatda yuborilgan ZIP ichida. ZIP’dagi `public/clips/` papkasini shu yerga ko‘chiring.

## Tuzilishi
- `src/data/timeline.json` — butun montaj: har kadrning vaqti, fayli, manba yozuvi, tovush effekti.
- `src/Documentary.tsx` — taymlayn. `src/components/Graphics.tsx` — xarita va infografikalar. `Overlays.tsx` — manba yozuvi, lower third, shtamp.
- `tools/storyboard.py` — montaj rejasi (asosiy tahrir shu faylda), `sources.py` — manbalar.
- `tools/build.py` → `timeline.json` va kliplar; `parallax.py` — foto uchun 2.5D kamera; `geo.py` — sun’iy yo‘ldosh va dengiz sathi sahnalari.
- `tools/audio.py` — ovozni tozalash, musiqa, effektlar, ducking; `captions.py` — SRT va animatsiyali subtitr; `reports.py` — CSV/MD hisobotlar.
- `tools/render.sh`, `tools/final.sh` — bo‘laklab render, yengil film grain va subtitr bilan yakuniy kodlash.

`tools/` skriptlari ishchi papkadan ishga tushiriladi, bu loyiha u yerda `proj/` nomi bilan turadi. Asl manba fayllar (`img/`, `inat/`, `yf/`, `ia/`) kerak bo‘ladi; havolalar `Authentic_Media_Sources.csv` da.
