---
title: Ummon Hujjatli
emoji: 🗺️
colorFrom: red
colorTo: yellow
sdk: docker
app_port: 7860
pinned: false
---

# Ummon Hujjatli: AI hujjatli video muharriri

Ovoz faylini (MP3, WAV, M4A) yuklaysiz. Tizim uni avtomatik ravishda animatsion hujjatli MP4 videoga aylantiradi. Videoda sun'iy yo'ldosh xaritalari, ajratib ko'rsatilgan davlatlar, tilga olingan odamlar va joylarning haqiqiy rasmlari, portret kartochkalar, raqam hisoblagichlari, o'tishlar, musiqa va effektlar bo'ladi.

Hammasi protsessorda (GPU kerak emas), bepul va ochiq manbalar bilan ishlaydi.

## Ikki uslub

- **tez** (standart): qisqa "reels/shorts" uslubi. Video birinchi kadrdan hook bilan boshlanadi: sun'iy yo'ldosh xaritasida davlat yorqin rangga bo'yalgan bo'ladi va kamera tez yaqinlashadi. Har 1–2 soniyada yangi rasm yoki raqam kartasi chiqadi va oldingi karta tepaga, stekka suriladi. Kamera davlatlar va shaharlar orasida uchadi. Pastda bitta so'zli subtitr turadi. "Dunyo" so'zida kamera globusga chiqadi. Oxirida esa "Keyingi qaysi davlat?" savoli uchun boshqa davlatlar ketma-ket yonib o'chadi.
- **klassik**: sekinroq hujjatli film uslubi: portret kartalar, galereya, nomli yorliqlar va whip o'tishlar.

Namuna: `namuna/shvetsiya_tez_9x16.mp4` (tez) va `namuna/shvetsiya_9x16.mp4` (klassik).

## Qanday ishlaydi

| Qadam | Nima bo'ladi | Texnologiya |
|---|---|---|
| 1. Ovoz | Audio (va ixtiyoriy ssenariy matni) yuklanadi | FastAPI |
| 2. Tahlil | Nutq matnga aylanadi, har bir so'z vaqti bilan | faster-whisper `large-v3` (CPU, int8) |
| 3. Sahnalar | Matn tushuniladi: shaxslar, davlatlar, shaharlar, kompaniyalar, voqealar haqiqiy Wikidata yozuvlariga bog'lanadi; raqamlar topiladi (`10 mln kishi`, `1943`, `$2,5 mlrd`); sahnalar tuziladi | Wikipedia/Wikidata, o'zbekcha qo'shimchalar qoidalari, ixtiyoriy Gemini |
| 4. Tasvirlar | Har bir mavzu uchun aynan o'zining haqiqiy rasmi (Wikidata P18), logotipi, Commons'dagi tegishli rasmlar va arxiv videolari topiladi; muallif va litsenziya yozib olinadi | Wikimedia Commons API |
| 5. Render | Har bir kadr chiziladi: sun'iy yo'ldosh xaritasi, davlatni ajratish, kamera parvozi, shahar belgisi, yo'nalish chizig'i, portret kartochka, fotoga sekin zoom (Ken Burns), kartochkalar galereyasi, hisoblagichlar, «whip» o'tishlar | OpenCV + NumPy, FFmpeg (H.264) |
| 6. MP4 | Ovoz, musiqa (kod yaratadi) va effektlar aralashtiriladi: musiqa ovoz ostida pasayadi, umumiy balandlik −14 LUFS | FFmpeg |

**Tasvir mosligi qoidalari** (kodda):
- Har bir tasvir **nomi aytilgan soniyada** chiqadi (so'zlar vaqti bo'yicha) va keyingi mavzugacha turadi.
- Faqat Wikidata'da haqiqatan mavjud yozuvlar ko'rsatiladi. Topilmagan nom tasvirlanmaydi, hech narsa to'qib chiqarilmaydi.
- Qo'shimcha rasmlarning fayl nomida mavzu nomi bo'lishi shart: uzoqdan bog'liq rasmlar olinmaydi.
- Odamning rasmi bo'lmasa, uning davlati xaritada ko'rsatiladi. Narsaning rasmi bo'lmasa, u chiqqan davlat ko'rsatiladi. Tasodifiy stok rasmlar ishlatilmaydi.
- Hech narsa nomlanmagan jumlada video hikoyaning asosiy davlatiga (masalan, Shvetsiya) qaytadi.

**Ssenariy matnini qo'yish tavsiya etiladi.** Whisper o'zbekcha nomlarni ko'pincha noto'g'ri yozadi (masalan, «Stokholmda» o'rniga «xamsi ta xalimda» deb eshitdi). O'qilgan matnni qo'ysangiz, uning aniq so'zlari Whisper vaqtlariga moslanadi (noaniq moslash) va nomlar ishonchli topiladi.

## Hugging Face Space'ga joylash (iPad'dan ham bo'ladi)

1. huggingface.co → **New Space** → SDK: **Docker** → Hardware: **CPU basic (bepul)**.
2. Shu `documentary/` papkasidagi barcha fayllarni Space'ga yuklang (`app/`, `data/`, `scripts/` papkalari bilan). Shu `README.md` Space'ni sozlaydi (`sdk: docker`, `app_port: 7860`).
3. Qurish tugagach (5–10 daqiqa), Space sahifasini oching, ovozni yuklang va **YARATISH** tugmasini bosing.

Ixtiyoriy sozlamalar: **Settings → Variables and secrets**:

| Nomi | Vazifasi |
|---|---|
| `WIKIMEDIA_TOKEN` | api.wikimedia.org'dan bepul shaxsiy token. Wikimedia so'rov chegarasi oshadi, rasm qidirish tezlashadi. **Tavsiya etiladi.** |
| `GEMINI_API_KEY` | Bepul Gemini kaliti: ssenariysiz ham nomlarni yaxshiroq aniqlaydi. Kalitni interfeysda ham kiritish mumkin. |
| `PEXELS_API_KEY`, `PIXABAY_API_KEY` | Bepul kalitlar. Keyingi versiyalar uchun; hozircha faqat Wikimedia Commons ishlatiladi. |
| `WHISPER_MODEL` | `large-v3` (standart, eng aniq) yoki `large-v3-turbo` (tezroq) |
| `RENDER_WORKERS` | Parallel render qilinadigan sahnalar soni (standart: protsessorlar sonining yarmi) |
| `RESEARCH_BUDGET_S` | Rasm qidirish uchun eng ko'p vaqt, soniyada (standart 600) |

## Tezlik va narx

| Narsa | Narxi | Cheklov |
|---|---|---|
| HF Space CPU basic | Bepul | 2 vCPU, 16 GB RAM. 48 soat ishlatilmasa uxlaydi. Disk vaqtinchalik: **tayyor videoni darhol yuklab oling.** |
| HF Space CPU upgrade | Pullik, soatbay (joriy narxni HF narxlar sahifasida tekshiring) | 8 vCPU: taxminan 3–4 marta tezroq |
| Wikidata, Wikipedia, Commons | Bepul | Anonim so'rovlar cheklanadi (HTTP 429). Token chegarani oshiradi. |
| EOX Sentinel-2 cloudless 2016 | Bepul (CC BY 4.0, muallif videoda va `credits.txt` da ko'rsatiladi) | Sun'iy yo'ldosh xarita plitkalari |
| NASA GIBS Blue Marble | Bepul (jamoat mulki) | Zaxira xarita |
| Natural Earth | Bepul (jamoat mulki) | Davlat chegaralari |
| Gemini API | Ixtiyoriy; bepul darajasi bor | Cheklovlar o'zgarib turadi; ai.google.dev'da tekshiring |
| Musiqa va effektlar | Bepul: kod yaratadi | Hech kimdan olinmagan |

Taxminiy vaqt (CPU basic, 2 vCPU):
- Whisper `large-v3`: audio uzunligidan taxminan 3–4 marta ko'p.
- Render: 1080×1920 da audio uzunligidan taxminan 6 marta ko'p.
- 1 daqiqalik ovoz taxminan 10–15 daqiqa, 5 daqiqalik ovoz taxminan 50–70 daqiqa davom etadi.

4 protsessorli muhitda 37 soniyalik sinov: matnga aylantirish ~1 daqiqa, render ~2 daqiqa.

## Interfeys

- Joriy qadam (1–6), davomiylik, sahnalar soni, topilgan nomlar soni, tasvirlar soni va jarayon chizig'i.
- **Matn**, har bir **sahna** (turi, vaqti, mavzusi, kichik rasmi) va **Qayta yaratish** tugmasi. U o'sha mavzuning boshqa haqiqiy rasmini yoki boshqa kamera harakatini tanlaydi va faqat shu sahnani qayta render qiladi.
- Videoni ko'rish, **MP4 yuklab olish**, 16:9 (YouTube 1920×1080) versiyasini ham yaratish va **Manbalar** (`credits.txt`).
- iPad o'lchamida sinalgan moslashuvchan dizayn; Safari kattalashtirmasligi uchun kiritish maydonlarida 16px shrift.

## Natija

- MP4, H.264 (yuv420p, CRF 20), AAC 192 kbit/s, 30 FPS, `+faststart`.
- 9:16 1080×1920 (standart) yoki 16:9 1920×1080.
- `credits.txt` va `sources.json`: har bir rasmning muallifi, litsenziyasi va Commons sahifasi.

## Kompyuterda ishga tushirish

```bash
cd documentary
pip install -r requirements.txt          # ffmpeg ham kerak
uvicorn app.server:app --port 7860        # http://localhost:7860
# yoki buyruq qatoridan:
python3 scripts/run_local.py ovoz.mp3 --script matn.txt --aspect 9:16
```

## Cheklovlar (ochiq aytilgan)

- **MapLibre GL JS / Remotion ishlatilmadi.** Ikkalasi ham har bir kadrni chizish uchun headless Chrome va WebGL talab qiladi: bepul CPU serverda bu juda sekin va ishonchsiz, Remotion esa kompaniyalar uchun pullik litsenziya talab qiladi. Xuddi shu effektlar (sun'iy yo'ldosh asosi, vektor chegaralar, kamera parvozi, nurli chegara, belgi, yo'nalish) Python/OpenCV'da chiziladi, har bir kadr ~0,1 soniyada.
- **Tarixiy chegaralar** (imperiyalar, urushlar) yo'q: faqat bugungi chegaralar (Natural Earth). Keyinroq tarixiy GeoJSON qo'shish mumkin.
- **Internet Archive** filmlari avtomatik olinmaydi: ularning litsenziya ma'lumoti ishonchsiz. Arxiv videolar faqat Wikimedia Commons'dan olinadi, u yerda litsenziya aniq belgilangan.
- Wikimedia umumiy bulut IP manzillaridan keladigan anonim so'rovlarni cheklaydi. Rasm belgilangan vaqtda yuklanmasa, o'sha sahna begona rasm emas, xarita bilan almashtiriladi. `WIKIMEDIA_TOKEN` bu muammoni hal qiladi.
- Ssenariysiz Whisper kam uchraydigan o'zbekcha nomlarni noto'g'ri eshitishi mumkin; bunday nomlar tasvirlanmay qolishi mumkin.

## Fayllar

```
app/server.py      veb API va interfeysni berish
app/pipeline.py    qadamlar, ish holati (job.json), sahnani qayta yaratish, 16:9 eksport
app/transcribe.py  faster-whisper, so'zlar vaqti, ssenariyni moslash
app/analyze.py     nomlar → Wikidata, raqamlar, sahna rejasi
app/wikidata.py    Wikidata/Wikipedia bog'lash, o'zbekcha qo'shimchalar, joy nomlari lug'ati
app/research.py    Commons rasm/videolari, litsenziyalar, (ixtiyoriy) Pexels/Pixabay
app/maps.py        sun'iy yo'ldosh plitkalari, Merkator proyeksiyasi, ajratish, yo'nalish, belgi
app/scenes.py      xarita, portret, foto, galereya, video kadrlari; hisoblagichlar
app/graphics.py    matn, kartochkalar, soyalar, qatlamlarni birlashtirish
app/audio.py       yaratilgan musiqa, whoosh/impact/riser/pop/tick, aralashtirish
app/render.py      sahnalarni parallel render, o'tishlar, birlashtirish, ovoz qo'shish
app/web/           interfeys (HTML/CSS/JS)
data/              Natural Earth chegaralari, davlat va shaharlarning o'zbekcha/inglizcha nomlari
scripts/           ma'lumot yaratuvchi, buyruq qatori orqali ishga tushirish
```
