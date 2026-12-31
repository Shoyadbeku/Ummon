# Sifat hisoboti

## Texnik

| Tekshiruv | Natija |
|---|---|
| O‘lcham, kadr tezligi | 1080×1920 (9:16), 30 fps |
| Kodek | H.264 High, level 4.1, yuv420p + AAC 48 kHz |
| Davomiylik | 102.4 s (audio 102.27 s) |
| Hajm | 66 MB |
| Ovoz sinxroni | Asl ovoz bilan 4 nuqtada solishtirildi: siljish 1 ms dan kam |
| Balandlik | −14.0 LUFS, true peak −3.3 dBFS |
| Ovoz tushunarliligi | Avtomatik transkripsiya final videodagi nutqni boshidan oxirigacha taniydi, musiqa ostida gap yo‘qolmagan |
| Qora / qotib qolgan kadr | Topilmadi (blackdetect, freezedetect) |
| Subtitr | Videoga yozilmagan, alohida `Subtitles.srt` |

## Ko‘zdan kechirish

Butun video sekundiga 2.5 kadr bilan ko‘rildi. Birinchi to‘liq renderda quyidagilar topilib, tuzatildi:

- 1:10.9 da manba tugab, qora kadr chiqqan: boshqa to‘y lavhasi qo‘yildi.
- 1:17.6 da begona kadr ko‘ringan: olib tashlandi.
- “SIZNINGCHA?” kadrida boshqa odam chiqqan: boshqa lavhaga almashtirildi.
- “HOTEL” yozuvi sarlavhaga tegib qolgan: joyi tuzatildi.
- “ILK BOR ONA” kadridagi rang dog‘i: vaqti o‘zgartirildi.

## Fakt tekshiruvi

**Ochiq manbada tasdiq topildi** (daryo.uz, Wikipedia): Jiguli, tug‘ilgan sana va joy, 5 til, prokuror nevarasi, Angliyadagi o‘qish, Toshkentdagi mehmonxona, 2023-yilgi to‘y va xarajatni kuyov qoplagani, 2024-yil 24-noyabrda o‘g‘il ko‘rgani. To‘yning 1 million dollari — tanishining aytgani, hujjatli raqam emas.

**Mustaqil tasdiq topilmadi:** 25 yoshda birinchi million, 600 $ va 150 $, jamoada 10 kishi, Jennifer Lopez va Shakira haqidagi iqtibos. Bular faqat ovozdagidek ko‘rsatildi.

## Bilib qo‘yish kerak

- **YouTube kadrlari uchun mualliflardan ruxsat olinmagan** (`Media_Sources.md`).
- Musiqa va effektlar kodda sintez qilingan. Balans o‘lchab tekshirildi, quloq bilan eshitilmagan: e’londan oldin bir marta quloqchinda eshiting.
- To‘ydagi eski ijro (0:42) manbada 854×480, “Ko‘zlarim yana” va “Ey samo” kliplari ham past sifatli, shuning uchun yumshoqroq ko‘rinadi.
- To‘y chekidagi bandlar (zal, gullar va h.k.) shartli bezak, haqiqiy hisob emas.
- Kliplar hajmi sababli git’ga qo‘shilmagan. Qayta render uchun `Media_Sources.md` dagi videolar yuklab olinib, `tools/cut_clips.py`, `tools/sekin.sh`, `tools/matte.py`, `tools/matte_hq.py` va `audio/score.py` ishga tushiriladi.
