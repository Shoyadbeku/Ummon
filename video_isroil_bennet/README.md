# Isroil: Bennet o‘z fraksiyasida yolg‘iz qoldi (5:52)

Yangiliklar-hujjatli uslubidagi YouTube videosi. Muallifning ovozli matni (iCloud’dagi WAV) asosida tayyorlangan.

| Fayl | Nima |
|---|---|
| `isroil_bennet_youtube.mp4` | Repozitoriya uchun siqilgan nusxa (1080p). YouTube’ga yuklash uchun to‘liq sifatli nusxa alohida yuborilgan. |
| `storyboard.md` | To‘g‘rilangan ovoz matni va har bir kadrning timecode’i, manbasi |
| `manbalar_va_tavsif.md` | YouTube description (bo‘limlar + manbalar), barcha video/foto havolalari va litsenziyalari |
| `loyiha/` | Montajni qayta yig‘ish uchun skriptlar (tahrirlanadigan loyiha) |

## Loyihani qayta yig‘ish

1. Kliplarni yuklab olish (snapyt.app orqali, Playwright bilan): `node loyiha/snapdl.js "https://www.youtube.com/watch?v=<ID>" yt/<ID>.mp4 1`. ID’lar `manbalar_va_tavsif.md` da.
2. Portretlar Wikimedia Commons’dan `img/` ga (`bennett.jpg`, `netanyahu.jpg`, `eisenkot.jpg`, `lapid.jpg`, `knesset.jpg`, `plenum.jpg`, `bneibrak.jpg`), France 24 / AP kliplaridan uchta kadr `frames/` ga, Natural Earth chegaralari `geo/mideast.json` ga.
3. Rasm treki: `python3 loyiha/build.py picture.mp4`. Storyboard `build.py` dagi `SB` ro‘yxatida: kadrni almashtirish uchun manba va boshlanish vaqtini o‘zgartirish kifoya.
4. Musiqa va effektlar: `python3 loyiha/audio_synth.py build/`.
5. Miks va eksport: ovoz (tozalangan) + musiqa (sidechain ducking) + effektlar, −14 LUFS, so‘ng rasm bilan birlashtirish (buyruqlar `storyboard.md` boshida tasvirlangan).

Talablar: Python 3, Pillow, numpy, scipy, ffmpeg (libx264), Inter shrifti.
