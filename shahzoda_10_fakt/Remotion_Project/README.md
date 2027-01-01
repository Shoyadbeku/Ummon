# Shahzoda: 10 ta fakt (Remotion)

16:9, 1920×1080, 30 fps, 13 887 kadr (462,9 s). Kliplar va ovoz mualliflik huquqi sababli repoda yo‘q.

1. `npm i`
2. `python3 tools/timeline.py` — sahnalar rejasi → `src/data/shots.json`
3. `python3 tools/cut_clips.py <yuklangan_mp4_papkasi>` — manbalarni kesadi (`<YouTube id>.mp4`)
4. `python3 tools/score.py <voice.mp3> public/audio/mix.wav` — ovozni tozalaydi, musiqa va SFX yaratadi
5. `python3 tools/captions.py <asr.json>` va `python3 tools/font.py` — SRT, so‘zma-so‘z yonadigan ASS subtitr va shrift
6. `bash tools/render.sh` — bo‘laklab render (uzilsa, qolgan joyidan davom etadi)
7. `SUBS=out/subs.ass bash tools/finalize.sh` — yakuniy MP4 (`SUBS`siz: subtitrsiz; `H=720`: kichik nusxa)
8. `python3 tools/qc.py <film> <voice.mp3>` va `python3 tools/reports.py`
