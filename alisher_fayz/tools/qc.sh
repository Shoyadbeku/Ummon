#!/bin/bash
# qc.sh <video.mp4> <vaqtinchalik papka> : texnik tekshiruv
V=$1; O=$2; mkdir -p $O
ffprobe -v error -show_entries format=duration,size,bit_rate:stream=codec_name,profile,level,refs,width,height,r_frame_rate,pix_fmt,color_space,sample_rate,channels -of default=nw=1 "$V" > $O/probe.txt
(ffmpeg -hide_banner -nostats -i "$V" -an -vf "scale=270:-1,blackdetect=d=0.05:pix_th=0.08:pic_th=0.97,freezedetect=n=0.0008:d=0.5" -f null - 2>&1 | grep -E "black_start|freeze_" > $O/vid.txt) &
(ffmpeg -hide_banner -nostats -i "$V" -vn -af "loudnorm=print_format=json,silencedetect=n=-50dB:d=0.4" -f null - 2>&1 | grep -E "input_|silence_" > $O/aud.txt) &
(ffmpeg -v error -y -i "$V" -vf "fps=1,scale=180:-1,tile=14x6" -frames:v 1 $O/sheet.jpg) & wait
cat $O/probe.txt; echo "-- qora/qotgan kadr:"; cat $O/vid.txt; echo "-- ovoz:"; cat $O/aud.txt
