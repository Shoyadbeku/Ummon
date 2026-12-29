# Qatar hujjatli filmi — Remotion loyihasi

1920×1080, 30 fps, 522 s. Kompozitsiya: `Film`.

1. `npm install`
2. `public/clips`, `public/cut`, `public/img/guardian.jpg`, `public/img/pearl.jpg` — mualliflik huquqi sababli repoda yoʻq, `Remotion_Project.zip` ichida bor. Kliplarni oʻzingiz yigʻsangiz: `tools/cut_clips.sh YOUTUBE_PAPKA COMMONS_PAPKA`.
3. Koʻrish: `npx remotion studio`
4. Render: `CHROME=/chromium/yoʻli node tools/render.mjs` (30 s boʻlaklar, uzilsa davom etadi)
5. Ovoz: `python3 audio/synth_score.py audio/timeline.json ISH && python3 audio/mix.py ovoz.mp3 ISH ISH/final.wav`
6. Yakuniy MP4: `bash tools/finish.sh ISH/final.wav` (subtitrli va subtitrsiz)
7. Hujjatlar: `python3 tools/docs.py`

Kadrlar roʻyxati bitta joyda: `tools/shots.py` → `src/shots.json`.
