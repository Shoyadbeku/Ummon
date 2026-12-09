#!/bin/bash
# "Okeanda sho'r suv ichish" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Brian; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx" & done
for a in Sitting_Idle Sitting_Idle_3 Sitting_Dazed Drinking Sitting_Disbelief_2 Kneeling_Inspecting Look_Around Laying_Breathless Sitting_Drinking Agony; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
wait
H=$(dirname "$0")
python3 -I $H/ph_get.py kloofendal_48d_partly_cloudy_puresky
ls -la $D/chars $D/anims | awk '{print $5, $9}'
echo "  bosh suyagi: bk_get.sh \"female skull\" 49c13194 + gltf-transform copy (CLAUDE.md)"
