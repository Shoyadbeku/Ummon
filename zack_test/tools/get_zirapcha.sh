#!/bin/bash
# "Zirapcha" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
[ -s $D/chars/Megan.fbx ] || curl -sSL -o $D/chars/Megan.fbx "$B/character_refined/Megan.fbx" &
for a in Lifting; do [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
wait
H=$(dirname "$0")
python3 -I $H/ph_get.py garden_nook leafy_grass old_planks_02 brown_planks_04 WoodenTable_02 handsaw_wood \
  garden_gloves_01 grass_medium_01
ls -la $D/chars $D/anims | awk '{print $5, $9}'
