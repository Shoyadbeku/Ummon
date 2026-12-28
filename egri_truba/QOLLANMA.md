# Egri truba (mehmonxona dushidagi egilgan truba)

40,05 s ovoz, 1202 kadr, 30 fps, 2160x3840. Uslub va umumiy qoidalar: `../sut_hiylasi/QOLLANMA.md`.

- `web/story.js`: sahnalar, kamera, personajlar va harakatlar (kadrlar so'zlarga bog'langan).
- `web/dush.js`: joylar va buyumlar: hammom, ustaxona, qabulxona, do'kon, tor hammom, bank, kesimdagi dush, shahar, mehmonxona.
- `audio.py`: musiqa va effektlar. Ovozga faqat bitta doimiy balandlik beriladi, boshqa ishlov yo'q.

```bash
cd egri_truba && ln -s "$(npm root -g)" node_modules     # playwright uchun, commit qilinmaydi
bash sheet.sh /tmp/k 0,100,200 0.25                      # tez ko'rish
for k in 0 1 2 3; do RESUME=1 node render.mjs KADRLAR $k-1201 4 0.96 & done; wait
python3 audio.py ovoz.wav mix.wav
cd .. && bash sut_hiylasi/yakunla.sh KADRLAR mix.wav egri_truba
```
