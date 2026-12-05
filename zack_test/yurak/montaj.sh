#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + foydalanuvchi ovozi + tovush effektlari (sfx.py)
# Zack D. montaji: zarbalarda qisqa oq chaqnash (yorilish 5.33 s, "zarba" 10.75 s, idish 20.92 s, infarkt 22.79 s),
# yorqin joylarda yengil "bloom", vinyetka va kino donadorligi, oxirida qorong'ilik. Effektlar ovoz paytida pasayadi.
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <chiqish.mp4> [sfx.wav]
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/work/ovoz.wav}; OUT=${3:-zack_test/yurak/singan_yurak.mp4}
SFX=${4:-/tmp/claude-0/work/sfx_yurak.wav}
[ -f "$SFX" ] || /tmp/claude-0/wvenv/bin/python -I "$(dirname "$0")/sfx.py" "$SFX"
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -i "$VO" -i "$SFX" -frames:v 757 \
  -filter_complex "[0:v]scale=1080:1920:flags=lanczos,format=gbrp,split[base][hi];
      [hi]lutrgb=r='max(0,(val-185)*4)':g='max(0,(val-185)*4)':b='max(0,(val-185)*4)',gblur=sigma=26[glow];
      [base][glow]blend=all_mode=screen:all_opacity=0.5,format=yuv420p,
      lutyuv=y='min(255,val*1.8+80)':enable='between(t,5.33,5.42)+between(t,10.75,10.84)+between(t,20.92,21.0)+between(t,22.79,22.88)',
      vignette=PI/5,noise=alls=5:allf=t,
      fade=t=in:st=0:d=0.15,fade=t=out:st=31.1:d=0.42,format=yuv420p[v];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,asplit=2[vo][vsc];
    [2:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.9[fx];
    [fx][vsc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 24 -maxrate 9M -bufsize 18M -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
