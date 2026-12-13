#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + ovoz (wav) + tovush effektlari (sfx.py) + ZUCK FILMS logo
# Zack D. montaji: rentgenga o'tishda oq, sinishda va "qattiq quyqa"da qizil, "qattiq suyak"da oq, "mustahkamroq"da oltin chaqnash;
# vinyetka, kino donadorligi; yuqori o'ng burchakda kichik shaffof logo (oxirgi logo kadrigacha).
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <chiqish.mp4> [sfx.wav]
D=$(dirname "$0")
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/audio/ovoz.wav}; OUT=${3:-$D/singan_suyak.mp4}
SFX=${4:-/tmp/claude-0/audio/sfx_suyak.wav}
[ -f "$SFX" ] || /tmp/claude-0/wvenv/bin/python -I "$D/sfx.py" "$SFX"
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -i "$VO" -i "$SFX" -loop 1 -framerate 24 -i "$D/logo.png" -frames:v 815 \
  -filter_complex "[0:v]scale=1080:1920:flags=lanczos,
      lutrgb=r='min(255,val*1.5+60)':g='val*0.55':b='val*0.55':enable='between(t,0.92,1.04)+between(t,6.92,7.02)',
      lutyuv=y='min(255,val*1.8+80)':enable='between(t,0.83,0.88)+between(t,23.96,24.02)+between(t,27.42,27.47)',
      lutrgb=r='min(255,val*1.3+70)':g='min(255,val*1.15+45)':b='val*0.8':enable='between(t,30.67,30.78)',
      vignette=PI/5,noise=alls=5:allf=t[base];
    [3:v]scale=250:-1,format=rgba,colorchannelmixer=aa=0.6[wm];
    [base][wm]overlay=W-w-34:52:enable='lt(t,31.7)':shortest=1,
      fade=t=in:st=0:d=0.1,fade=t=out:st=33.55:d=0.45,format=yuv420p[v];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [2:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.9[fx];
    [fx][vsc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:34.0[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 21 -maxrate 9M -bufsize 18M -c:a aac -b:a 192k -t 34.0 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
