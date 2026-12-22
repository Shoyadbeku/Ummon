#!/bin/sh
npx remotion render src/index.ts Main "${1:-../Final_Video.mp4}" --codec=h264 --crf=17 --audio-codec=aac --audio-bitrate=256k --pixel-format=yuv420p --concurrency=4 ${CH:+--browser-executable=$CH}
