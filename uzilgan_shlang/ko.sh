#!/bin/bash
# tez ko'rik: bash ko.sh <chiqish papkasi> <kadrlar 0,20,41> [ustunlar]
D=$1; rm -rf "$D"; mkdir -p "$D"; HASH="#s0.25" node render.mjs "$D" "$2" 1 0.9 && ffmpeg -loglevel error -y -pattern_type glob -i "$D/f*.jpg" -vf "scale=400:-1,tile=${3:-6}x$(( ($(echo $2 | tr ',' '\n' | wc -l) + ${3:-6} - 1) / ${3:-6} ))" -frames:v 1 "$D/sheet.png"
