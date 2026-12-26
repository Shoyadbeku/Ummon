# prev.sh out cols range... : quick contact sheet
o=$1; c=$2; shift 2; rm -rf st_$o; for r in "$@"; do (HASH="#s${Q:-0.25}" timeout 110 node render.mjs st_$o $r 1 0.9 2>&1 | grep -v Driver | sort | uniq -c | head -8) & done; wait; n=$(ls st_$o|wc -l); ffmpeg -v error -y -pattern_type glob -i "st_$o/*.jpg" -vf "scale=${SW:-300}:-1,tile=${c}x$(( (n+c-1)/c ))" -frames:v 1 work/$o.jpg
