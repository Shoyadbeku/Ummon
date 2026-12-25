# Alisher Fayz – 9:16 Short

- `remotion/` – Remotion + React + TypeScript loyihasi (`src/Main.tsx` – montaj, `src/Wall.tsx` – bo‘r va bo‘yoq).
- `audio/` – ovozni tozalash, musiqa va effektlar sintezi (`make_audio.py`, `cues.json`).
- `tools/` – yuklash, lavha tayyorlash, render, yakuniy kodlash va tekshiruv skriptlari.
- `Media_Sources.md`, `Storyboard.md`, `Quality_Report.md`, `Subtitles.srt`.

Lavhalar (`remotion/public/clips`), Daryo suratlari va ovozlar git’da yo‘q: ular himoyalangan yoki katta.

```
cd remotion && npm ci
python ../audio/make_audio.py ovoz.mp3 ../audio/cues.json chiqish && cp chiqish/mix.wav public/
node ../tools/loader_to_yuklash.js <youtube_id>          # dl/ papkasiga
python ../tools/prep_clips.py dl public/clips
../tools/render.sh raw.mp4 && ../tools/yakunla.sh raw.mp4 public/mix.wav Final_Video.mp4
../tools/qc.sh Final_Video.mp4 qc
```
