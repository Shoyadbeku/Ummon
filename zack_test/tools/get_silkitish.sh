#!/bin/bash
# "Qo'l silkitish" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Megan Joe Kate Leonard Brian David Lewis Jody Louise Martha Elizabeth; do
  [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
for a in Waving Waving_2 Waving_3 Waving_Gesture Climbing_A_Rope Sneak_Walk_2 Female_Walk Walking Standing_Idle Bored \
         Look_Around Sitting_Idle_3 Sitting_Idle_4 Sitting_Idle_5 Sitting_Talking Stand_Up Talking Talking_2 Reacting \
         Catwalk_Idle Looking_Behind Seated_Idle Sitting_Disbelief_2; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; done
H=$(dirname "$0")
python3 -I $H/ph_get.py Sofa_01 modern_coffee_table_01 potted_plant_01 fancy_picture_frame_01 \
  kloofendal_48d_partly_cloudy_puresky laminate_floor_02 painted_plaster_wall asphalt_02 concrete_pavement
$H/bk_get.sh "car" c3c28d91 /tmp/claude-0/assets/bk
mkdir -p /tmp/claude-0/tools && [ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || (cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
[ -s /tmp/claude-0/assets/bk/c3c28d91_u.glb ] || /tmp/claude-0/tools/node_modules/.bin/gltf-transform copy /tmp/claude-0/assets/bk/c3c28d91.glb /tmp/claude-0/assets/bk/c3c28d91_u.glb
ls -la $D/chars $D/anims | awk '$5<1000{print "KICHIK:", $5, $9}'
