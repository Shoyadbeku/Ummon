# Quality Report

## O‘lchangan natijalar
| Tekshiruv | Natija |
|---|---|
| Format | 1080×1920, 30 fps, H.264 High, level 4.1, yuv420p, AAC 48 kHz stereo |
| Davomiylik | 73,40 s (ovoz 73,40 s), 2202 kadr |
| Hajm | taxminan 47 MB |
| Balandlik | −14,1 LUFS, true peak −3,5 dBFS |
| Ovoz sinxroni | original bilan 5 nuqtada solishtirildi, siljish ≤ 0,1 ms |
| Ovoz va musiqa | musiqa o‘rtacha 12,7 dB pastda |
| Qora yoki qotgan kadr | topilmadi (blackdetect, freezedetect) |
| Kadrlar | 44 ta, o‘rtacha 1,67 s |

## Topilib tuzatilgan xatolar
- Bir nechta klipda manba vaqti siljigan va kadrda boshqa odam yoki bo‘sh joy chiqqan edi: hammasi qayta tanlandi.
- «1995», «2012» va «XA-XA» yozuvlari yuzni to‘sayotgan edi: joyi o‘zgardi.
- Qo‘shiq qismida Luiza o‘rniga raqqosa ko‘rinayotgan edi: almashtirildi.
- Gollivud yozuvi kesilib qolgan edi: to‘liq sig‘dirildi.

## Ochiq qolgan masalalar
1. **Mualliflik huquqi.** 16 manbadan 11 tasi standart litsenziyada, ruxsat olinmagan. Ro‘yxat: `Media_Sources.md`.
2. **Debyut yoshi.** Ovozda 14 yosh deyilgan, manbalardan birida birinchi filmi 15 yoshda deb yozilgan. Ovoz o‘zgartirilmagan.
3. **«Gap faqat pulda emas».** Bu gapning faqat maqola sarlavhasi topildi, to‘liq matn tasdiqlanmadi.
4. **Shaxsni aniqlash.** «Qaysarginam 2» va «O Maryam, Maryam» kadrlarida Luiza video nomi, IMDb’dagi rol va boshqa videolar bilan solishtirib tanlangan. «O Maryam, Maryam» titrlarida uning ismi topilmadi.
5. **Sifat.** «Xazina», «O Maryam, Maryam» va «Indigo» manbalari 720p, shuning uchun bu kadrlar yumshoqroq.
6. **Eshitish.** Audio faqat o‘lchovlar bilan tekshirilgan, quloq bilan eshitib ko‘rilmagan.
7. **Ramziy kadrlar.** Mashinadagi suhbat, «Indigo» va konsert kadrlari ovozda aytilgan aynan o‘sha suhbatlar emas.

## Qayta yig‘ish
Begona kliplar, ovoz va tayyor video repoga qo‘yilmagan. Tartib: videolarni `Media_Sources.md` bo‘yicha yuklash → `tools/cut_clips.py` → `tools/matte.py`, `tools/cutout.py` → `audio/score.py` → `npm run render` → `tools/yakunla.sh`.
