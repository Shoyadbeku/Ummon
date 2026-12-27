# Rayhon – Remotion loyihasi (1080×1920, 30 fps, 2520 kadr)

```bash
npm install
npx remotion studio src/index.ts                         # tahrirlash
npx remotion render src/index.ts Rayhon out.mp4 --crf 16 # eksport
npx remotion render src/index.ts Rayhon out4k.mp4 --scale 2
```

- `src/Film.tsx` – montaj: fayl oxiridagi `Film` barcha sahnalar, vaqtlar (soniyada) va so'zlarni ushlab turadi; yuqorida har bir maxsus sahna.
- `src/kit.tsx` – qayta ishlatiladigan qismlar: `Shot`, `Cam` (o'tish + kamera), `Big` (kinetik yozuv), `Plate` (ism), `Year` (hisoblagich), `Strip` (kinolenta), `Finish` (grain, vinyetka, light leak).
- `src/map.ts` – xarita chizmalari (Natural Earth, public domain).
- `public/c`, `public/p`, `public/mix.wav` – tayyor kliplar, suratlar va ovoz miksi. Ular mualliflik huquqi sababli gitga qo'yilmagan, chatdagi ZIP ichida bor.
- `tools/cut.py` – manba videolardan aniq soniyalarni kesadi; `tools/mix.py` – ovozni tozalaydi va musiqa/effektlarni yig'adi (ikkalasi `yt/`, `stock/`, `mus/`, `sfx/`, `voice.mp3` turgan papkadan ishga tushiriladi).
- Linux serverda brauzer yo'li `remotion.config.ts` da ko'rsatilgan; o'z kompyuteringizda `setBrowserExecutable` qatorini o'chiring.
