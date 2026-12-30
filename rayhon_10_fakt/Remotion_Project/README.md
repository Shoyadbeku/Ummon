# Rayhon G‘aniyeva: 10 fakt (Remotion loyihasi)

1920×1080, 30 fps, 13 391 kadr. Kompozitsiya nomi: `Rayhon`.

- `src/Doc.tsx` umumiy yig‘ma va subtitrlar; `src/Footage.tsx` video parchalar, o‘tishlar, manba yozuvlari; `src/Scenes.tsx` xarita, shajara, albom devori va boshqa grafik sahnalar; `src/Overlays.tsx` gapma-gap yozuvlar va yakuniy manbalar.
- `src/data/tl.json` butun vaqt jadvali: so‘zlar, sahnalar, manbalar.
- `audio/` musiqa va effektlarni sintez qilish, ovozni tozalash va mikslash.
- `tools/` tayyorlash skriptlari. `WORKDIR` so‘zini o‘z papkangiz yo‘liga almashtiring.

## Repozitoriyga kirmagan fayllar
`public/c` (kesilgan video parchalar, 463 MB) va `public/mix.wav`. Parchalar uchinchi tomon mualliflik huquqi ostida va hajmi katta. Qayta tiklash:
1. `YouTube_Footage_Sources.csv` dagi videolarni oling, `WORKDIR/dl/<YouTube ID>.mp4` deb saqlang.
2. `plan.py`, so‘ng `prep.py 0 4` … `prep.py 3 4`, so‘ng `mk.py`.
3. `audio/plan.py src/data/tl.json src/Footage.tsx plan.json`, `audio/synth_score.py plan.json ISH`, `audio/mix.sh OVOZ.mp3 ISH public/mix.wav`.
4. `npm ci`, `bash render.sh`.
Subtitrsiz nusxa: `RayhonSubtitrsiz` kompozitsiyasi, buyruq `render.sh` boshida yozilgan.
