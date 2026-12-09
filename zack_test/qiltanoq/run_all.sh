#!/usr/bin/env bash
# Barcha 15 kadrni ikki parallel ishchi bilan render qilish (qolgan joyidan davom etadi).
# Foydalanish: ZACK_ASSETS=/assets PY=/tmp/claude-0/bvenv/bin/python run_all.sh FRAMES_DIR [samples] [pct]
set -u
FR=${1:?frames dir}; SAMP=${2:-8}; PCT=${3:-75}; PY=${PY:-python3}
HERE=$(cd "$(dirname "$0")" && pwd)
worker() {
  for s in "$@"; do
    "$PY" -I "$HERE/render_shot.py" --shot "$s" --out "$FR/s$(printf %02d "$s")" --samples "$SAMP" --pct "$PCT" 2>&1 \
      | grep -E "DONE|Error|Traceback" ; done
}
# og'irligi bo'yicha taxminan teng: oshxona kadrlari (~17 s/kadr) makro/rentgendan (~5–7 s) sekinroq
worker 4 1 2 13 6 9 5 15 &
worker 12 14 3 8 7 10 11 &
wait
echo ALLDONE
