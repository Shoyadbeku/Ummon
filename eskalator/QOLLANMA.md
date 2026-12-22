# "Eskalator cho'tkalari" (4K, vertikal, 41 s)

Tayyor video: `../eskalator_4k.mp4`. Umumiy qoidalar: `../sut_hiylasi/QOLLANMA.md`. Bu yerda faqat yangi narsalar:

- `web/mall.js`: savdo markazi, eskalator (`makeEsc`), 3D poyabzallar (`sneaker`, `dressShoe`), butik, katta plan (`macro`, 4x), studiya va mexanizm sahnalari.
- `web/story.js`: `H(d)` eskalator qiyaligi, `rideD` zinada turgan odam joyi. `FOLLOW` dagi sahnalarda kamera zina bilan birga yuradi.
- `web/toon.js` oxirida: yangi bosh kiyimlar (do'ppi, beret, quloqchin), atlas ko'ylak (`longSkirt`), cho'tka va boshqa buyumlar.
- `prev.sh out.png 0,30,60 6`: kadrlardan tez ko'rik varag'i.
- `python3 audio.py ovoz.wav mix.wav`: ovozga siqish yoki loudnorm qo'llanmaydi, faqat musiqa va effektlar pasaytiriladi.
