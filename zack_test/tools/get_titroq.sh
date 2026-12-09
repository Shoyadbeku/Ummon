#!/bin/bash
# "Sovuqda tish taqillashi" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Megan; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx" & done
for a in Breathing_Idle Jumping_Jacks; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -f -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
wait
H=$(dirname "$0")
python3 -I $H/ph_get.py snowy_forest snow_02 rubber_tiles painted_plaster_wall street_lamp_01 fir_tree_01 painted_wooden_bench
BK=${BK_DIR:-/tmp/claude-0/assets/bk}
[ -s $BK/49c13194.glb ] || $H/bk_get.sh "female skull" 49c13194 $BK
ls -la $D/chars $D/anims | awk '{print $5, $9}'
