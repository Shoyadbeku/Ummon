#!/bin/bash
# "Singan suyak qanday bitadi" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims $D/prev
for c in Megan; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx" & done
for a in Jogging Falling_Down Fall_Flat Falling_Flat_Impact Fallen_Idle Getting_Up Sitting_Rubbing_Arm Sitting_Idle_4 Bicep_Curl Fist_Pump_2 Injured_Walking; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
wait
H=$(dirname "$0")
python3 -I $H/ph_get.py kloofendal_48d_partly_cloudy_puresky laminate_floor_02 painted_plaster_wall asphalt_02 concrete_pavement \
  Sofa_01 modern_coffee_table_01 potted_plant_01 fancy_picture_frame_01 painted_wooden_bench
ls -la $D/chars $D/anims | awk '{print $5, $9}'
