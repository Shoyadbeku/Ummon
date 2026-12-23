# renders muted 1500-frame parts; usage: render_parts.sh [part...]
mkdir -p out; for p in ${@:-0 1 2 3 4 5 6 7 8 9}; do a=$((p*1500)); b=$((a+1499)); [ $b -gt 14699 ] && b=14699
[ -s out/p$p.mp4 ] || npx remotion render build Documentary out/t$p.mp4 --frames=$a-$b --muted --concurrency=4 --codec=h264 --crf=16 --x264-preset=veryfast --log=error && [ -s out/t$p.mp4 ] && mv out/t$p.mp4 out/p$p.mp4; echo part $p $(date +%T); done
