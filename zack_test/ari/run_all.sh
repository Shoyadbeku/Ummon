#!/usr/bin/env bash
# Asalari: barcha 16 kadrni ikki parallel ishchi bilan render qilish (qolgan joyidan davom etadi).
# Foydalanish: ZACK_ASSETS=/tmp/claude-0/assets PY=/tmp/claude-0/bvenv/bin/python run_all.sh FRAMES_DIR [samples] [pct]
set -u
FR=${1:?frames dir}; SAMP=${2:-8}; PCT=${3:-80}; PY=${PY:-python3}
HERE=$(cd "$(dirname "$0")" && pwd)
worker() {
  for s in "$@"; do
    "$PY" -I "$HERE/render_shot.py" --shot "$s" --out "$FR/s$(printf %02d "$s")" --samples "$SAMP" --pct "$PCT" 2>&1 \
      | grep -E "DONE|Error|Traceback" ; done
}
# og'irligi bo'yicha taxminan teng (barmoq/karta makro kadrlari sekinroq)
worker 14 6 1 9 3 12 16 2 &
worker 13 10 8 5 7 11 4 15 &
wait
echo ALLDONE
