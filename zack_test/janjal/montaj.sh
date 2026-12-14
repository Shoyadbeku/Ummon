#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + tovush effektlari (sfx.py) + ixtiyoriy ovoz (wav/mp3).
# Zack D. montaji: ilgakda va eshik qarsillashida oq chaqnash, vinyetka, kino donadorligi, oxirida qisqa qoraytirish.
# montaj.sh <kadrlar_papkasi> <chiqish.mp4> [ovoz_fayli]
D=$(cd "$(dirname "$0")" && pwd)
FR=${1:-/tmp/claude-0/frames}; OUT=${2:-$D/qiz_onasi_janjal.mp4}; VO=$3
SFX=${SFX:-/tmp/claude-0/audio/sfx_janjal.wav}; mkdir -p "$(dirname "$SFX")"
[ -f "$SFX" ] || python3 -I "$D/sfx.py" "$SFX"
N=$(ls "$FR"/[0-9][0-9][0-9][0-9].png | wc -l); DUR=$(python3 -c "print(round($N/24,3))")
VF="scale=1080:1920:flags=lanczos,
    lutyuv=y='min(255,val*1.8+80)':enable='between(t,0,0.06)+between(t,8.38,8.44)',
    vignette=PI/5,noise=alls=5:allf=t,fade=t=out:st=$(python3 -c "print($DUR-0.25)"):d=0.25,format=yuv420p"
if [ -n "$VO" ]; then
  ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -i "$SFX" -i "$VO" -filter_complex "[0:v]$VF[v];
    [2:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.8[fx];
    [fx][vsc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]" \
    -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 20 -c:a aac -b:a 192k -t "$DUR" -movflags +faststart "$OUT"
else
  ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -i "$SFX" -filter_complex "[0:v]$VF[v];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,alimiter=limit=0.95[a]" \
    -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 20 -c:a aac -b:a 192k -t "$DUR" -movflags +faststart "$OUT"
fi
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
