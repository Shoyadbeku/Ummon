#!/bin/bash
# Kadrlar + ovozdan telefon galereyasiga mos yakuniy videolarni yig'adi.
# Ishlatish: bash yakunla.sh <kadrlar papkasi (f0000.jpg...)> <mix.wav> <nom>
# Natija: <nom>_4k.mp4 (kamera formati: 3840x2160 + burish belgisi) va <nom>_telefon.mp4 (1080x1920)
set -euo pipefail
FR=$1; MIX=$2; OUT=$3
TMP=$(mktemp -d "$(dirname "$OUT")/.yakunla.XXXX"); trap 'rm -rf "$TMP"' EXIT
CLR="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
V="-c:v libx264 -preset medium -tune animation -profile:v high -refs 3 -g 60 -pix_fmt yuv420p -tag:v avc1
   -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -video_track_timescale 30000"
A="-c:a aac -b:a 192k -ar 48000 -ac 2"
FF="ffmpeg -hide_banner -loglevel error -y"

# _telefon: Instagram Reels talablari (1080x1920, yopiq GOP, B-kadrsiz, edit list yo'q, AAC 128k)
# 4K: piksellar yotiq saqlanadi, burish belgisi pleyerda tik ko'rsatadi (telefon kamerasi kabi)
$FF -framerate 30 -i "$FR/f%04d.jpg" -i "$MIX" \
  -filter_complex "[0:v]$CLR,split[a][b];[a]transpose=cclock[big];[b]scale=1080:1920:flags=lanczos[small]" \
  -map "[big]" -map 1:a $V -level 5.1 -crf 19 -maxrate 15M -bufsize 30M $A "$TMP/big.mp4" \
  -map "[small]" -map 1:a $V -level 4.1 -bf 0 -flags +cgop -crf 19 -maxrate 8M -bufsize 12M $A -b:a 128k -use_editlist 0 -avoid_negative_ts disabled -brand mp42 -movflags +faststart "${OUT}_telefon.mp4"
$FF -display_rotation:v:0 -90 -i "$TMP/big.mp4" -c copy -tag:v avc1 -brand mp42 -movflags +faststart "${OUT}_4k.mp4"

# Tekshiruv: daraja, o'lcham, burish, hajm
for f in "${OUT}_4k.mp4" "${OUT}_telefon.mp4"; do
  ffprobe -v error -select_streams v:0 -count_packets -show_entries \
    stream=codec_tag_string,profile,level,width,height,nb_read_packets:stream_side_data=rotation -of default=nw=1 "$f" | tr '\n' ' '
  L=$(ffprobe -v error -select_streams v:0 -show_entries stream=level -of csv=p=0 "$f" | tr -dc 0-9)
  Z=$(stat -c %s "$f"); echo "hajm=$Z"
  [ "$L" -le 51 ] || { echo "XATO: level $L > 5.1, telefon qabul qilmaydi"; exit 1; }
  [ "$Z" -lt 100000000 ] || { echo "XATO: 100 MB dan katta"; exit 1; }
done
