# Milliarderlarning yer osti boshpanalari — YouTube documentary (Remotion)

16:9 · 1920×1080 · 30 fps · H.264/AAC · 9:54 — built on the author's original Uzbek narration.

## Layout
- `src/` — Remotion + React + TypeScript
  - `Documentary.tsx` — timeline: scenes, source labels, lower-thirds, audio mix (voice, score, SFX)
  - `components/Clip.tsx` — footage shot with slow documentary camera move / grade
  - `components/Graphics.tsx` — original motion graphics: icon cards, maps (Natural Earth), counters, split screen, credits
  - `components/Overlays.tsx` — `SourceLabel` (on-screen "Manba: … / YouTube"), `Tag` lower-third, grain, vignette, flash
  - `data/storyboard.json`, `data/sources.json` — generated, do not edit by hand
- `tools/storyboard.py` — **the edit**: one line per shot, aligned to narration timestamps
- `tools/sources_meta.py` — verified metadata for each YouTube source
- `tools/build.py <downloads_dir>` — cuts the short clips (FFmpeg) into `public/clips/`, writes storyboard.json and the CSV/SRT deliverables
- `tools/synth_audio.py` — original (royalty-free) score and SFX
- `tools/transcript_uz.txt` — corrected Uzbek Latin transcript with timings (source of Subtitles.srt)
- `deliverables/` — reports, CSVs, SRT, description sources

## Rebuild
```bash
npm install
# download the 15 source videos via snapyt.app into some folder as <youtubeId>.mp4 (list in deliverables/YouTube_Download_Report.md)
python3 tools/build.py /path/to/downloads
python3 tools/synth_audio.py public/audio 595     # music + SFX
# public/audio/voice.m4a = enhanced original narration (see Quality_Report.md for the FFmpeg chain)
npx remotion render src/index.ts Documentary out/master.mp4 --crf=17
ffmpeg -i out/master.mp4 -c:v libx264 -crf 25 -maxrate 3M -bufsize 6M -preset slow -c:a aac -b:a 192k -movflags +faststart Final_YouTube_Video_16x9.mp4
```
Clips and downloads are not committed (size / third-party footage).
