# bash full.sh <frames dir>: full 4K render, three interleaved processes (resumable)
for k in 0 1 2; do RESUME=1 node render.mjs $1 $k-1062 3 0.96 > $1.$k.log 2>&1 & done; wait
