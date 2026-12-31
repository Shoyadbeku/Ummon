# Lola film — Remotion loyihasi
1920×1080, 30 fps, 136 sahna.

1. `npm i`
2. Manba videolarni (ro‘yxat: `../YouTube_Footage_Sources.csv`) `<dl>/<video_id>.mp4` nomi bilan saqlang. Xom kliplar huquq sababli repozitoriyda yo‘q.
3. `python3 tools/timeline.py` — montaj jadvali → `src/data/shots.json`
4. `python tools/cut_clips.py <dl>` — kliplarni kesish va rang; `python3 tools/light.py`; `python tools/cutout.py <modnet.onnx> t1=o1_0@2.0 o8=o8_0@0.6`
5. `python audio/score.py <ovoz.mp3> public/audio/mix.wav` — original musiqa, SFX, ovozni tozalash va miks
6. `npx remotion render src/index.ts Film out/master.mp4 --muted --crf=15`
7. `python3 tools/subs.py ../Subtitles.srt subs.ass` va `bash tools/yakunla.sh out/master.mp4 public/audio/mix.wav ../Final_YouTube_Video_16x9.mp4 subs.ass <shriftlar>`

`node tools/stills.mjs <papka> 0.4 [sahna…]` har sahnadan sinov kadr chiqaradi; `python3 tools/docs.py` CSV va hujjatlarni yangilaydi.
