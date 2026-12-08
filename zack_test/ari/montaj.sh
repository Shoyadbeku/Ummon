#!/usr/bin/env bash
# Asalari chaqishi: kadrlarni 24 fps vertikal MP4 ga yig'ish (461x819 -> 1080x1920) + ovoz + sfx.py effektlari.
# Zack D. montaji: tez kesishlar (whoosh sfx.py da), zarbalarda qisqa oq chaqnash
# (sanchilish 0.71 s, uzilish 10.13 s, siqish 27.75 s, zahar otilishi 28.54 s), vinyetka, yengil donadorlik,
# oxirida qorong'ilik. Effektlar ovoz eshitilganda pasayadi (sidechain).
# Foydalanish: montaj.sh FRAMES_DIR OVOZ.wav CHIQISH.mp4 [sfx.wav]
# FRAMES_DIR/sNN/####.jpg — har bir shot global kadr raqami bilan (render_shot.py shunday yozadi).
set -euo pipefail
FR=${1:?frames dir}; VO=${2:?ovoz}; OUT=${3:?out.mp4}; SFX=${4:-/tmp/claude-0/sfx_ari.wav}
HERE=$(cd "$(dirname "$0")" && pwd)
[ -f "$SFX" ] || python3 -I "$HERE/sfx.py" "$SFX"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
for d in "$FR"/s[0-9][0-9]; do
  for f in "$d"/[0-9][0-9][0-9][0-9].jpg; do ln -sf "$(realpath "$f")" "$TMP/$(basename "$f")"; done
done
N=$(ls "$TMP"/*.jpg | wc -l); echo "kadrlar: $N"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VO")
FL=""; for t in 0.71 10.13 27.75 28.54; do FL="$FL+between(t,$t,$(echo "$t+0.07" | bc))"; done
END=$(echo "$N/24" | bc -l)
ffmpeg -y -v error -framerate 24 -start_number 1 -i "$TMP/%04d.jpg" -i "$VO" -i "$SFX" \
  -filter_complex "[0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,
      lutyuv=y='min(255,val*1.8+80)':enable='${FL#+}',
      vignette=PI/5,noise=alls=4:allf=t,
      fade=t=out:st=$(echo "$END-0.35" | bc -l):d=0.35,format=yuv420p[v];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [2:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.9[fx];
    [fx][vsc]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:$END[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 21 -maxrate 10M -bufsize 20M -profile:v high \
  -c:a aac -b:a 192k -t "$END" -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
