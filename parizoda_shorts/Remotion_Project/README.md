# Remotion loyihasi

`src/shots.ts` — montaj jadvali, `src/Main.tsx` — matnlar va sahnalar vaqti, `src/Scenes.tsx` — grafikalar, `src/Spine.tsx` — 3D umurtqa.

Lavhalar va ovoz repoda yo‘q (mualliflik huquqi va hajm). Qayta yig‘ish:

1. `npm install`
2. Videolar: `node tools/dl.js <ROOT>/dl <YouTubeID>:1080 ...` (loader.to, Playwright kerak)
3. Kesish: `xargs -P4 -L1 tools/cut.sh <ROOT> < tools/shots.txt` → natija `<ROOT>/remo/public/s/`
4. Chuqurlik niqobi: 30-kadr rasmlarini `<ROOT>/m_in/` ga chiqarib, `python tools/matte.py <ROOT>`
5. Audio: tozalangan ovozni `voice_clean.wav` deb saqlab, `python tools/music.py <papka>`; `mix.wav` ni −14 LUFS ga keltirib `public/audio.wav` qiling
6. `npx remotion studio src/index.ts` yoki `npx remotion render src/index.ts Main out.mp4 --gl=swangle`
