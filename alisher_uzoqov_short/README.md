# Alisher Uzoqov — 7 fakt (Shorts / Reels / TikTok)

Remotion + React + TypeScript loyihasi. 1080×1920, 30 fps, H.264 + AAC, ~62.7 s (original ovoz uzunligi).

## Tuzilma
- `src/AlisherShort.tsx` — asosiy kompozitsiya: 13 sahna, vaqtlar ovozga kadrma-kadr moslangan (`SC` jadvali).
- `src/components/` — `Clip` (Ken Burns), `fx` (grain, vinyetka, glitch, flash, punch-in, whip-pan, shake, VHS), `type` (kinetik matn, slam, fakt-badge, counter, muhr, pill, ikonalar), `MapGraphic` (O‘zbekiston xaritasi, Toshkent→Turkiya parvoz yoyi).
- `public/clips/` — snapyt.app orqali yuklangan va kesilgan footage (36 klip).
- `public/audio/` — `voice_clean.wav` (tozalangan ovoz), `music.wav`, `sfx.wav`, `mix.wav` (yakuniy miks).
- `audio_src/synth.py` — original musiqa va SFX sintezi.
- `deliverables/` — SRT, storyboard, manbalar, sifat hisoboti.

## Ishga tushirish
```bash
npm install
npm run studio      # brauzerda tahrirlash
npm run render      # out/Final_Video.mp4
```
`remotion.config.ts` dagi `setBrowserExecutable` yo‘li shu muhitga xos — boshqa kompyuterda o‘chirib qo‘ying.

## Audio zanjiri (ffmpeg)
Ovoz: highpass 75 Hz → afftdn shovqin kamaytirish → EQ (250 Hz −2 dB, 3.2 kHz +2.5 dB, 7 kHz −2.5 dB de-essing) → kompressor 3:1 → limiter → loudnorm −15 LUFS.
Miks: musiqa ovozga sidechain-ducking bilan, SFX, yakuniy loudnorm −14 LUFS / −1.2 dBTP.
