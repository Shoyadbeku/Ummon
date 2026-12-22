# Munisa Rizayeva — 10 ta fakt (Remotion + React + TypeScript)

1920x1080, 30 kadr/s, 8:49 (matn 8:38 + manbalar titri). 158 sahna, 137 tasi harakatli parcha.

```bash
npm ci
R=<ish papkasi>                       # yt/<videoId>.mp4, fr/ (kadrlar), ph/ (suratlar), yunet.onnx
python3 tools/fetch_frames.py $R      # YouTube ochiq kadrlari
python3 tools/plan.py $R              # clips.json bo'lsa va kliplar kesilgan bo'lsa, ular ishlatiladi
python3 tools/cut_clips.py $R && tools/seq.sh && python3 tools/plan.py $R
node tools/render.mjs $R/ch 30        # bo'laklab, davom ettirsa bo'ladi; CH=<chrome yo'li>
./finish.sh $R/ch out/Final.mp4       # ovoz + H.264/AAC
python3 tools/reports.py ..           # CSV va manbalar ro'yxati
```

- `tools/edit.py` montaj qarorlari; `tools/clips.json` har parchaning asl videodagi vaqti; `tools/clip_overrides.json` qo'lda tanlanganlari.
- `audio/synth_score.py`, `audio/mix.py`: original musiqa, SFX va miks (matn ovozi asl mp3 dan).
- Subtitrni video ustiga yozish kerak bo'lsa: `showSubtitles: true` (odatda o'chiq, `Subtitles.srt` alohida).
- Begona mualliflarning video, surat va kadrlari repoga qo'yilmagan.
