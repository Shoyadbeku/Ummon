# Shorts video (Remotion)

1. `npm install`
2. Manbalarni yuklash: `node tools/loader.js <papka>/<nom>.mp4 <youtube id>` (nomlar va ID lar: `docs/Media_Sources.md`)
3. Lavhalarni kesish: `python3 tools/clips.py <papka>` (`tools/shots.json`)
4. Ovoz miksi: `python3 tools/mix.py voice.mp3 public/mix.wav` (`src/sfx.json`)
5. Ko‘rish: `npm run studio`; render: `npx remotion render src/index.ts Shorts out/raw.mp4 --muted --crf=14`
6. Yakunlash: `bash yakunla.sh out/raw.mp4 public/mix.wav out/Final_Video.mp4`

Sahnalar va vaqtlar `src/Main.tsx` dagi `T` ro‘yxatida, grafika `src/scenes.tsx` da. Lavhalar repoga qo‘shilmagan (mualliflik huquqi).
