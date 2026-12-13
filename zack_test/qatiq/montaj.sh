#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (432x768 -> 1080x1920) + ovoz (wav) + tovush effektlari (sfx.py)
# Zack D. montaji: "Aslida" (5.375 s), "Kunduzi" (8.79 s), "Kechasi" (15.875 s) da oq, "yuvilmaydi" (20.29 s) da qizil
# chaqnash; vinyetka, kino donadorligi, boshida/oxirida qisqa qorong'ilik. Effektlar ovoz eshitilganda pasayadi (sidechain).
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <chiqish.mp4> [sfx.wav]
D=$(dirname "$0")
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/ovoz27.wav}; OUT=${3:-$D/koz_qatigi.mp4}
SFX=${4:-/tmp/claude-0/audio/sfx_qatiq.wav}
[ -f "$SFX" ] || /tmp/claude-0/wvenv/bin/python -I "$D/sfx.py" "$SFX"
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -i "$VO" -i "$SFX" -frames:v 669 \
  -filter_complex "[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,
      lutrgb=r='min(255,val*1.5+50)':g='val*0.6':b='val*0.6':enable='between(t,20.29,20.42)',
      lutyuv=y='min(255,val*1.8+80)':enable='between(t,5.375,5.45)+between(t,8.79,8.86)+between(t,15.875,15.95)',
      vignette=PI/5,noise=alls=5:allf=t,
      fade=t=in:st=0:d=0.08,fade=t=out:st=27.6:d=0.27,format=yuv420p[v];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [2:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.9[fx];
    [fx][vsc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:27.875[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 21 -maxrate 10M -bufsize 20M -profile:v high \
  -c:a aac -b:a 192k -t 27.875 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
