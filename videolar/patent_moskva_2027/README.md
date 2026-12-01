# Moskvada patent narxi 2027 — yangiliklar reportaji (montaj loyihasi)

Muallif ovozi (voice-over, 4:57) asosida yig‘ilgan professional yangiliklar uslubidagi video loyihasi.
Bu papkada **tahrirlanadigan loyiha** saqlanadi: storyboard (EDL), grafikalar kodi, audio miks, manbalar ro‘yxati.
Yuklab olingan begona videolar va tayyor MP4 repozitoriyga qo‘yilmagan (mualliflik huquqi va hajm sababli).

## Fayllar

| Fayl | Vazifasi |
|---|---|
| `tools/edit.py` | **Asosiy montaj fayli**: har bir kadr (vaqt, manba, manba ichidagi vaqt, effekt), grafikalar, SFX, ticker |
| `tools/gfx.py` | Motion graphics: lower third, ticker, manba yozuvi, raqamlar, timeline, xarita, formula, kartalar |
| `tools/render_base.py` | Kadrlarni kesish, Ken Burns, rang korreksiyasi → `base.mp4` |
| `tools/compose.py` | Grafika + ovoz + musiqa (sidechain ducking) + SFX → 4K MP4 |
| `tools/music.py` | Original fon musiqasi va SFX sintezi (sampl ishlatilmagan) |
| `tools/snap_dl.js`, `tools/batch.sh`, `tools/list.tsv` | YouTube kliplarini snapyt.app orqali yuklash (Playwright) |
| `hujjatlar/` | Storyboard, manbalar/litsenziyalar, YouTube tavsifi, SRT subtitr, transkripsiya |

## Qayta yig‘ish

```bash
# 1) klip yuklash (list.tsv dagi barcha videolar, 1080p video-only)
bash tools/batch.sh
# 2) ovoz: voice.wav -> audio/voice_clean.wav (ffmpeg: highpass, afftdn, EQ, compressor, loudnorm)
# 3) musiqa/SFX
python3 tools/music.py && python3 tools/sfx_track.py
# 4) kadrlar va yakuniy video
python3 tools/render_base.py
python3 tools/compose.py out/Moskva_patent_2027_4k.mp4   # nomida "4k" bo'lsa 3840x2160
```

Montajni o‘zgartirish uchun `tools/edit.py` dagi `S` (kadrlar) va `O` (grafikalar) ro‘yxatlarini tahrirlang.
