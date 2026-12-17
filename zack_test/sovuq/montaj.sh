#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + ovoz + tovush effektlari + ZUCK FILMS logosi.
# Zack D. montaji: sachrash/rentgen/teri/tomirga o'tishda oq chaqnash, trevoga/yurak/torayish/suv yutishda qizil chaqnash,
# vinyetka, kino donadorligi; butun video davomida o'ng yuqori burchakda kichik logo, oxirida 2.5 s animatsion logo kartasi.
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <chiqish.mp4>
D=$(cd "$(dirname "$0")" && pwd)
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/audio/ovoz.wav}; OUT=${3:-$D/sovuq_shok_refleksi.mp4}
SFX=/tmp/claude-0/audio/sfx_sovuq.wav; LOGO=/tmp/claude-0/logo/logo_rgba.png; EC=/tmp/claude-0/endcard_sovuq
mkdir -p /tmp/claude-0/audio /tmp/claude-0/logo
/tmp/claude-0/wvenv/bin/python -I "$D/sfx.py" "$SFX"
/tmp/claude-0/wvenv/bin/python -I "$D/logo_prep.py" "$D/zuck_films_logo.png" "$LOGO"
/tmp/claude-0/wvenv/bin/python -I "$D/endcard.py" "$FR/0772.png" "$LOGO" "$EC" 60
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -framerate 24 -i "$EC/ec_%04d.png" -loop 1 -framerate 24 -i "$LOGO" \
  -i "$VO" -i "$SFX" \
  -filter_complex "[0:v]trim=end_frame=772,scale=1080:1920:flags=lanczos,setsar=1,
      lutyuv=y='min(255,val*1.7+70)':enable='between(t,2.75,2.83)+between(t,8.71,8.79)+between(t,11.21,11.29)+between(t,18.88,18.96)',
      lutrgb=r='min(255,val*1.5+60)':g='val*0.55':b='val*0.55':enable='between(t,15.33,15.45)+between(t,16.88,16.96)+between(t,19.79,19.89)+between(t,27.96,28.06)',
      vignette=PI/5,noise=alls=4:allf=t,fade=t=in:st=0:d=0.08[main];
    [2:v]scale=250:-1,format=rgba,colorchannelmixer=aa=0.85[wm];
    [main][wm]overlay=x=W-w-36:y=60:shortest=1[mw];
    [1:v]scale=1080:1920,setsar=1,noise=alls=3:allf=t[ec];
    [mw][ec]concat=n=2:v=1:a=0,format=yuv420p[v];
    [3:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [4:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.8[fx];
    [fx][vsc]sidechaincompress=threshold=0.05:ratio=3:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:34.67,afade=t=out:st=34.1:d=0.55[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 20 -maxrate 10M -bufsize 20M -c:a aac -b:a 192k -t 34.67 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
