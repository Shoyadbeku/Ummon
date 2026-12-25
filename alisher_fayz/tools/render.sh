#!/bin/bash
# Video qismini render qiladi (ovoz yakunla.sh da qo'shiladi)
cd "$(dirname "$0")/../remotion" && npx remotion render src/index.ts Main "$1" --muted --concurrency=4 --codec=h264 --crf=14 --x264-preset=veryfast --browser-executable=/opt/pw-browsers/chromium_headless_shell --log=error
