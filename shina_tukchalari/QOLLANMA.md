# Shina tukchalari: multfilm-short

Mavzu: yangi shinadagi mayda rezina tukchalar nuqson emas, qolipdagi havo teshiklarining izi. 1174 kadr, 30 fps, 2160x3840.

- `web/story.js`: sahnalar, kamera, personajlar (kadrlar bo'yicha). `web/tire.js`: joylar va buyumlar. `web/toon.js`: 2D personajlar.
- `audio.py`: musiqa va effektlar. Ovozga faqat bitta doimiy balandlik koeffitsiyenti qo'llanadi.

```bash
cd shina_tukchalari                                   # playwright o'rnatilgan bo'lishi kerak
./sheet.sh /tmp/p 0,300,600 0.2                       # tez ko'rish
RESUME=1 node render.mjs KADRLAR 0-1173 1 0.96        # 4K (3-4 qismga bo'lib parallel)
python3 audio.py ovoz.wav mix.wav
cd .. && bash sut_hiylasi/yakunla.sh KADRLAR mix.wav shina_tukchalari/shina_tukchalari
```
