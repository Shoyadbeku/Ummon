# Sifat nazorati qo'llanmasi

Video render qilingach, `ishlab-chiqarish.py render` avtomatik ravishda `sifat-tekshirish.py` ni ishga tushiradi.
Natija: `chiqish/sifat-hisoboti.md`, `chiqish/sifat.json`, `chiqish/vizual-tekshiruv.jpg`. Xato (❌) bo'lsa — tuzat va
qayta render qil. Ogohlantirish (⚠️) — ko'rib chiq va qaror qabul qil.

## 1. Avtomatik tekshiruvlar

| Savol | Tekshiruv | Chegara |
|---|---|---|
| Format to'g'rimi? | ffprobe | storyboard `meta` (standart 1080×1920), 30 FPS, H.264, yuv420p, AAC |
| Qora ekran bormi? | `blackdetect` d=0.25 pix_th=0.08 | 0 ta (bosh va yakuniy so'nish mustasno) |
| Slayd-shou emasmi? | `freezedetect` n=0.0015 d=2.5 | 2.5 s dan uzun harakatsiz joy yo'q |
| Ovozda uzilish bormi? | `silencedetect` −45 dB, 2 s | o'rtada yo'q |
| Balandlik | `ebur128` | −16.5…−12.5 LUFS, true peak ≤ −0.9 dBFS |
| Ovoz va video sinxronmi? | diktor fayli ↔ render audiosi konvert kross-korrelyatsiyasi | ±45 ms |
| Sahnalar orasida uzilish yo'qmi? | storyboard | bo'shliq/ustma-ust < 0.05 s, 0 dan oxirigacha qoplaydi |
| Bir xil rasm takrorlanmaganmi? | dHash (64 bit) | Hamming ≤ 4 — takror |
| Fayllar joyidami? | mavjudlik | hamma rasm/kartochka |
| O'rinbosar qolganmi? | JPEG izohi `ORINBOSAR` | yakuniy videoda 0 ta |
| Subtitrlar to'g'rimi? | vaqtlar tartibi, video ichida | — |
| Iqtibos manbali? | `iqtibos.manba` | majburiy |
| Faststart | moov atom joyi | fayl boshida |

## 2. Vizual tekshiruv (Claude bajaradi)

`vizual-tekshiruv.jpg` — har sahnadan bitta kadr + ID, vaqt, tur va diktor matni. **Uni Read bilan ochib ko'r** va har
sahna uchun javob ber:

1. Tasvir diktor aytayotgan gapga mosmi? (Jumladagi asosiy obyekt kadrda bormi?)
2. Tarixiy xato bormi? (davr, kiyim, me'morchilik, transport, qurol; zamonaviy buyum)
3. AI tasvirda anatomik xato (qo'l, yuz), buzilgan harflar bormi?
4. Bir personaj qayta ko'ringanda tashqi ko'rinishi bir xilmi?
5. Subtitr o'qiladimi, kadrdan chiqmaydimi, muhim obyektni yopmaydimi?
6. Kartochkalar va yorliqlar bir-birini yopmaydimi?
7. Xarita: to'g'ri davlat bo'yalganmi, shahar to'g'ri joydami?
8. Professional ko'rinadimi — ranglar izchil, ritm tekis?

Shubhali sahnani batafsil ko'rish:
```bash
cd remotion && npx remotion still src/index.ts Hujjatli kadr.jpg --frame=<kadr> --props='{"storyboardYoli":"loyiha/<nom>/storyboard.json"}'
```

## 3. Tuzatish sikli

| Topilgan muammo | Tuzatish |
|---|---|
| Rasm mos emas / xato | `sahna-rejasi.json` da promptni o'zgartir → `storyboard-yaratish.py` → `rasm-yaratish.py --faqat <id> --qayta` |
| Davlat/shahar xato | `xarita` maydonini tuzat → storyboard → render |
| Sinxron siljigan | `audio.json` ni `--whisper small` bilan qayta yarat |
| Muzlagan joy | sahnani `rasmlar` bilan bo'l yoki `kartochkalar` qo'sh, kamera harakatini o'zgartir |
| Balandlik | musiqa darajasini (`musiqaBalandligi`) pasaytir; diktorga tegma |
| Qora ekran | sahnalar uzluksizligini va rasm fayllarini tekshir |

So'ng `ishlab-chiqarish.py render <papka>` — sifat nazorati qayta ishlaydi. Hisobot ✅ bo'lmaguncha foydalanuvchiga
"tayyor" dema; qolgan ogohlantirishlarni ochiq ayt.
