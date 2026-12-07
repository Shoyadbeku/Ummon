#!/usr/bin/env bash
# Barcha kadrlarni ikki parallel ishchi bilan render qilish (qolgan joyidan davom etadi).
# Foydalanish: ZACK_ASSETS=/assets run_all.sh FRAMES_DIR [samples]
set -u
FR=${1:?frames dir}; SAMP=${2:-8}
HERE=$(cd "$(dirname "$0")" && pwd)
worker() {
  for s in "$@"; do
    python3 "$HERE/render_shot.py" --shot "$s" --out "$FR/s$(printf %02d "$s")" --samples "$SAMP" 2>&1 \
      | grep -E "DONE|Error|Traceback" ; done
}
# ishchilarga og'irligi bo'yicha taxminan teng bo'lingan
worker 7 3 2 5 9 12 &
worker 11 4 1 10 6 8 &
wait
echo ALLDONE
