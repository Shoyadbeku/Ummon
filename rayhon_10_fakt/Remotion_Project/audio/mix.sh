#!/usr/bin/env bash
# narration.mp3 workdir out.wav  — cleans the ORIGINAL narration (no words changed), ducks the score under it, masters to -14 LUFS
set -e; N=$1; W=$2; O=$3
ffmpeg -v error -y -i "$N" -af "aresample=48000:resampler=soxr,highpass=f=75,afftdn=nr=9:nf=-48:tn=1,equalizer=f=240:t=q:w=1.2:g=-2,equalizer=f=3300:t=q:w=1:g=2.2,equalizer=f=9500:t=h:w=1:g=1.2,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=2,acompressor=threshold=-12dB:ratio=4:attack=2:release=60,volume=0dB" -ac 1 -c:a pcm_f32le $W/v0.wav
I=$(ffmpeg -hide_banner -i $W/v0.wav -af ebur128 -f null - 2>&1 | grep 'I:' | tail -1 | awk '{print $2}'); G=$(python3 -c "print(-16-($I))")
ffmpeg -v error -y -i $W/v0.wav -i $W/music.wav -i $W/sfx.wav -filter_complex "[0]volume=${G}dB,alimiter=limit=0.8,pan=stereo|c0=c0|c1=c0,apad,atrim=0:446.352,asplit=2[v][sc];[1]equalizer=f=2600:t=q:w=0.8:g=-4,volume=0.5[m];[m][sc]sidechaincompress=threshold=0.04:ratio=4:attack=60:release=650:knee=4[md];[2]volume=0.42[s];[v][md][s]amix=inputs=3:normalize=0:duration=first[o]" -map "[o]" -c:a pcm_f32le $W/pre.wav
M=$(ffmpeg -hide_banner -i $W/pre.wav -af loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
P=$(echo "$M" | python3 -c "import json,sys;m=json.load(sys.stdin);print(f\"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}\")")
ffmpeg -v error -y -i $W/pre.wav -af "loudnorm=I=-14:TP=-1.2:LRA=11:$P:linear=true,aresample=48000,atrim=0:446.352" -ar 48000 -c:a pcm_s16le $O
