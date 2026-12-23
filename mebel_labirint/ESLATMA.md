# "Mebel labirint" (38.4 s, 1153 kadr)
Umumiy yo'riqnoma: `../sut_hiylasi/QOLLANMA.md`. Bu papkada yangilari:
- `web/showroom.js`: aylana labirint, mebel zali, ofis, cheksiz yo'lak, uch xona (yotoqxona, oshxona, mehmonxona), "o'z uyi", mahsulot javoni; mebel (`F`) va mayda buyumlar (`goods`).
- `web/story.js`: sahnalar, kameralar, personajlar.
- `audio.py`: ovozga faqat bitta o'zgarmas kuchaytirish beriladi; musiqa va effektlar uning ostida pasayadi, shuning uchun `loudnorm` kerak emas. Ishga tushirish: `VOICE=ovoz.wav OUT=mix.wav python3 audio.py`.
- `prev.sh`: tez ko'rik. Masalan: `bash prev.sh a 8 0,9,30 100,150`.
- 4K kadr 4 yadroda taxminan 15-20 s, 4 ta parallel jarayon bilan ishlating.
