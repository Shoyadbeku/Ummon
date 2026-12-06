# Reportaj: «Oltiariq — harakatdagi traktordan g‘ildirak ajralib chiqdi»

Ovozli matn (4:58) asosida yangiliklar va hujjatli reportaj uslubida yig‘ilgan YouTube videosi. Hammasi kod bilan yig‘ilgan, shuning uchun loyihani to‘liq qayta yaratish va tahrirlash mumkin.

> Diqqat: audio faylning nomi «Neytron yulduzining aql bovar qilmas og‘irligi», lekin ovozdagi matn **Oltiariqdagi traktor voqeasi** haqida. Video audio mazmuniga qarab qilindi.

## Fayllar

| Fayl | Tavsif |
|---|---|
| `oltiariq_reportaj_1080p.mp4` | Tayyor video: 1920×1080, 25 fps, H.264 + AAC, 5:05 (repo uchun siqilgan nusxa) |
| `storyboard.md` | Har bir sahna: timecode, ovoz matni, kadr, manba havolasi, o‘tish effekti |
| `manbalar.md` | Barcha materiallar, URL, muallif, litsenziya; tekshirilmagan da’volar ro‘yxati |
| `youtube_tavsif.txt` | Sarlavha variantlari, tavsif, boblar (chapters), creditlar, teglar |
| `subtitrlar_uz.srt` | O‘zbekcha subtitr (YouTube’ga alohida yuklash uchun) |
| `transkript.tsv` | Tuzatilgan transkript, vaqt belgilari bilan |
| `build/` | Tahrirlanadigan loyiha: `timeline.py` (storyboard = kod), `gfx.py` (grafika), `engine.py` (render), `audio.py` (ovoz, musiqa, SFX) |

## Qayta yig‘ish (tahrirlash)

```bash
pip install numpy pillow
export ASSETS=/yo‘l/assets
bash build/fetch_assets.sh                                   # materiallarni yuklab olish
python3 build/audio.py OVOZ.mp3 /tmp/audio 305               # ovoz tozalash + musiqa + SFX + mix (-14 LUFS)
cd build && python3 render.py video /tmp/out/reportaj 4      # video (4 parallel bo‘lak)
ffmpeg -i /tmp/out/reportaj.video.mp4 -i /tmp/audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -movflags +faststart final.mp4
python3 render.py stills 12.5 60 145                          # alohida kadrlarni tekshirish
python3 gen_docs.py                                          # storyboard.md va SRT ni yangilash
```

Matnni, vaqtni yoki kadrni o‘zgartirish uchun `build/timeline.py` dagi tegishli `shot(...)` yoki `over(...)` qatorini tahrirlang. Kanal belgisi `BRAND` muhit o‘zgaruvchisi bilan beriladi (standart: `SADO STUDIO`, audio fayl nomidan olingan).

## Ovoz ishlovi

High-pass 75 Hz → shovqin kamaytirish (afftdn) → EQ (250 Hz −2.5 dB, 3.2 kHz +2.5 dB) → kompressor 3:1 → limiter. Musiqa ovozga sidechain orqali bog‘langan: gap ketayotganda pasayadi. Yakuniy mix −14 LUFS, true peak ≤ −1.4 dBTP (YouTube normasi).

## Halol cheklovlar

- **Real voqea videosining o‘zi yo‘q.** Rasmiy YHXB Telegram postidagi video veb-ko‘rinishda yuklanmaydi, chunki fayl juda katta. Kun.uz Instagram videosiga esa ruxsat va kirish yo‘q. Shuning uchun voqeaning **haqiqiy kadri sifatida rasmiy postning muqova kadri** (kuzatuv kamerasi) ishlatildi. U zoom, belgilash va sharh bilan 7 ta sahnada qo‘llandi. Harakatni ko‘rsatish uchun aniq «GRAFIK REKONSTRUKSIYA · TAXMINIY SXEMA» deb belgilangan animatsiya qo‘shildi. To‘liq videoni Telegram ilovasidan olib, ruxsat bilan qo‘shsangiz, reportaj ancha kuchayadi (`manbalar.md` da qaysi oraliqlarga qo‘yish yozilgan).
- **Illyustrativ kadrlar** (Mixkit) voqea joyida olinmagan. Ular ekranda «ILLYUSTRATIV KADR», arxiv fotolar esa «ARXIV FOTO» deb belgilangan.
- **4K emas, 1080p.** Promptdagi shart bo‘yicha 4K faqat material sifati imkon bersa olinishi kerak edi. Bepul B-rolllarning ko‘pi 720p, rasmiy kadr esa 621×351 px. Shuning uchun halol 1080p tanlandi: grafika 1080p da tiniq.
- **Mualliflik huquqi:** materiallar ochiq litsenziyali yoki manbasi ko‘rsatilgan holda jurnalistik maqsadda, qisqa va qayta ishlangan shaklda ishlatildi. Bu **copyright claim yoki strike bo‘lmasligiga kafolat emas**: Fair Use avtomatik ruxsat emas.
