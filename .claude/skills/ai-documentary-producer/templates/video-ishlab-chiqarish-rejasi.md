# Video ishlab chiqarish rejasi: [Video sarlavhasi]

| Maydon | Qiymat |
|---|---|
| Buyurtmachi / maqsad | |
| Platforma | YouTube Shorts / Reels / TikTok / YouTube |
| Format | 9:16, 1080×1920, 30 FPS, MP4 (H.264 + AAC), −14 LUFS |
| Davomiylik | ~[60] s |
| Muddat | |

## Materiallar

| Material | Holat | Fayl |
|---|---|---|
| Mavzu / brif | ☐ | |
| Ssenariy | ☐ | `ssenariy.md` |
| Faktlar manbalari | ☐ | `ssenariy.md` → jadval |
| Diktor ovozi (asl) | ☐ | `ovoz.mp3` |
| Fon musiqasi (litsenziyali) | ☐ | `musiqa.mp3` (yo'q bo'lsa sintez) |
| Tayyor rasmlar / arxiv | ☐ | `rasmlar/` |
| Sahna rejasi | ☐ | `sahna-rejasi.json` |

## Bosqichlar

| # | Bosqich | Buyruq / harakat | Natija | ✓ |
|---|---|---|---|---|
| 1 | Materiallarni tekshirish | `ishlab-chiqarish.py tekshir <papka>` | vositalar, fayllar | ☐ |
| 2 | Audio va rasmlarni tahlil qilish | `audio-tahlil.py`, rasmlarni ko'rib chiqish | `audio.json` | ☐ |
| 3 | Mavzuni o'rganish | WebSearch, manbalar | faktlar jadvali | ☐ |
| 4 | Professional ssenariy | `ssenariy-yozish.md` | `ssenariy.md` | ☐ |
| 5 | Sahnalarga ajratish | `sahna-rejasi.json` | sahnalar | ☐ |
| 6 | Rasm promptlari | `storyboard-yaratish.py` | `rasm-promptlari.md` | ☐ |
| 7 | Storyboard | `storyboard-yaratish.py` | `storyboard.md/.json` | ☐ |
| 8 | Animatsiyalarni rejalash | kamera, o'tish, kartochkalar | `sahna-rejasi.json` | ☐ |
| 9 | Rasmlar | `rasm-yaratish.py` | `rasmlar/` | ☐ |
| 10 | Montaj va sinxron | `ishlab-chiqarish.py render` | Remotion | ☐ |
| 11 | Subtitrlar | avtomatik (`subtitr.jumlalar`) | | ☐ |
| 12 | Yakuniy render | `render` | `chiqish/<nom>.mp4` | ☐ |
| 13 | Sifat nazorati | `sifat-tekshirish.py` + vizual varaq | `sifat-hisoboti.md` | ☐ |

## Xavflar va cheklovlar

- [ ] Faktlar tasdiqlanmagan bo'lsa — ssenariydan olib tashlash
- [ ] AI rasm sifati past bo'lsa — boshqa provayder yoki qo'lda rasm
- [ ] Musiqa litsenziyasi
- [ ] Remotion litsenziyasi (kompaniyalar uchun)
