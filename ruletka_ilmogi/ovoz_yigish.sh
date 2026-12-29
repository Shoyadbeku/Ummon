#!/bin/bash
# bash ovoz_yigish.sh ovoz.wav mix.wav : musiqa va effektlarni ovoz ostiga qo'yadi, -14 LUFS atrofida
set -euo pipefail
T=$(mktemp --suffix=.wav); python3 "$(dirname "$0")/audio.py" "$1" "$T"
ffmpeg -v error -y -i "$T" -af "aresample=192000,volume=2.8dB,alimiter=limit=0.82:attack=3:release=60:level=0,aresample=48000" -c:a pcm_s16le "$2"; cp "$T" "${2%.wav}_raw.wav"; rm "$T"
ffmpeg -hide_banner -i "$2" -af loudnorm=print_format=summary -f null - 2>&1 | grep Input
