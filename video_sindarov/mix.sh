#!/usr/bin/env bash
# Yakuniy mix: ovoz (tozalash, EQ, kompressiya) + musiqa (ovoz ostida pasayadi) + SFX + tabiiy ovoz
# Foydalanish: ./mix.sh <ovoz.mp3> <ish_papka> <chiqish.mp4>
set -euo pipefail
VOICE="$1"; WORK="$2"; OUT="$3"
ffmpeg -loglevel error -y \
  -i "$WORK/picture.mov" -i "$VOICE" -i "$WORK/music.wav" -i "$WORK/sfx.wav" \
  -filter_complex "
    [1:a]aresample=48000,aformat=channel_layouts=stereo,
         highpass=f=75,afftdn=nf=-28,
         equalizer=f=220:t=q:w=1.2:g=-2.5,equalizer=f=3200:t=q:w=1.0:g=2.5,equalizer=f=9000:t=h:w=1:g=1.5,
         acompressor=threshold=-20dB:ratio=3.5:attack=5:release=150:makeup=4,
         loudnorm=I=-16:TP=-2:LRA=8,asplit=2[vo][key];
    [2:a]volume=0.55[mus];
    [mus][key]sidechaincompress=threshold=0.04:ratio=8:attack=30:release=450:makeup=1[duck];
    [3:a]volume=0.55[fx];
    [0:a]volume=1.0[nat];
    [vo][duck][fx][nat]amix=inputs=4:weights='1 0.55 0.6 0.8':normalize=0:duration=first,
         alimiter=limit=0.93,loudnorm=I=-14:TP=-1.5:LRA=11,apad,atrim=0:272[aout]" \
  -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -t 272 "$OUT"
echo "OK: $OUT"
