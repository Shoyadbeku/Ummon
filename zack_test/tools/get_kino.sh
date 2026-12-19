#!/bin/bash
# "Kinoda o'rindiqni tepgan bola" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Brian Lewis Kate Bryce Joe Megan Jody David; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx" & done
for a in Sitting_Idle_5 Sitting_Idle_4 Sitting_Idle_3 Sitting_2 Sitting_4 Sitting_Rubbing_Arm Sitting_Laughing Sitting_Talking \
         Talking_4 Talking_7 Hanging_Idle_3 Hanging_Idle_2 Braced_Hang Walking Female_Walk Kneeling_Inspecting Kneeling_Idle \
         Crawl_Forward Crawling Laying_3 Laying_2 Laying_Sleeping Nervously_Look_Around Sit_To_Stand Kicking_Out Laying_Moaning; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
wait
H=$(dirname "$0")
python3 -I $H/ph_get.py laminate_floor_02 painted_plaster_wall asphalt_02 concrete_pavement \
  potted_plant_01 fancy_picture_frame_01 alarm_clock_01 Shelf_01 
$H/bk_get.sh "car" c3c28d91 /tmp/claude-0/assets/bk
mkdir -p /tmp/claude-0/tools && [ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || (cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
[ -s /tmp/claude-0/assets/bk/c3c28d91_u.glb ] || /tmp/claude-0/tools/node_modules/.bin/gltf-transform copy /tmp/claude-0/assets/bk/c3c28d91.glb /tmp/claude-0/assets/bk/c3c28d91_u.glb
ls -la $D/chars $D/anims | awk '{print $5, $9}'
