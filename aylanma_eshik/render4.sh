#!/bin/bash
# to'liq 4K render: render4.sh <kadrlar papkasi> [oxirgi kadr]; to'xtab qolsa qayta ishga tushiring, tayyor kadrlar saqlanadi
O=$1; E=${2:-1297}; for p in 0 1 2 3; do RESUME=1 node render.mjs $O $p-$E 4 0.96 2>&1 | grep -E "ERR|error|done" & done; wait
