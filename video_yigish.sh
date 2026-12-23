#!/bin/bash
# Kadrlar + ovozdan telefon galereyasida ko'rinadigan mp4 yig'adi va tekshiradi.
#   ./video_yigish.sh <kadrlar/f%04d.jpg> <mix.wav> <chiqish.mp4>
#   ./video_yigish.sh --tekshir <video.mp4>
set -euo pipefail
tekshir() {
  local f="$1" bad=0 v a
  v() { ffprobe -v error -select_streams "$1" -show_entries "$2" -of default=nw=1:nk=1 "$f" | head -1; }
  chk() { if [ "$2" = "$3" ]; then echo "ok    $1: $2"; else echo "XATO  $1: $2 (kerak: $3)"; bad=1; fi; }
  chk kodek "$(v v:0 stream=codec_name)" h264
  chk teg "$(v v:0 stream=codec_tag_string)" avc1
  chk profil "$(v v:0 stream=profile)" High
  chk piksel "$(v v:0 stream=pix_fmt)" yuv420p
  chk rang "$(v v:0 stream=color_space)" bt709
  chk fps "$(v v:0 stream=r_frame_rate)" 30/1
  chk ovoz "$(v a:0 stream=codec_name)" aac
  chk kanal "$(v a:0 stream=channels)" 2
  local lv; lv=$(v v:0 stream=level)
  if [ "$lv" -le 51 ]; then echo "ok    level: $lv"; else echo "XATO  level: $lv (51 dan oshmasin)"; bad=1; fi
  [ -n "$(v v:0 format_tags=creation_time)" ] && echo "ok    creation_time" || { echo "XATO  creation_time yo'q"; bad=1; }
  # moov mdat'dan oldin turishi kerak (faststart)
  if [ "$(ffprobe -v trace "$f" 2>&1 | grep -oE "type:'(moov|mdat)'" | head -1)" = "type:'moov'" ]; then echo "ok    faststart"; else echo "XATO  faststart yo'q"; bad=1; fi
  local sz; sz=$(stat -c %s "$f")
  if [ "$sz" -lt 100000000 ]; then echo "ok    hajm: $((sz/1000000)) MB"; else echo "XATO  hajm: $((sz/1000000)) MB"; bad=1; fi
  [ $bad = 0 ] && echo "TAYYOR: yuborsa bo'ladi" || echo "YUBORMANG: xatosini tuzating"
  return $bad
}
if [ "${1:-}" = --tekshir ]; then tekshir "$2"; exit; fi
[ $# = 3 ] || { sed -n 2,4p "$0"; exit 2; }
# Mono ovozni ikki kanalga deyarli to'liq kuchda beramiz (oddiy -ac 2 uni 3 dB pasaytiradi)
AF=anull
[ "$(ffprobe -v error -show_entries stream=channels -of csv=p=0 "$2")" = 1 ] && AF="pan=stereo|c0=0.87*c0|c1=0.87*c0"
ffmpeg -v error -y -framerate 30 -i "$1" -i "$2" \
  -vf "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -profile:v high -level:v 5.1 -refs 4 -crf 19 -maxrate 15M -bufsize 30M -tune animation \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -tag:v avc1 \
  -af "$AF" -c:a aac -b:a 192k -ac 2 -ar 48000 \
  -metadata creation_time="$(date -u +%Y-%m-%dT%H:%M:%SZ)" -movflags +faststart "$3"
tekshir "$3"
