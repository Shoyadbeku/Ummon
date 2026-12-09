# Surgun va Mehr — Remotion hujjatli film loyihasi

7 daqiqa 42 soniyalik kinematik YouTube hujjatli filmi: diktor ovozi + 60 ta rasm → Remotion (React + TypeScript) montaji → 1080p H.264 MP4 (<100 MB).

## Tuzilishi

```
src/
  index.ts, Root.tsx        Composition "Documentary" (1920×1080, 30 fps)
  Documentary.tsx           timeline: kadrlar, grafika, subtitr, film ko‘rinishi, audio
  components/
    Shot.tsx                kamera harakati (push-in, pull-out, pan, tilt, focus pull, drift,
                            2.5D parallax) + o‘tishlar (dissolve, dip, whip+motion blur,
                            blur-zoom, flash, light leak, wipe, iris)
    Atmosphere.tsx          light sweep, god rays, tuman, chang zarralari, uchqunlar
    Captions.tsx            so‘z darajasida sinxron dinamik subtitrlar
    KineticText.tsx         kinetik tipografiya: mask reveal, raqam sanash, shtamp, iqtibos
    Titles.tsx              bosh sarlavha, bob kartalari, lower thirds, yakuniy karta
    FilmLook.tsx            vinyetka, film grain, yagona ton, letterbox, flash
  data/timeline.json        GENERATSIYA qilinadi (tools/build_timeline.py)
tools/
  grade_images.py           har bir rasm uchun alohida color grading
  depth_maps.py             Depth-Anything-V2 bilan parallax uchun old plan maskalari
  transcript_whisper.json   Whisper large-v3 so‘z vaqtlari
  transcript_uz.py          qo‘lda tekshirilgan o‘zbekcha matn (subtitrlar shu yerdan)
  build_timeline.py         montaj qarorlari: kadrlar ro‘yxati, matnlar, boblar, musiqa, SFX
audio/
  synth_score.py            original orkestr-ambient musiqa va SFX (noldan sintez — mualliflik huquqi muammosiz)
  mix.py                    ovoz tozalash/EQ/de-esser/kompressiya, ducking, -14 LUFS mastering
render.sh                   to‘liq pipeline + <100 MB yetkazib berish kodlashi
```

## Qayta render qilish

```bash
npm install
pip install numpy scipy pillow torch transformers   # faqat rasm/ovozni qayta ishlash uchun
./render.sh                                           # mavjud public/ fayllari bilan
# yoki yangi material bilan:
./render.sh yangi_ovoz.mp3 rasmlar_papkasi/
```

Faqat montajni o‘zgartirish: `tools/build_timeline.py` dagi ro‘yxatlarni tahrirlang →
`python3 tools/build_timeline.py` → (musiqa/SFX vaqtlari o‘zgarsa `audio/` skriptlari) →
`npx remotion studio src/index.ts` da ko‘ring → `./render.sh`.

> Eslatma: manba media (diktor ovozi, 60 ta rasm) va ulardan hosil bo‘ladigan katta fayllar
> (`public/img`, `public/depth`, `public/audio`) repozitoriyga qo‘yilmagan — ular
> `./render.sh <ovoz.mp3> <rasmlar_papkasi>` bilan qayta yaratiladi. Tayyor film: `../film/`.
