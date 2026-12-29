# "Telefon chiziqlari": metall telefondagi plastik chiziqlar haqida multfilm-short

`sut_hiylasi` dvijogi asosida (qo'llanma: `claude/festive-bell-koj11u` branchidagi `sut_hiylasi/QOLLANMA.md`). 45.46 s, 1364 kadr, 2160x3840, 30 fps.

- `web/story.js`: sahnalar, kamera, personajlar, effektlar. `web/phone.js`: yangi dunyo (dizayn studiyasi, arra dastgohi, bozor, fasllar parki, ulkan telefon, tepalik, g'isht devor, antenna darvozasi va mikrosxema shahri). `web/toon.js` oxirida: yangi kiyimlar, buyumlar va signal personajlari (`signal`).
- Tayyorlash: `ln -s $(npm root -g) node_modules`, ovozni `work/ovoz.wav` ga qo'ying.
- Tez ko'rik (4 parallel jarayon + umumiy varaq): `bash prev.sh /tmp/p1 "0,30,60"`.
- Render: `RESUME=1 node render.mjs out/frames 0-454` va hokazo, 3 ta parallel jarayon, jami taxminan 50 daqiqa. Bloom chorak o'lchamda, DOF doirasi alfa kanalda hisoblanadi, shuning uchun eski koddan ~2 barobar tez. Bosqichlar vaqti: `PROF=1 node render.mjs out/x 20`.
- `python3 audio.py` -> `work/mix.wav`. Ovoz o'zgarmaydi (gain 1.0), faqat musiqa va effektlar pasayadi; `loudnorm` ishlatmang.
- Yakun: `bash yakunla.sh out/frames work/mix.wav ../telefon_chiziqlari` (4K + telefon nusxasi, level 5.1 tekshiruvi bilan).
