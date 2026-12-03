#!/bin/bash
# "Tunda oyoq tomir tortishi (tomir)" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Megan; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx" & done
for a in Laying_3 Laying_Sleeping Laying_Moaning Laying_Idle Sitting_Idle_2 Running_Tired Female_Walk Injured_Hurting_Idle Breathing_Idle; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
# statik pozalar (2 kadr) animation_motion/ da yo'q, animation/ papkasida
for a in Female_Sitting_Pose_7 Female_Sitting_Pose_2 Male_Sitting_Pose Male_Sitting_Pose_15; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation/$a.fbx" & done
wait
H=$(dirname "$0")
python3 -I $H/ph_get.py kloofendal_48d_partly_cloudy_puresky laminate_floor_02 painted_plaster_wall asphalt_02 concrete_pavement \
  WoodenTable_01 modern_arm_chair_01 desk_lamp_arm_01 alarm_clock_01 potted_plant_01 painted_wooden_nightstand \
  fancy_picture_frame_01 Shelf_01 book_encyclopedia_set_01 Sofa_01 modern_coffee_table_01
ls -la $D/chars $D/anims | awk '{print $5, $9}'
