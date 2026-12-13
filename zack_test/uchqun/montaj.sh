#!/bin/bash
# Kadrlarni 24 fps MP4 ga yig'ish (432x768 -> 1080x1920) + ovoz (wav) + tovush effektlari (sfx.py) + ZUCK FILMS logosi.
# Zack D. montaji: zarba (1.46 s), rentgen (6.79 s), neyronlar (20.13 s), yonish (23.92 s), yorug'lik (27.79 s) da oq,
# miya ensaga urilganda (19.42 s) qizil chaqnash; vinyetka, kino donadorligi. Effektlar ovoz eshitilganda pasayadi (sidechain).
# Screen aralashma RGB (gbrp) da: YUV da rang kanallari ham qo'shilib, kadr pushti bo'lib ketadi.
# Logo: butun video davomida o'ng yuqori burchakda kichik (screen aralashma), oxirida 2.5 s lik logo kartasi
# (kattalashib chiqadi, oq chaqnash, nur o'tadi).
# montaj.sh <kadrlar_papkasi> <ovoz.wav> <logo.png> <chiqish.mp4> [sfx.wav]
D=$(dirname "$0")
FR=${1:-/tmp/claude-0/frames}; VO=${2:-/tmp/claude-0/ovoz34.wav}; LOGO=${3:-$D/logo.png}; OUT=${4:-$D/bosh_urilsa_uchqun.mp4}
SFX=${5:-/tmp/claude-0/audio/sfx_uchqun.wav}
[ -f "$SFX" ] || python3 -I "$D/sfx.py" "$SFX"
NF=751; TM=$(python3 -c "print($NF/24)"); TE=2.5; TT=$(python3 -c "print($NF/24+$TE)")
ffmpeg -y -v error -framerate 24 -i "$FR/%04d.png" -i "$VO" -i "$SFX" -loop 1 -framerate 24 -i "$LOGO" -frames:v $((NF + 60)) \
  -filter_complex "
    [0:v]scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,setsar=1,
      lutrgb=r='min(255,val*1.5+60)':g='val*0.55':b='val*0.55':enable='between(t,19.417,19.54)',
      lutyuv=y='min(255,val*1.8+90)':enable='between(t,1.458,1.54)+between(t,6.792,6.86)+between(t,20.125,20.17)+between(t,23.917,23.99)+between(t,27.79,27.87)',
      vignette=PI/5,noise=alls=5:allf=t,fade=t=in:st=0:d=0.06,format=gbrp[main];
    [3:v]split=2[lg1][lg2];
    [lg1]crop=1100:520:70:350,scale=250:-2,format=rgb24,pad=1080:1920:800:70:black,format=gbrp,trim=duration=$TM,setpts=PTS-STARTPTS[wm];
    [main][wm]blend=all_mode=screen:all_opacity=0.85,format=yuv420p,setpts=PTS-STARTPTS[mainw];
    [lg2]crop=1180:620:30:300,format=rgb24,scale=784:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,
      zoompan=z='1+0.25*(1-pow(1-min(1,on/13),3))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=24,format=yuv420p,trim=duration=$TE,setpts=PTS-STARTPTS,
      geq=lum='min(255,lum(X,Y)+gt(lum(X,Y),35)*170*exp(-pow((X+0.45*Y)-(T-0.7)*2400-300,2)/9000))':cb='cb(X,Y)':cr='cr(X,Y)',
      lutyuv=y='min(255,val*2+120)':enable='lt(t,0.07)',fade=t=in:st=0:d=0.04:color=white,fade=t=out:st=2.2:d=0.3,noise=alls=3:allf=t[end];
    [mainw][end]concat=n=2:v=1:a=0[v];
    [1:a]aformat=sample_rates=48000:channel_layouts=mono,apad,asplit=2[vo][vsc];
    [2:a]aformat=sample_rates=48000:channel_layouts=mono,volume=0.9[fx];
    [fx][vsc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[fxd];
    [vo][fxd]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:$TT[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 20 -maxrate 10M -bufsize 20M -profile:v high -pix_fmt yuv420p \
  -c:a aac -b:a 192k -t $TT -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration:stream=width,height,r_frame_rate -of compact "$OUT"
