# Zohid — «Ummon» asoschisi (Remotion loyihasi)

A 9:16 (1080×1920, 30 fps) short video, about 91 s long. It uses the user's own narration together with real footage of Zohid.

## Tuzilma
- `src/ZohidUmmon.tsx` — asosiy kompozitsiya: kadrlar, kinetik matnlar, chaqnashlar, audio miks (ovoz, musiqa, SFX, zal)
- `src/Graphics.tsx` — grafik komponentlar: Kinetic, StrikeList, BigWord, Counter, YearRoll, DayNight, UmmonLogo, TrackList, ECG, Glitch, Quote, LocationPin, EndCard…
- `src/Shot.tsx` — 16:9 manbani 9:16 ga joylash, Ken Burns, rang gradatsiyasi, kirish effekti
- `src/shots.json` — 43 ta kadr (vaqt, manba, kirish nuqtasi, kadrlash)
- `scripts/cut_clips.py` — `public/yt/*` dan `public/cuts/*` ni kesib oladi
- `deliverables/` — Storyboard, Subtitles.srt, Media_Sources, Quality_Report

## Qayta yig'ish
```bash
npm install
# 1) public/yt/ ga Media_Sources.md dagi videolarni snapyt.app orqali <ID>.mp4 nomi bilan yuklang
python3 scripts/cut_clips.py
# 2) Studio
npm run studio
# 3) Render (muhitda Chromium bo'lsa)
REMOTION_BROWSER=/path/to/chrome-headless-shell npx remotion render ZohidUmmon out/Final_Video_raw.mp4 --crf=17 --audio-bitrate=320k
# 4) Yakuniy loudness (≈ −14 LUFS) va faststart
ffmpeg -i out/Final_Video_raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 256k -ar 48000 -movflags +faststart Final_Video.mp4
```
