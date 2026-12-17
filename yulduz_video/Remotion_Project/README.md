# Yulduz Usmonova — 10 fakt (Remotion loyihasi)

- `src/Documentary.tsx` — asosiy kompozitsiya (1920×1080, 30 fps), `src/data/timeline.json` asosida.
- `scripts/storyboard.py` — barcha sahnalar (vaqt, manba, YouTube parcha vaqti). `--cut` bilan `public/media/` ga parchalarni kesadi (manba fayllar snapyt.app orqali yuklangan; `DL_DIR` muhit o‘zgaruvchisi).
- `public/audio/mix.wav` — tozalangan asl ovoz + original musiqa/SFX (−14 LUFS).
- `public/fonts/` — Playfair Display va Montserrat (SIL OFL).

```
npm install
python3 scripts/storyboard.py --cut     # DL_DIR=<yuklangan mp4 papkasi>
npm run render
```
