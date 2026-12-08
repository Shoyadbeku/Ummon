#!/usr/bin/env bash
# Barcha 13 kadrni ikki parallel ishchi bilan render qilish (qolgan joyidan davom etadi).
# Foydalanish: ZACK_ASSETS=/assets PY=/tmp/claude-0/bvenv/bin/python run_all.sh FRAMES_DIR [samples]
set -u
FR=${1:?frames dir}; SAMP=${2:-10}; PY=${PY:-python3}
HERE=$(cd "$(dirname "$0")" && pwd)
worker() {
  for s in "$@"; do
    "$PY" -I "$HERE/render_shot.py" --shot "$s" --out "$FR/s$(printf %02d "$s")" --samples "$SAMP" 2>&1 \
      | grep -E "DONE|Error|Traceback" ; done
}
# og'irligi bo'yicha taxminan teng: makro til (06, 12) va olovli kadrlar sekinroq
worker 6 2 9 13 7 3 &
worker 12 5 11 4 10 1 8 &
wait
echo ALLDONE
