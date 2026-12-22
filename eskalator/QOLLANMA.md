# "Eskalator cho'tkalari" (4K, vertikal, 41 s)

Tayyor video: `../eskalator_4k.mp4`. Umumiy qoidalar: `../sut_hiylasi/QOLLANMA.md`. Bu yerda faqat yangi narsalar:

- `web/mall.js`: savdo markazi, eskalator (`makeEsc`), 3D poyabzallar (`sneaker`, `dressShoe`), butik, katta plan (`macro`, 4x), studiya va mexanizm sahnalari.
- `web/story.js`: `H(d)` eskalator qiyaligi, `rideD` zinada turgan odam joyi. `FOLLOW` dagi sahnalarda kamera zina bilan birga yuradi.
- `web/toon.js` oxirida: yangi bosh kiyimlar (do'ppi, beret, quloqchin), atlas ko'ylak (`longSkirt`), cho'tka va boshqa buyumlar.
- `prev.sh out.png 0,30,60 6`: kadrlardan tez ko'rik varag'i.
- `python3 audio.py ovoz.wav mix.wav`: ovozga siqish yoki loudnorm qo'llanmaydi, faqat musiqa va effektlar pasaytiriladi.
- Kodlashda x264 ga `-refs 3 -level:v 5.1 -profile:v high` qo'shilsin: bularsiz 4K fayl 6.0 darajada chiqib, ko'p telefonlarda ochilmaydi. Mono ovozni stereoga `-af "pan=stereo|c0=c0|c1=c0"` bilan o'tkazing (`-ac 2` ovozni 3 dB pasaytiradi).
