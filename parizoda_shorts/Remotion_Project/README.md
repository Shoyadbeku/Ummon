# Remotion loyihasi (V2)

`src/Main.tsx` — sahnalar jadvali, `src/V2.tsx` — har bir jumla sahnasi, `src/fx.tsx` — effektlar (so‘zana o‘tish, parda, shisha, nur izi, kinetik matn), `src/Spine.tsx` — 3D umurtqa, `src/track.json` — yuz/qo‘l tracking nuqtalari. `src/shots.ts` V1 dan qolgan.

Lavhalar, ovoz va Mixkit fayllari repoda yo‘q (huquq va hajm). Qayta yig‘ish (`ROOT` — ishchi papka, loyiha `$ROOT/remo` da):

1. `npm install`
2. Videolar: `node tools/dl.js $ROOT/dl <YouTubeID>:1080 ...` (loader.to, Playwright)
3. Oddiy kadrlar: `xargs -P4 -L1 tools/cut.sh $ROOT < tools/shots.txt`
4. Speed-ramp kadrlar: `$ROOT/v2` ichida `ROOT=$ROOT python bake.py` (cv2, ffmpeg)
5. Tracking: `track.py` (mediapipe); fondan ajratish: `matte2.py h1 n1 r2 u1 s1 b4` (rembg), so‘ng `key.py`
6. Audio: `v2/mus/551.mp3`, `v2/sfx/*.mp3` (Mixkit), `beat.py`, so‘ng `mix2.py <voice_clean.wav papkasi>` → −14 LUFS → `public/audio.wav`
7. `public/freeze.jpg` — h1 kadrining qotgan rasmi
8. `npx remotion render src/index.ts Main out.mp4 --gl=swangle`
