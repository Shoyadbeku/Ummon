# Sifat hisoboti

| Tekshiruv | Natija |
|---|---|
| Format | 1080×1920, 30 fps, H.264 High level 4.1, yuv420p, AAC 48 kHz |
| Davomiylik | 74.63 s, asl ovoz bilan teng |
| Qora kadr (≥0.1 s) / qotgan kadr (≥0.4 s) | Topilmadi (ffmpeg blackdetect, freezedetect) |
| Ovoz balandligi | −14 LUFS, eng yuqori cho'qqi −1.5 dBFS |
| Nutq aniqligi | Musiqa va effektlar qo'shilgan faylda Whisper barcha gaplarni ajratdi. Miks quloq bilan eshitilmagan |
| Kadrlar | Butun video soniyasiga 3 kadrdan ko'rib chiqildi |
| Takror lavhalar | Bir xil lavha qayta ishlatilmagan. Ba'zi suratlar kinolenta devorida ham bor |

## Render paytida tuzatilgan kamchiliklar
- 0:41: Durdona kadr chetida qolgan edi, kadr qayta kesildi.
- 0:30: split-screen pastki yarmi qora turardi.
- 0:35: keraksiz kadr sakrashi olib tashlandi.
- 0:56: "YORDAMISIZ" kepkani yopib qo'ygan edi. Hozir ham kepka tepasiga ozroq tegadi.
- 1:07: begona logotipli lavha almashtirildi.

## Cheklovlar
- loader.to avtomatik so'rovga API kalit talab qildi, YouTube esa server so'rovini blokladi. Lavhalar Mover.uz dan olindi.
- Manba lavhalar 720p va undan past, AI bilan 1080×1920 ga oshirilgan. Shuning uchun ba'zi yaqin planlar asl 1080p dan yumshoqroq.
- Durdona Qurbonova ishtirokidagi lavha va suratlar uchun ruxsat olinmagan (Media_Sources.md).
