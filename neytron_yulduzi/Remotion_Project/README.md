# Kazino va stavka ilovalari — hujjatli video (Remotion)

Yakuniy video: 1920×1080, 30 fps, H.264 + AAC. Asos — muallifning original ovozi (`public/audio/voice.m4a`).

## Tuzilishi

```
src/
  Root.tsx, Documentary.tsx    kompozitsiya: sahnalar, ovoz, musiqa (ducking), SFX, subtitrlar
  Credits.tsx                  yakuniy titrlar (manbalar avtomatik)
  data/subtitles.ts            transkripsiya + vaqt kodlari (subtitr va SRT shu yerdan)
  data/sources.ts              har bir media: URL, muallif, litsenziya, ekrandagi label, autentiklik dalili
  data/timeline.tsx            storyboard: har bir sahna audio vaqtiga bog‘langan
  components/core.tsx          Footage, Photo (2.5D Ken Burns), SourceLabel, LowerThird, Kicker, Grain…
  components/Subtitles.tsx     kuydirilgan subtitrlar
  scenes/graphics.tsx          motion graphics (ruletka, near-miss, LDW, dofamin, simulyatsiya…)
scripts/
  fetch_footage.sh             arxiv filmlarini Internet Archive’dan yuklab, parchalarni qayta kesadi
  clips.tsv                    parchalar ro‘yxati (manba, boshlanish, davomiylik)
  synth.py                     original musiqa va SFX sintezi
  transcribe.py                Whisper large-v3 transkripsiya
  make_reports.py              SRT, CSV, TXT hisobotlarni yaratadi
  stills.mjs                   tekshiruv uchun kadrlar
```

## Ishga tushirish

```bash
npm install
./scripts/fetch_footage.sh          # public/footage/ ni tiklaydi (repoda saqlanmaydi)
npm run studio                       # tahrirlash / ko‘rish
npm run render                       # out/Final_YouTube_Video_16x9.mp4
python3 scripts/make_reports.py ..   # hisobotlarni qayta yaratish
```

Arxiv parchalari ommaviy repoda alohida saqlanmaydi: ular faqat hujjatli film kontekstida, fair use asosida ishlatiladi (`../Fair_Use_Assessment.md`).
