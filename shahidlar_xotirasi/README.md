# Shahidlar xotirasi (1937–1938) — hujjatli video

Natija: `final_video.mp4`. Format: 1920×1080, 30 fps, H.264 + AAC, davomiyligi 6:34 (aynan audio bilan bir xil).

## Tuzilishi

```
final_video.mp4            tayyor video
scene_timeline.json        77 sahna: boshlanish vaqti, turi, rasm, matn, o‘tish, SFX
assets/images/             ZIP'dagi 60 ta asl rasm + ro‘yxat
assets/audio/              asl diktor ovozi (o‘zgartirilmagan)
remotion_project/          Remotion (React) loyihasi
  src/Main.tsx             sahnalar ketma-ketligi, overlay, audio
  src/components/          xarita (d3-geo), hisoblagich, timeline, panel, tipografiya, o‘tishlar
  src/data/                scene_timeline.json, O‘zbekiston viloyatlari (Natural Earth)
  public/cut/              fondan ajratilgan rasmlar (parallax uchun PNG)
tools/build_timeline.py    audio tahlili asosida sahna rejasini yaratadi
tools/audio_design.py      fon musiqasi + SFX generatsiyasi va mix (diktor ovozi o‘zgarmaydi)
```

## Qayta render qilish

```bash
cd remotion_project && npm install
python3 ../tools/audio_design.py ../assets/audio/narration_original.mp3 src/data/scene_timeline.json /tmp/mix
cp /tmp/mix/mix.wav public/audio/mix.wav
npx remotion render src/index.ts Main ../final_video.mp4 --crf=20
```

Xarita ma’lumotlari: Natural Earth (public domain), world-atlas. Fon musiqasi va effektlar kod orqali sintez qilingan (litsenziya muammosi yo‘q).
