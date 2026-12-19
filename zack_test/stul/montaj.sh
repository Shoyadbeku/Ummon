#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + ovoz + tovush effektlari + ZUCK FILMS logosi.
# Zack D. montaji: "Bu xato" va "Mana o'sha!" da qizil chaqnash, stul ovozi (hook) va Joe halqasida oq chaqnash,
# vinyetka, kino donadorligi; butun video davomida o'ng yuqori burchakda kichik logo, oxirida 2.5 s animatsion logo kartasi.
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <chiqish.mp4>
D=$(cd "$(dirname "$0")" && pwd)
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/audio/ovoz.wav}; OUT=${3:-$D/stul_ovozi.mp4}
EVJ=${EVENTS:-/tmp/claude-0/stul_events.json}
SFX=/tmp/claude-0/audio/sfx_stul.wav; LOGO=/tmp/claude-0/logo/logo_rgba.png; EC=/tmp/claude-0/endcard_stul
mkdir -p /tmp/claude-0/audio /tmp/claude-0/logo
/tmp/claude-0/wvenv/bin/python -I "$D/sfx.py" "$SFX" "$EVJ"
/tmp/claude-0/wvenv/bin/python -I "$D/logo_prep.py" "$D/zuck_films_logo.png" "$LOGO"
/tmp/claude-0/wvenv/bin/python -I "$D/endcard.py" "$FR/0878.png" "$LOGO" "$EC" 60
read C XA TH MA < <(python3 -c "
import json;e=json.load(open('$EVJ'));S=dict((n,f) for f,n in e['shots'])
T=lambda f:(f-1)/24
print(f\"{T(e['contact']):.3f} {T(S['xato']):.3f} {T(e['third']):.3f} {T(e['mana']):.3f}\")")
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -framerate 24 -i "$EC/ec_%04d.png" -loop 1 -framerate 24 -i "$LOGO" \
  -i "$VO" -i "$SFX" \
  -filter_complex "[0:v]trim=end_frame=878,scale=1080:1920:flags=lanczos,setsar=1,
      lutyuv=y='min(255,val*1.6+60)':enable='between(t,$C,$C+0.09)+between(t,$TH,$TH+0.09)',
      lutrgb=r='min(255,val*1.5+60)':g='val*0.55':b='val*0.55':enable='between(t,$XA,$XA+0.12)+between(t,$MA-0.04,$MA+0.1)',
      vignette=PI/5,noise=alls=4:allf=t,fade=t=in:st=0:d=0.08[main];
    [2:v]scale=250:-1,format=rgba,colorchannelmixer=aa=0.85[wm];
    [main][wm]overlay=x=W-w-36:y=60:shortest=1[mw];
    [1:v]scale=1080:1920,setsar=1,noise=alls=3:allf=t[ec];
    [mw][ec]concat=n=2:v=1:a=0,format=yuv420p[v];
    [3:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [4:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.8[fx];
    [fx][vsc]sidechaincompress=threshold=0.05:ratio=3:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:39.08,afade=t=out:st=38.5:d=0.55[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 21 -maxrate 8M -bufsize 16M -c:a aac -b:a 192k -t 39.08 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
