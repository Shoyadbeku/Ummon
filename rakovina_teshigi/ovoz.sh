# bash ovoz.sh <voice.wav> <out mix.wav>: music + effects under the voice, constant gain to -14 LUFS, peak limiter only
set -e
R=$(mktemp --suffix=.wav); python3 audio.py "$1" $R
G=$(ffmpeg -hide_banner -i $R -af loudnorm=print_format=json -f null - 2>&1 | grep '"input_i"' | grep -o '[-0-9.]*')
ffmpeg -v error -y -i $R -af "volume=$(python3 -c "print(-14-($G))")dB,aresample=192000,alimiter=limit=0.8:attack=2:release=60:level=false,aresample=48000" "$2"; rm $R
