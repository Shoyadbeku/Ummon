#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + ovoz + tovush effektlari + ZUCK FILMS logosi.
# Zack D. montaji: "Bu xato" da qizil chaqnash, hook va Megan turganda oq chaqnash, vinyetka, kino donadorligi;
# o'ng yuqori burchakda kichik logo (1 s da yaltirab paydo bo'ladi), oxirida 2.5 s animatsion logo kartasi.
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <chiqish.mp4>
D=$(cd "$(dirname "$0")" && pwd)
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/audio/ovoz.wav}; OUT=${3:-$D/qol_silkitish.mp4}
EVJ=${EVENTS:-/tmp/claude-0/silkitish_events.json}
SFX=/tmp/claude-0/audio/sfx_silkitish.wav; LOGO=/tmp/claude-0/logo/logo_rgba.png; EC=/tmp/claude-0/endcard_silkitish
mkdir -p /tmp/claude-0/audio /tmp/claude-0/logo
/tmp/claude-0/wvenv/bin/python -I "$D/sfx.py" "$SFX" "$EVJ"
/tmp/claude-0/wvenv/bin/python -I "$D/logo_prep.py" "$D/zuck_films_logo.png" "$LOGO"
/tmp/claude-0/wvenv/bin/python -I "$D/endcard.py" "$FR/0781.png" "$LOGO" "$EC" 60
read XA SD < <(python3 -c "
import json;e=json.load(open('$EVJ'));S=dict((n,f) for f,n in e['shots'])
T=lambda f:(f-1)/24
print(f\"{T(S['xato']):.3f} {T(e['stand_done']):.3f}\")")
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -framerate 24 -i "$EC/ec_%04d.png" -loop 1 -framerate 24 -i "$LOGO" \
  -i "$VO" -i "$SFX" \
  -filter_complex "[0:v]trim=end_frame=781,scale=1080:1920:flags=lanczos,setsar=1,
      lutyuv=y='min(255,val*1.6+60)':enable='between(t,0.0,0.06)+between(t,$SD,$SD+0.08)',
      lutrgb=r='min(255,val*1.5+60)':g='val*0.55':b='val*0.55':enable='between(t,$XA,$XA+0.12)',
      vignette=PI/5,noise=alls=4:allf=t[main];
    [2:v]scale=240:-1,format=rgba,colorchannelmixer=aa=0.85,fade=t=in:st=0.8:d=0.4:alpha=1[wm];
    [main][wm]overlay=x=W-w-34:y=58:shortest=1[mw];
    [1:v]scale=1080:1920,setsar=1,noise=alls=3:allf=t[ec];
    [mw][ec]concat=n=2:v=1:a=0,format=yuv420p[v];
    [3:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [4:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.8[fx];
    [fx][vsc]sidechaincompress=threshold=0.05:ratio=3:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:35.04,afade=t=out:st=34.5:d=0.54[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 25 -maxrate 3M -bufsize 6M -c:a aac -b:a 160k -t 35.04 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size:stream=width,height,r_frame_rate -of compact "$OUT"
