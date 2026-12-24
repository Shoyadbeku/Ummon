# Ozodbek Nazarbekov — Shorts (Remotion)
- `npm install`, keyin `npx remotion studio src/index.ts` — tahrirlash.
- `CHROME=<chrome-headless-shell yo'li> bash render.sh` — to'liq render → `Final_Video.mp4`. Faqat ovoz o'zgarsa: `bash finish.sh`.
- `src/Video.tsx` — sahnalar va vaqtlar; `src/scenesA.tsx`, `src/scenesB.tsx` — sahnalar; `src/lib.tsx` — umumiy effektlar.
- `audio/make_audio.py` + `audio/sfx.json` — ovozni tozalash, musiqa, SFX → `public/audio/mix.wav`.
- Vazir rasmi: suratni `public/img/naz.jpg` ga qo'ying va `src/portrait.ts` da `PORTRAIT='img/naz.jpg'` qiling — siluet o'rniga chiqadi.
