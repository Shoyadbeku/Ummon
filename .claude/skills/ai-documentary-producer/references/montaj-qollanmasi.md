# Montaj qo'llanmasi

## 1. Ritm

| Parametr | 9:16 Shorts (namuna) | 16:9 hujjatli |
|---|---|---|
| O'rtacha sahna | 3–5 s | 5–8 s |
| Maksimal statik kadr | 2.5 s (harakatsiz) | 4 s |
| Yangi vizual hodisa | har 0.5–1.5 s | har 2–3 s |
| Keskin kesimlar | kam — uzluksiz kamera | ko'proq, lekin motivatsiyali |

Montaj diktor ovoziga bo'ysunadi: tasvir jumla boshlanishidan 0.1 s oldin almashadi (`storyboard-yaratish.py`), karta/shahar
nomi aytilgan so'zda chiqadi. Pauzalarda — kamera harakati yoki SFX, lekin yangi ma'lumot emas (tomoshabin "nafas oladi").

## 2. Sahnalar ketma-ketligi (grammatika)

- **Umumiy → o'rta → yirik:** xarita (qayerda) → rasm (qanday joy) → kartochka/yirik plan (nima).
- **Savol → javob:** sahna oxirida ochilgan savol keyingi sahna boshida javob topadi.
- **Kontrast:** yorqin xaritadan keyin to'q rangli rasm, tez ritmdan keyin sekin sahna.
- **Yo'nalish mantig'i:** sayohat G'arbga bo'lsa, panorama ham chapga (xaritada G'arb chapda).

## 3. Render texnik sozlamalari (standart)

| Parametr | Qiymat |
|---|---|
| Format | **9:16, 1080×1920** (standart); 16:9 1920×1080 — `"format": "16:9"` |
| FPS | 30 |
| Konteyner | MP4, `+faststart` (moov boshida — YouTube/web uchun tez ochiladi) |
| Video | H.264 High, yuv420p, CRF 18 (Remotion), JPEG kadrlar q=92 |
| Audio | AAC 192 kbit/s, 48 kHz, −14 LUFS, true peak −1.5 dBTP (ikki bosqichli chiziqli loudnorm) |
| Hajm | 9:16 60 s ≈ 25–45 MB (xarita plitkalari detallariga bog'liq) |

Hajmni kamaytirish kerak bo'lsa (masalan, Telegram uchun):
```bash
ffmpeg -i video.mp4 -c:v libx264 -preset slow -crf 22 -profile:v high -pix_fmt yuv420p -c:a copy -movflags +faststart kichik.mp4
```

## 4. Render buyruqlari

```bash
python3 scripts/ishlab-chiqarish.py render <papka>                    # yakuniy + sifat nazorati
python3 scripts/ishlab-chiqarish.py render <papka> --qoralama         # yarim o'lcham, tez (tekshirish uchun)
python3 scripts/ishlab-chiqarish.py render <papka> --kadrlar 0-299    # faqat bir qism
# bitta kadrni ko'rish (remotion/ ichida):
npx remotion still src/index.ts Hujjatli kadr.jpg --frame=450 --props='{"storyboardYoli":"loyiha/<nom>/storyboard.json"}'
```

Brauzer: `REMOTION_BROWSER` muhit o'zgaruvchisi, tizimdagi Playwright `chrome-headless-shell`, bo'lmasa Remotion o'zi yuklaydi.
4 yadroli CPU da 60 s 9:16 video ≈ 6–10 daqiqa render bo'ladi (xarita sahnalari eng og'ir).

## 5. Tez-tez uchraydigan muammolar

| Muammo | Sabab | Yechim |
|---|---|---|
| Xarita xira (pikselli) | yuqori zoom plitkalari yuklanmagan | `xarita-tayyorlash.py --storyboard <papka>/storyboard.json` |
| Davlat bo'yalmadi | nom topilmadi | storyboard ogohlantirishini o'qi, inglizcha Natural Earth nomini yoz |
| "Storyboard topilmadi" | aktivlar `public/loyiha/` ga nusxalanmagan | `ishlab-chiqarish.py render` orqali ishga tushir |
| Subtitr so'zdan oldin/keyin | energiya-VAD baland musiqa bilan adashadi | diktor ovozini musiqasiz bering yoki `--whisper small` |
| Rasm "RASM KERAK" | provayder xatosi (402/503) | `rasm-yaratish.py --provayder pollinations` qayta ishga tushir (o'rinbosarlar avtomatik qayta yaratiladi) |
| Video juda uzun | TTS sekin / pauzalar uzun | asl ovozni o'zgartirma; qoralama TTS uchun `--tezlik +12%` |
