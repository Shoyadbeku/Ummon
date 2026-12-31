# Si Szinpin filmi: Remotion loyihasi

1. `npm install`
2. Manba videolarni `<ID>.mp4` nomi bilan bitta papkaga qo‘ying (ID ro‘yxati: `../YouTube_Footage_Sources.csv`). Ular huquq va hajm sababli bu yerda yo‘q.
3. `python3 tools/timeline.py && python3 tools/cut_clips.py <papka>`: jadval va kliplar
4. `python3 tools/score.py <ovoz.mp3> public/audio/mix.wav`: musiqa, SFX, ovoz (numpy, scipy)
5. `bash tools/render.sh && bash tools/finalize.sh`: yakuniy MP4

Kadrlar jadvali: `tools/timeline.py`. Subtitr matni: `src/data/matn.txt`.
