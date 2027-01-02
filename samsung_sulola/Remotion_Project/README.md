# Samsung sulolasi — Remotion loyihasi

1920×1080, 30 fps, 522 s (ovoz 509,8 s + manbalar titri).

```
npm install
python3 tools/shots.py                # montaj jadvali -> src/shots.json
bash tools/cut_clips.sh RAW_PAPKA     # yuklangan videolardan kliplar -> public/clips
python3 tools/timeline.py && (cd audio && python3 synth_score.py timeline.json ISH)   # musiqa, SFX
python3 audio/mix.py ovoz.mp3 ISH ISH/ovoz.wav      # ovoz tozalash va miks
python3 tools/subs.py ovoz16k.wav     # Subtitles.srt va data/subs.ass
node tools/render.mjs                 # 30 s li bo'laklar -> out/seg (CHROME=brauzer yo'li)
bash tools/finish.sh ISH/ovoz.wav     # subtitrli va subtitrsiz MP4
python3 tools/docs.py                 # CSV/MD hujjatlar
```

`public/clips` va portretlar uchinchi tomon kadrlari bo'lgani uchun git'da yo'q; ular chatdagi zip ichida.
Kadr vaqti, kesimi va yozuvlarini o'zgartirish: `tools/shots.py`. Grafik sahnalar: `src/scenes1–3.tsx`.
