# full 4K render: 4 workers over interleaved chunks, resumable
for r in 0-283 284-566 567-849 850-1132; do RESUME=1 node render.mjs out/frames $r 1 0.96 > out/log_$r.txt 2>&1 & done; wait
