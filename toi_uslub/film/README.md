# To'liq film: 1000 funtlik halqalar

Ovozga moslangan 5:42 lik multfilm (1920x1080, 25 kadr/s, 145 ta sahna).

- `web/char3.js` personajlar, `web/engine.js` render va effektlar, `web/sets.js` joylar, `web/story.js` sahnalar (vaqt, joy, kamera, harakat)
- `models.txt` mint.gg modellari ro'yxati: `web/m/` ga yuklanadi (repoga qo'shilmagan)
- `bash stills.sh NOM 0.6` har sahnadan bitta tekshiruv rasmi
- `node render.mjs fr "0-8549" 1 0.93` kadrlar (`RESUME=1` davom ettiradi, 3 ta parallel jarayon ma'qul)
- `python3 audio.py ovoz.mp3 mix_raw.wav` musiqa va effektlar
