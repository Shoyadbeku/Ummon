#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (1080x1920) + ovoz (wav) + tovush effektlari (sfx.py) + ZUCK FILMS logosi.
# Zack D. montaji: oq chaqnash (bo'g'ilish 2.54 s, rentgen 5.04 s, tomchi traxeyada 17.13 s, havo otilishi 23.13 s,
# uloqtirish 26.46 s), qizil chaqnash (trevoga 20.92/21.58 s); vinyetka, kino donadorligi.
# Logo: butun video davomida tepada kichik (soyali) watermark; oxirida (34.79–36.4 s) xiralashgan oxirgi kadr ustida
# logo "pop" bo'lib kattalashadi, oq chaqnash + porlash.
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <chiqish.mp4> [sfx.wav]
D=$(dirname "$0")
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/audio/ovoz.wav}; OUT=${3:-$D/suvga_bogilish.mp4}
SFX=${4:-/tmp/claude-0/audio/sfx_yot.wav}
N=${N:-835}; VD=34.79; TOT=36.4
[ -f "$SFX" ] || /tmp/claude-0/bvenv/bin/python -I "$D/sfx.py" "$SFX"
TMP=$(mktemp -d)
# logo: qora fon -> alfa (alfa = eng yorqin kanal, rang qayta normallashtiriladi)
ffmpeg -y -v error -i "$D/logo_zuck_films.png" -vf "crop=1150:560:45:330,format=rgba,
  geq=r='min(255,r(X,Y)*255/max(1,max(r(X,Y),max(g(X,Y),b(X,Y)))))':g='min(255,g(X,Y)*255/max(1,max(r(X,Y),max(g(X,Y),b(X,Y)))))':b='min(255,b(X,Y)*255/max(1,max(r(X,Y),max(g(X,Y),b(X,Y)))))':a='min(255,1.25*max(r(X,Y),max(g(X,Y),b(X,Y))))'" \
  "$TMP/logo_a.png"
# oxirgi karta: logo "pop" (0.5 -> 1.12 -> 1.0), har kadr alohida PNG
mkdir -p "$TMP/pop"
for k in $(seq 0 39); do
  S=$(python3 -c "t=$k/24.0
s=0.5+0.62*t/0.22 if t<0.22 else (1.12-0.15*(t-0.22)/0.2 if t<0.42 else 0.97+0.03*min(1,(t-0.42)/0.4))
print(int(940*s)//2*2)")
  A=$(python3 -c "print(min(1.0,($k+1)/3.0))")
  ffmpeg -y -v error -i "$TMP/logo_a.png" -vf "scale=$S:-1,format=rgba,colorchannelmixer=aa=$A,pad=1100:600:(ow-iw)/2:(oh-ih)/2:color=black@0" "$TMP/pop/$(printf %02d $k).png"
done
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -i "$VO" -i "$SFX" -loop 1 -framerate 24 -i "$TMP/logo_a.png" -itsoffset $VD -framerate 24 -i "$TMP/pop/%02d.png" \
  -filter_complex "[0:v]trim=end_frame=$N,scale=1080:1920:flags=lanczos,
      lutyuv=y='min(255,val*1.8+80)':enable='between(t,2.54,2.62)+between(t,5.04,5.10)+between(t,17.13,17.19)+between(t,23.13,23.19)+between(t,26.46,26.52)',
      lutrgb=r='min(255,val*1.5+50)':g='val*0.6':b='val*0.6':enable='between(t,20.92,21.0)+between(t,21.58,21.66)',
      vignette=PI/5,noise=alls=5:allf=t,fade=t=in:st=0:d=0.08,
      tpad=stop_mode=clone:stop_duration=1.62,format=yuv420p,split=2[base][last];
    [last]trim=start=$VD,setpts=PTS-STARTPTS,boxblur=18:2,eq=brightness=-0.32:saturation=0.7,setpts=PTS+$VD/TB[endbg];
    [base][endbg]overlay=enable='gte(t,$VD)'[v1];
    [3:v]split=2[lw][lb];
    [lw]scale=330:-1,format=rgba,colorchannelmixer=aa=0.9[wm];
    [lb]scale=330:-1,format=rgba,colorchannelmixer=rr=0:gg=0:bb=0:aa=0.75,boxblur=6:2[wms];
    [4:v]tpad=stop_mode=clone:stop_duration=2,format=rgba[endlogo];
    [v1][wms]overlay=x=(W-w)/2+3:y=74:enable='lt(t,$VD)'[v2];
    [v2][wm]overlay=x=(W-w)/2:y=70:enable='lt(t,$VD)'[v3];
    [v3][endlogo]overlay=x=(W-w)/2:y=(H-h)/2-40:enable='gte(t,$VD)',
      lutyuv=y='min(255,val*1.7+70)':enable='between(t,35.12,35.2)',
      fade=t=out:st=36.0:d=0.4,format=yuv420p[v];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [2:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.9[fx];
    [fx][vsc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:$TOT,afade=t=out:st=36.0:d=0.4[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset ${PRESET:-slow} -crf 22 -maxrate 9M -bufsize 18M -c:a aac -b:a 192k -t $TOT -movflags +faststart "$OUT"
rm -rf "$TMP"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
