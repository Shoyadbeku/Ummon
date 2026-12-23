# Akmal Uldjayev: Shorts/Reels (Remotion)

1080×1920, 30 fps, 66 s.

```bash
npm install
python3 tools/cut.py MEDIA_DIR            # tools/clips.json bo'yicha kliplarni kesadi (manba videolar MEDIA_DIR/yt va MEDIA_DIR/mk da)
python3 tools/audio.py voice.mp3 public/audio/mix.wav   # ovozni tozalaydi, musiqa va effektlarni yaratadi (numpy, scipy, soundfile)
npm run studio                            # tahrirlash
npm run render                            # out/Final_Video.mp4
```

- `src/timeline.ts`: sahnalar, vaqtlar, o'tishlar
- `src/Main.tsx`: sahna ustidagi grafika; `src/ui.tsx`: elementlar; `src/Map.tsx`: xaritalar
- `remotion.config.ts`: boshqa kompyuterda brauzer yo'lini o'chiring
- `hujjatlar/`: storyboard, manbalar, subtitr (videoga yozilmagan), sifat hisoboti
