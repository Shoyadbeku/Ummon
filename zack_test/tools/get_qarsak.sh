#!/bin/bash
# "Yolg'iz qarsak" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Megan Brian Kate Joe Jody David Lewis Bryce; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
for a in Standing_Clap_2 Clapping Sitting_Clap_3 Sitting_Idle_5 Sitting_Idle_4 Sitting_Idle_3 Sitting_Talking Seated_Idle \
         Walking Female_Walk Entering_Car Laying_Sleeping Waking Look_Around Standing_Idle; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; done
H=$(dirname "$0")
python3 -I $H/ph_get.py laminate_floor_02 painted_plaster_wall asphalt_02 concrete_pavement \
  potted_plant_01 fancy_picture_frame_01 alarm_clock_01 WoodenTable_01 
$H/bk_get.sh "car" c3c28d91 /tmp/claude-0/assets/bk
mkdir -p /tmp/claude-0/tools && [ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || (cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
[ -s /tmp/claude-0/assets/bk/c3c28d91_u.glb ] || /tmp/claude-0/tools/node_modules/.bin/gltf-transform copy /tmp/claude-0/assets/bk/c3c28d91.glb /tmp/claude-0/assets/bk/c3c28d91_u.glb
ls -la $D/chars $D/anims | awk '{print $5, $9}'
