#!/usr/bin/env bash
# Ovozni professional tozalash: shovqin kamaytirish, EQ, de-esser, kompressiya (tabiiy tembr saqlanadi)
set -e
cd "$(dirname "$0")/.."
ffmpeg -y -loglevel error -i source/original_voice.wav -af "\
highpass=f=70,\
afftdn=nr=12:nf=-40:tn=1,\
equalizer=f=180:t=q:w=1.0:g=-2,\
equalizer=f=3000:t=q:w=1.0:g=2.2,\
highshelf=f=9500:g=1.2,\
deesser=i=0.30:m=0.5:f=0.5,\
acompressor=threshold=-22dB:ratio=3:attack=6:release=110:makeup=4,\
alimiter=limit=0.9" -ar 48000 -ac 1 source/voice_clean.wav
ffprobe -v error -show_entries format=duration -of csv=p=0 source/voice_clean.wav
