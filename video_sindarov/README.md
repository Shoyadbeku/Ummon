# Javohir Sindarov — 19-jahon chempioni (yangiliklar reportaji montaji)

Ovozli matn (`Neytron_yulduzining_..._SadoStudio_23.mp3`, 4:32) asosida yig‘ilgan professional reportaj uslubidagi video loyihasi.
Fayl nomida “neytron yulduzi” deyilgan, lekin audio mazmuni — Javohir Sindarovning Jenevada jahon chempioni bo‘lgani haqida.

## Natija
- **Video:** 1920×1080, 30 fps, H.264 + AAC 256k, −14 LUFS (YouTube normasi), 4:32.
  4K emas: manba videolarning deyarli hammasi 1080p, 4K ga cho‘zish sifat qo‘shmaydi.
- `matn_timecode.md` — tuzatilgan transkripsiya, timecode bilan.
- `storyboard.md` — 92 sahna: video vaqti, manba havolasi (aniq soniyasi bilan), grafika va effektlar.
- `youtube_manbalar.txt` — YouTube tavsifi uchun manbalar va kreditlar ro‘yxati.
- `youtube_tavsif.txt` — sarlavha variantlari, tavsif va bo‘limlar (chapters).

## Qanday ishlaydi
| Fayl | Vazifa |
|---|---|
| `tools/transcribe.py` | Whisper large-v3 bilan audio → so‘zma-so‘z timecode |
| `tools/snapyt_get.js` | snapyt.app orqali YouTube videoni 1080p MP4 qilib yuklash (Playwright) |
| `edl.py` | Montaj jadvali: har bir jumlaga mos kadr, kesish, grafika, SFX |
| `gfx.py`, `make_gfx.py` | Lower third, manba yozuvlari, hisob kartalari, match trekeri, savol kartalari (PNG) |
| `build.py` | Har bir sahnani alohida render qiladi (Ken Burns, color grade, grafikalar), keyin birlashtiradi |
| `audio.py` | Original fon musiqasi va SFX (whoosh, impact, soat taqillashi) — sintez, litsenziya talab qilmaydi |
| `mix.sh` | Ovozni tozalash/EQ/kompressiya, musiqani ovoz ostida pasaytirish, loudness normallashtirish |
| `gen_docs.py` | `storyboard.md` va `youtube_manbalar.txt` ni EDL dan yaratish |

```bash
for id in $(python3 -c "from edl import SOURCES; print(' '.join(SOURCES))"); do node tools/snapyt_get.js $id yt; done
# (-5y9NGAtQpE videosini yt/m5y9NGAtQpE.mp4 deb saqlang)
python3 make_gfx.py work/gfx && python3 audio.py work && python3 build.py yt work
./mix.sh ovoz.mp3 work Sindarov_jahon_chempioni.mp4
```

## Mualliflik huquqi haqida
Barcha tashqi kadrlar qisqa parchalarda (odatda 2–4 soniya), ovozli sharh, grafikalar va montaj bilan transformativ jurnalistik maqsadda ishlatilgan; har bir kadrda manba ko‘rsatilgan. Fair Use avtomatik himoya emas: ChessBase India, Chess.com yoki FIDE Content ID orqali da’vo (claim) qilishi mumkin. Kafolat yo‘q.
