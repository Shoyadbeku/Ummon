#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + ovoz + tovush effektlari + ZUCK FILMS logosi.
# Zack D. montaji: "Bu xato!" va "Yo'q!" da qizil chaqnash, crash zoom'larda oq chaqnash, vinyetka, kino donadorligi;
# o'ng yuqori burchakda kichik logo (boshida yumshoq paydo bo'ladi), oxirida 2.5 s animatsion logo kartasi.
# Fayl hajmi kichik: crf 25, maxrate 3M.
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <chiqish.mp4>
D=$(cd "$(dirname "$0")" && pwd)
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/audio/ovoz.wav}; OUT=${3:-$D/telefonga_moralagan_qoshni.mp4}
PY=/tmp/claude-0/wvenv/bin/python
SFX=/tmp/claude-0/audio/sfx_telefon.wav; LOGO=/tmp/claude-0/logo/logo_rgba.png; EC=/tmp/claude-0/endcard_telefon
mkdir -p /tmp/claude-0/audio /tmp/claude-0/logo
$PY -I "$D/sfx.py" "$SFX"
$PY -I "$D/logo_prep.py" "$D/zuck_films_logo.png" "$LOGO"
$PY -I "$D/endcard.py" "$FR/0972.png" "$LOGO" "$EC" 60
T() { python3 -c "print(f'{($1-1)/24:.3f}')"; }
XA=5.28; YQ=37.82; RE=$(T 604); FI=38.64
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -framerate 24 -i "$EC/ec_%04d.png" -loop 1 -framerate 24 -i "$LOGO" \
  -i "$VO" -i "$SFX" \
  -filter_complex "[0:v]trim=end_frame=972,scale=1080:1920:flags=lanczos,setsar=1,
      lutyuv=y='min(255,val*1.6+60)':enable='between(t,$RE,$RE+0.08)+between(t,$FI,$FI+0.06)',
      lutrgb=r='min(255,val*1.5+60)':g='val*0.55':b='val*0.55':enable='between(t,$XA,$XA+0.14)+between(t,$YQ,$YQ+0.14)',
      vignette=PI/5,noise=alls=2:allf=t,fade=t=in:st=0:d=0.08[main];
    [2:v]scale=230:-1,format=rgba,colorchannelmixer=aa=0.85,fade=t=in:st=0.25:d=0.5:alpha=1[wm];
    [main][wm]overlay=x=W-w-36:y=64:shortest=1[mw];
    [1:v]scale=1080:1920,setsar=1,noise=alls=2:allf=t[ec];
    [mw][ec]concat=n=2:v=1:a=0,format=yuv420p[v];
    [3:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [4:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.75[fx];
    [fx][vsc]sidechaincompress=threshold=0.05:ratio=3:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:43.0,afade=t=out:st=42.45:d=0.55[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 25 -maxrate 3M -bufsize 6M -c:a aac -b:a 160k -t 43.0 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size:stream=width,height,r_frame_rate -of compact "$OUT"
