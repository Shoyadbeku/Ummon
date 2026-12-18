#!/bin/bash
# "Avtobusga ulgurmaslik" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Brian Lewis; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
for a in Sprint Running_8 Fast_Run Jogging Slow_Run Run_To_Stop_3 Arm_Stretching Neck_Stretching Driving Breathing_Idle \
         Looking_Around Disappointed Idle_10 Jumping_Jacks Walking Look_Over_Shoulder; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; sleep 1; done
H=$(dirname "$0")
python3 -I $H/ph_get.py kloofendal_48d_partly_cloudy_puresky asphalt_02 concrete_pavement painted_plaster_wall \
  beige_wall_001 red_brick_03 rectangular_facade_tiles grey_plaster_02 \
  street_lamp_01 fire_hydrant metal_trash_can tree_small_02 shrub_01 planter_box_01
BK=/tmp/claude-0/assets/bk; mkdir -p $BK
[ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || (mkdir -p /tmp/claude-0/tools && cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
for p in "bus:a30c8001" "bus station:ea490077"; do q=${p%%:*}; id=${p##*:}      # Neoplan Skyliner avtobusi, bekat
  [ -s $BK/$id.glb ] || $H/bk_get.sh "$q" $id $BK
  [ -s $BK/${id}_u.glb ] || /tmp/claude-0/tools/node_modules/.bin/gltf-transform copy $BK/$id.glb $BK/${id}_u.glb
done
ls -la $D/chars $D/anims $BK | awk '{print $5, $9}'
