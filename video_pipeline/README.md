# Xarita + kartochka video pipeline

Sizning ovozingizdan vertikal (9:16) qisqa video yasaydi. Videoda sun'iy yo'ldosh xaritasi bo'ladi. Kamera bir davlatdan keyingisiga uchib o'tadi, davlat rangga bo'yaladi. Siz ismni aytgan paytda shu odamning rasm kartochkasi chiqadi, subtitrlar esa so'zma-so'z ko'rinadi.

```
ovoz + matn + rasmlar  →  Whisper (so'z vaqtlari)  →  timeline.json  →  kadrlar  →  final.mp4
```

## O'rnatish

```bash
cd video_pipeline
pip install -r requirements.txt     # ffmpeg ham kerak
```

Birinchi ishga tushirishda Natural Earth chegaralari (13 MB), Whisper modeli va xarita bo'laklari yuklab olinadi. Hammasi `cache/` papkasida saqlanadi.

## Kirish fayllari (`input/` papkasi)

| Fayl | Nima |
|---|---|
| `voice.mp3` | Sizning ovozingiz (mp3, wav, m4a, ogg ham bo'ladi) |
| `script.json` | Davlatlar va odamlar ro'yxati (namunasi: `example/script.json`) |
| `matn.txt` | Ixtiyoriy. Ovozda o'qigan matningiz. Berilsa, subtitrlar aynan shu yozuvda chiqadi va ismlar aniqroq topiladi. O'zbekcha uchun **tavsiya etiladi** |
| `images/*.jpg` | Odamlarning rasmlari. Rasm topilmasa, bosh harflar yozilgan vaqtinchalik kartochka chiqadi |
| `music.mp3` | Ixtiyoriy fon musiqasi. Ovoz bor joyda avtomatik pasayadi |

Namunadan boshlash:

```bash
cp -r example input        # keyin input/voice.mp3 va input/images/ ni qo'shing
```

### `script.json`

```json
{
  "language": "uz",
  "scenes": [
    {"country": "Amerika", "iso": "USA", "color": "#7B2FF7", "aliases": ["AQSH"],
     "people": [{"name": "Anjelina Joli", "image": "images/joli.jpg"}]},
    {"country": "O'zbekiston", "iso": "UZB", "question": true}
  ]
}
```

- `country` — ovozda aytiladigan nom. Qo'shimchalar ham taniladi: "Amerikada", "Italiyada".
- `iso` — davlatning ISO3 kodi (USA, GBR, FRA, ITA, CHN, UZB...). Xaritada shu davlat bo'yaladi.
- `aliases` — davlatning boshqa nomlari (ixtiyoriy).
- `color` — bo'yoq rangi. Berilmasa, rang palitradan olinadi.
- `people[].fit` — `cover` (standart: rasm kartochkani to'ldiradi), `contain` (logotip kesilmaydi, `bg` fonda markazga qo'yiladi) yoki `auto` (rasm bo'yiga qarab tanlanadi). `bg: "auto"` bo'lsa, fon rangi rasm chetidan olinadi.
- `people[].bg`, `fg` — rasm bo'lmasa, brend rangidagi yozuvli kartochka chiqadi.
- `people[].say` — ism ovozda boshqacha aytilsa, qidiriladigan so'zlar. Masalan `["Monika"]`.
- `question: true` — yakuniy savol sahnasi. Davlat bo'yalmaydi, ustida nomi katta va shaffof harflarda yoziladi.
- `zoom` — odamlar ko'rsatilayotganda qanchalik yaqinlashish (standart 1.8).
- `label` — savol sahnasida yoziladigan nom.

### Hook va subtitr

```json
"subtitles": false,
"hook": {"collages": [
  {"start": 0, "until": ["o'n"], "into": true},
  {"say": ["butun"], "until": ["Uyingizdagi"], "into": true}
]}
```

- `subtitles: false` (yoki `--no-subs`) — subtitrsiz video.
- `collages` — barcha kartochkalar ekranga portlab chiqadi. `start: 0` bo'lsa, birinchi kadrdanoq ko'rinadi. `count` — kollajda ko'rsatiladigan kartochkalar soni (ko'p bo'lsa teng oraliqda tanlanadi). `until` so'zida yo'qoladi, `into: true` bo'lsa, davlat ichiga so'rilib kiradi. Hook bor bo'lsa, kamera kosmosdan davlatga sho'ng'ib kiradi.
- `titles` — ixtiyoriy katta sarlavhalar (`text`, `say`/`start`, `count` sanagich).

## Ishga tushirish

```bash
python make_video.py --preview          # 1) tez tekshiruv: output/preview/*.png
python make_video.py                    # 2) to'liq video: output/final.mp4 (1080x1920)
python make_video.py --res 720          # tezroq, 720x1280
python make_video.py --model medium     # o'zbekcha ovoz uchun aniqroq (sekinroq)
```

Har bir ishga tushirishda `output/timeline.json` yoziladi. Unda har bir davlat va odam qaysi soniyada chiqishi ko'rsatilgan. Biror vaqt noto'g'ri bo'lsa, shu faylni tahrirlang va qayta ishga tushiring:

```bash
python make_video.py --timeline output/timeline.json
```

Qaysi ism ovozda topilmagani konsolda `[ogohlantirish]` sifatida ko'rsatiladi.

## Ovoz yozish bo'yicha maslahatlar

- Har bir gapni bir xil qolipda ayting: "*Davlat*da *Ism*, *Ism* va *Ism* bor."
- Davlat nomini gap boshida ayting. Kamera shu so'zda keyingi davlatga uchadi.
- Oxirgi savolni alohida gap qilib ayting ("Xo'sh, O'zbekistonda kim bor?"). Kamera shu gap boshlanganda uchadi.
- `matn.txt`ga aynan o'qigan matningizni yozing. Shunda subtitrlarda imlo xatosi bo'lmaydi.

## Tovush va hajm

- O'tish tovushlari avtomatik qo'shiladi: kamera uchganda "vush", kartochka chiqqanda "pop", hook boshida zarba. Ular dasturning o'zida sintez qilinadi. Balandligi `--sfx-db -8` bilan sozlanadi, o'chirish uchun `--no-sfx` yoki script.json'da `"sfx": false`.
- Fayl hajmi `--crf 25` (18 = eng sifatli va katta, 28 = kichik) va `--maxrate 3M` bilan boshqariladi. Standart sozlamada 1 daqiqalik video taxminan 20 MB bo'ladi.

## Boshqa sozlamalar

- Shrift: `fonts/` papkasiga `Poppins-ExtraBold.ttf` yoki `Montserrat-ExtraBold.ttf` qo'ysangiz, o'sha ishlatiladi (yoki `--font yo'l`). Qo'yilmasa, Inter ExtraBold ishlatiladi.
- Xarita manbasi: standart holatda Esri World Imagery. Video tavsifiga **"Xarita: Esri, Maxar, Earthstar Geographics"** deb yozing. Boshqa manba ishlatish: `--tiles "https://.../{z}/{x}/{y}.jpg"`.
- Rasmlar: mualliflik huquqi muammosi bo'lmasligi uchun erkin litsenziyali rasmlardan foydalaning (masalan Wikimedia Commons).

## Tezlik

4 yadroli protsessorda 45 soniyalik 1080p video taxminan 3–4 daqiqada tayyor bo'ladi. `--res 720` bilan ikki baravar tezroq ishlaydi.

## Tuzilishi

```
make_video.py     buyruq qatori: transkripsiya → timeline → render → ovoz
vp/speech.py      Whisper, matn bilan moslashtirish, davlat/ism vaqtlarini topish
vp/geo.py         Natural Earth chegaralari, Web Mercator
vp/tiles.py       xarita bo'laklarini yuklash, keshlash va kadrga yig'ish
vp/render.py      kamera, davlatni bo'yash, kartochkalar, subtitr
example/          o'zbekcha namuna (script.json, matn.txt)
```
