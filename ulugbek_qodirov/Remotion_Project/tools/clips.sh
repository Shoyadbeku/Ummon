# id name start srcdur outdur cropx(0..1) extra-filter
cd "$1"  # papkada vr/<pexels_id>.mp4 fayllari
O="$2"  # .../public/v
cat <<'L' | xargs -P 4 -L1 sh -c 'n=$1; sp=$(echo "$4/$3"|bc -l); ffmpeg -v error -y -threads 2 -ss $2 -t $3 -i vr/$0.mp4 -an -vf "setpts=(PTS-STARTPTS)*$sp,crop=w=min(iw\,ih*9/16):h=ih:x=(iw-ow)*$5:y=0,scale=1080:1920:flags=lanczos,fps=30${6:+,$6},setsar=1" -t $4 -c:v libx264 -crf 17 -preset veryfast -g 10 -pix_fmt yuv420p '$O'/$n.mp4 && echo $n'
9413800 toys 12 2.4 1.3 0.5
3929701 march 7 1.5 1.5 0.55
5198161 chalk 3 1.6 1.6 0.72
5197609 pupil 2 1.6 1.4 0.42
9694805 smoke 8 8 4 0.3
8938336 ball 0.1 2 1.0 0.36
5752365 punch 5.5 2.4 1.0 0.5
3945446 clap 1.05 0.9 0.9 0.42
856593 projector 4 3 2 0.45
7989632 cinema 1 3.2 2.6 0.5
7988176 seats 8 3.4 3.4 0.5
1534965 lamp 3 3 3 0.4
5319759 squat 6 3 1.6 0.55
5319754 lift 7 2 1.4 0.5
4761768 boxer 1 2.6 1.4 0.3
6130551 ecg 1 1.6 1.4 0.4
4686173 takeoff 2 9 1.8 0.5
5007168 landing 24 13 2 0.5 eq=brightness=0.03:contrast=1.15
6274529 mic 4 2 2 0.45
3941289 fans 14 5 2 0.5
17787329 tash 8 8 3 0.5 eq=brightness=0.12:contrast=1.6
3344052 candle 18.6 5 1.6 0.5
2910036 run 5.75 1.3 1.0 0.5
9466647 horse 6.4 1.3 1.0 0.62
L
