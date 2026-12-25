#!/bin/bash
# Kadrlar varag'i: bash sheet.sh <papka> <chiqish.jpg> <ustun x qator>
ffmpeg -v error -y -pattern_type glob -i "$1/f*.jpg" -vf "scale=320:-1,tile=$3" -frames:v 1 $2
