#!/bin/bash
# To'liq render + telefon galereyasiga mos yakuniy kodlash. CHROME=<headless shell yo'li> bash render.sh
set -euo pipefail; cd "$(dirname "$0")"; mkdir -p out
npx remotion render src/index.ts Ozodbek out/master.mp4 --codec=h264 --crf=14 --concurrency=4 --log=error ${CHROME:+--browser-executable="$CHROME"}
bash finish.sh
