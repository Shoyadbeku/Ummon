# Yorqinxo‘ja Umarov – Remotion Short

1. `npm install`
2. Videolar: `node scripts/loader_download.js <YouTube id>` (Playwright kerak; havolalar `Media_Sources.md` da) → `raw/<id>.mp4`.
3. `python3 scripts/prepare_media.py raw` → `public/yt/`
4. `public/audio/voice_clean.wav` (tozalangan ovoz) bilan `python3 scripts/make_audio.py` → `mix.wav`
5. `npx remotion studio src/index.ts` yoki `npx remotion render src/index.ts Main out/video.mp4`

`remotion.config.ts` dagi brauzer yo‘li bulut muhiti uchun; o‘z kompyuteringizda o‘sha qatorni o‘chiring.
Montaj: `src/shots.json`; sahnalar: `src/Main.tsx`; animatsiyalar: `src/graphics.tsx`.
Begona videolar va ovoz fayllari ochiq repozitoriyga qo‘yilmagan.
