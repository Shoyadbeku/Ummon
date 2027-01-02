#!/bin/bash
# contact sheet: mont.sh <dir> <out.jpg> <cols> ; joins the newest preview frames
ffmpeg -v error -y -pattern_type glob -i "$1/*.jpg" -vf "scale=270:-2,tile=$3" -frames:v 1 $2
