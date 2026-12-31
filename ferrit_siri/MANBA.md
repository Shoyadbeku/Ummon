# Ferrit siri: noutbuk simidagi silindr (39,4 s, 1181 kadr)

- Sahnalar: `web/story.js` (vaqt, kamera, personajlar), `web/world.js` (ustaxona, aeroport, silindr ichi, sim ichi, musiqa xonasi, tom).
- Tez ko'rik: `bash sheet.sh st 0,30,60 0.2 8` (kontakt varaq `st.jpg`).
- Ovoz: `python3 audio.py ovoz.wav mix.wav`. Nutq o'zgarmaydi, faqat musiqa va effektlar uning ostida pasayadi. Keyin `ffmpeg -i mix.wav -af volume=-1.3dB mix_final.wav`.
- Render: `RESUME=1 node render.mjs out 0-295 1 0.96` va hokazo, 4 ta parallel jarayon, 4 yadroda taxminan 50 daqiqa.
- Yig'ish: `bash ../sut_hiylasi/yakunla.sh out mix_final.wav ../ferrit_siri`.
