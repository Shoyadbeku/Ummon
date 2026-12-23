# Simdagi sharlar

Elektr simlaridagi to'q sariq sharlar haqidagi multfilm-short (1351 kadr, 30 fps, 2160x3840).
Asos: `sut_hiylasi/QOLLANMA.md` uslubi (konturli 3D dunyo + 2D qahramonlar).

- `web/valley.js` — daryo vodiysi, ustunlar, simlar, sharlar, vertolyot, samolyot
- `web/story.js` — sahnalar (SHOTS, kadrlar ovozdagi so'zlarga bog'langan), kamera, qahramonlar, yorug'lik
- `web/toon.js` — 2D qahramonlar, kiyim va buyumlar
- `sheet.sh` — tez ko'rik: `bash sheet.sh <papka> <ustun> <f1,f2,..> s0.3 400`

## Yig'ish
```
RESUME=1 node render.mjs <kadrlar> 0-1350 1 0.96     # 3 ga bo'lib parallel yuritish mumkin
python3 audio.py ovoz.wav raw.wav                    # musiqa + effektlar; ovoz faqat doimiy koeffitsiyent oladi
ffmpeg -i raw.wav -af volume=1.9dB -ar 48000 mix.wav # -14.5 LUFS
bash yakunla.sh <kadrlar> mix.wav <nom>              # <nom>_4k.mp4 va <nom>_telefon.mp4
```
RESUME mavjud kadrni qayta chizmaydi: sahna o'zgarsa, o'sha kadrlarni avval o'chiring.
Yakuniy video faqat `yakunla.sh` bilan yig'iladi (H.264 level 5.1 dan oshmasin, telefon galereyasi uchun).
