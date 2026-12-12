#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + ovoz + tovush effektlari + so'zma-so'z subtitr.
# Namunaviy videodagidek: 4–6-kadrlar (6.5–13.4 s, "ijtimoiy xavotir") oq-qora; zarbalarda qisqa oq chaqnash;
# vinyetka, kino donadorligi.
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <chiqish.mp4>
D=$(cd "$(dirname "$0")" && pwd)
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/audio/ovoz.wav}; OUT=${3:-$D/kinoda_tepgan_bola.mp4}
SFX=/tmp/claude-0/audio/sfx_kino.wav; ASS=/tmp/claude-0/kino.ass
mkdir -p /tmp/claude-0/audio
/tmp/claude-0/wvenv/bin/python -I "$D/sfx.py" "$SFX"
python3 -I "$D/subtitr.py" "$D/words.json" "$ASS"
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -i "$VO" -i "$SFX" -frames:v 750 \
  -filter_complex "[0:v]scale=1080:1920:flags=lanczos,
      hue=s=0:enable='between(t,6.5,13.41)',eq=contrast=1.12:enable='between(t,6.5,13.41)',
      lutyuv=y='min(255,val*1.5+50)':enable='between(t,29.40,29.44)+between(t,29.70,29.74)+between(t,17.66,17.70)',
      vignette=PI/5,noise=alls=4:allf=t,
      ass=$ASS:fontsdir=/usr/share/fonts/opentype/inter,
      fade=t=in:st=0:d=0.08,fade=t=out:st=31.0:d=0.25,format=yuv420p[v];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [2:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.8[fx];
    [fx][vsc]sidechaincompress=threshold=0.05:ratio=3:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:31.25[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 21 -maxrate 9M -bufsize 18M -c:a aac -b:a 192k -t 31.25 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
