# quick look: prev.sh <name> <cols> <frames for process 1> [frames for process 2] ...
o=$1; c=$2; shift 2; rm -rf ${TMPDIR:-/tmp}/st_$o; D=${TMPDIR:-/tmp}/st_$o
for r in "$@"; do (HASH="#s0.3" timeout 115 node render.mjs $D $r 1 0.9 2>&1 | grep -v Driver | head -6) & done; wait
n=$(ls $D | wc -l); ffmpeg -v error -y -pattern_type glob -i "$D/*.jpg" -vf "scale=310:-1,tile=${c}x$(( (n+c-1)/c ))" -frames:v 1 $D.jpg
