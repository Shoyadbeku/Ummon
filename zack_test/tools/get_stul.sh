#!/bin/bash
# "Stul ovozi" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Megan Brian Kate Joe Jody David Lewis Swat_Guy; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
for a in Stand_To_Sit Stand_Up Sitting_Idle_4 Sitting_Idle_5 Seated_Idle Sitting_3 Scared Reacting Hand_Raising Angry_Point \
         Female_Standing_Pose_8 Standing_Idle Bored Look_Around Walking Female_Walk Button_Pushing Sitting_Laughing Dice_Idle; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; done
H=$(dirname "$0")
python3 -I $H/ph_get.py laminate_floor_02 painted_plaster_wall potted_plant_01 fancy_picture_frame_01 kloofendal_48d_partly_cloudy_puresky
BK=/tmp/claude-0/assets/bk
$H/bk_get.sh "office chair" 5d54f3aa $BK      # Office chair black
$H/bk_get.sh "conference table" 158471b4 $BK  # Conference table 12 seats wenge
$H/bk_get.sh "door" 68fdd19e $BK              # Wooden Door
$H/bk_get.sh "laptop" e68dc9f3 $BK            # Laptop 14 inches
mkdir -p /tmp/claude-0/tools && [ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || (cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
for p in 5d54f3aa 158471b4 68fdd19e e68dc9f3; do
  [ -s $BK/${p}_u.glb ] || /tmp/claude-0/tools/node_modules/.bin/gltf-transform copy $BK/$p.glb $BK/${p}_u.glb; done
ls -la $D/chars $D/anims $BK | awk '{print $5, $9}'
