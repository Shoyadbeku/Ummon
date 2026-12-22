cd "$WORK"/proj; mkdir -p ../out
for s in $(seq 0 1500 12629); do e=$((s+1499)); [ $e -ge 12630 ] && e=12629; f=../out/v_$(printf %05d $s).mp4; [ -s $f ] && continue
npx remotion render ../bundle Documentary $f --frames=$s-$e --muted --concurrency=4 --crf=14 --x264-preset=veryfast --jpeg-quality=95 --browser-executable=$CHR --offthreadvideo-cache-size-in-bytes=900000000 --log=error; echo "$s $(date +%T)"; done; echo ALLDONE
