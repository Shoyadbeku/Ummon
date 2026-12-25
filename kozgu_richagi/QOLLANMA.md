# Ko'zgu richagi (4K, vertikal, 45.06 s)

Tayyor video: `../kozgu_richagi_4k.mp4` va `../kozgu_richagi_telefon.mp4`. Umumiy tartib: `../sut_hiylasi/QOLLANMA.md`. Bu yerda faqat yangi narsalar:

- `web/story.js`: 28 ta sahna. Koordinatalar har joyning o'ziga nisbatan, siljish `OX` dan qo'shiladi. `mirAt`: salon ko'zgusining holati (aks, porlash, richag, qo'l).
- `web/salon.js`: konstruktorlik studiyasi, yopiq mashina saloni, kunduzgi va tungi yo'l, tirbandlik (`InstancedMesh`), kulgili mexanizm, nur sxemasi.
- `web/toon.js`: yangi soch va kiyimlar (`tufts`, `pomp`, `bowl`, `pony`, `susp`, `argyle`, `jacket`, `plaid`), buyum `sledge`.
- Tez ko'rik: `./prev.sh /tmp/k.jpg 6 0,60,120 300,400` (har guruh alohida jarayon; `SCL=0.5` aniqroq).
- Ovoz: `python3 audio.py ovoz.wav mix.wav 0.92 0.8` (ovoz va fon koeffitsiyenti). Ovoz siqilmaydi va kesilmaydi, `loudnorm` kerak emas.
- Yig'ish: `bash ../sut_hiylasi/yakunla.sh KADRLAR mix.wav ../kozgu_richagi`.
