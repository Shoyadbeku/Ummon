#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + ovoz (ovoz.mp3) + tovush effektlari (sfx.py)
# Zack D. montaji: kesishlarda oq chaqnash, "o'chib qoladi"da qorong'ilik, gallyutsinatsiyada qizil chaqnash;
# vinyetka, kino donadorligi, oxirida qorong'ilik.
# montaj.sh <kadrlar_papkasi> <ovoz.mp3> <chiqish.mp4> [sfx.wav]
D=$(dirname "$0")
FR=${1:-/tmp/claude-0/frames72}; VO=${2:-$D/ovoz.mp3}; OUT=${3:-$D/uyqu72.mp4}
SFX=${4:-/tmp/claude-0/audio/sfx72.wav}
[ -f "$SFX" ] || python3 -I "$D/sfx.py" "$SFX"
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -i "$VO" -i "$SFX" -frames:v 857 \
  -filter_complex "[0:v]scale=1080:1920:flags=lanczos,
      lutyuv=y='min(255,val*1.8+80)':enable='between(t,2.50,2.58)+between(t,8.0,8.06)+between(t,16.54,16.62)+between(t,22.38,22.44)+between(t,34.25,34.31)',
      lutyuv=y='val*0.25':enable='between(t,13.13,13.85)',
      lutrgb=r='min(255,val*1.6+60)':g='val*0.6':b='val*0.6':enable='between(t,24.96,25.08)',
      vignette=PI/5,noise=alls=5:allf=t,
      fade=t=in:st=0:d=0.1,fade=t=out:st=35.0:d=0.7,format=yuv420p[v];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [2:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.9[fx];
    [fx][vsc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:35.71[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 22 -maxrate 9M -bufsize 18M -c:a aac -b:a 192k -t 35.71 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
