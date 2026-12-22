cd "$WORK"; set -e
cd proj; [ -s ../out/a.mp4 ] || npx remotion render ../bundle Documentary ../out/a.mp4 --frames=0-70 --muted --concurrency=4 --crf=14 --jpeg-quality=95 --browser-executable=$CHR --log=error; cd ..
F=$(ls out/v_*.mp4); IN="-i out/a.mp4"; n=1; G="[0:v]setpts=PTS-STARTPTS[x0];"; L="[x0]"
for f in $F; do IN="$IN -i $f"; if [ $n = 1 ]; then G="$G[1:v]trim=start_frame=71,setpts=PTS-STARTPTS[x1];"; else G="$G[$n:v]setpts=PTS-STARTPTS[x$n];"; fi; L="$L[x$n]"; n=$((n+1)); done
C="-c:a aac -b:a 320k -ar 48000 -movflags +faststart -color_primaries bt709 -color_trc bt709 -colorspace bt709"
ffmpeg -v error -y $IN -i proj/public/audio/mix.wav -filter_complex "$G${L}concat=n=$n:v=1[v];[v]scale=out_color_matrix=bt709:out_range=tv,noise=alls=4:allf=t,format=yuv420p,split[p][q];[q]ass=captions.ass[s]" \
 -map "[s]" -map $n:a -c:v libx264 -preset fast -profile:v high -crf 19 -maxrate 10M -bufsize 20M -r 30 $C out/Final_YouTube_Video_16x9.mp4 \
 -map "[p]" -map $n:a -c:v libx264 -preset fast -profile:v high -crf 22 -maxrate 6M -bufsize 12M -r 30 $C out/Final_YouTube_Video_16x9_subtitrsiz.mp4
echo FINALDONE
