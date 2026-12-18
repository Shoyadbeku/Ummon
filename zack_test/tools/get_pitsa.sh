#!/bin/bash
# "Pitsaning oxirgi bo'lagi" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Megan Lewis Jody Brian; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx" & done
for a in Seated_Idle Sitting_Talking Sitting_Disapproval Sitting_Disbelief_2 Sitting_Idle_3 Talking_6; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
wait
H=$(dirname "$0")
python3 -I $H/ph_get.py dining_table dining_chair_02 modern_ceiling_lamp_01 Sofa_01 potted_plant_01 fancy_picture_frame_01 \
  laminate_floor_02 painted_plaster_wall
# pitsa bo'lagi (BlenderKit, bepul, skaner) -> Draco'siz nusxa
BK=/tmp/claude-0/assets/bk; mkdir -p $BK
[ -s $BK/46f7e509.glb ] || $H/bk_get.sh "pizza" 46f7e509 $BK
if [ ! -s $BK/46f7e509_u.glb ]; then
  [ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || (mkdir -p /tmp/claude-0/tools && cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
  /tmp/claude-0/tools/node_modules/.bin/gltf-transform copy $BK/46f7e509.glb $BK/46f7e509_u.glb
fi
ls -la $D/chars $D/anims $BK | awk '{print $5, $9}'
