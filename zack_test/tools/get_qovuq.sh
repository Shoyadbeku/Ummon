#!/bin/bash
# "Qovuq (siydikni ushlab turish)" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Megan; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx" & done
for a in Breathing_Idle Sitting_4 Sitting_3 Sitting_Idle_4 Typing Stand_Up Sit_To_Stand Stomach_Hit Walking_2 Female_Walk; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
wait
H=$(dirname "$0")
python3 -I $H/ph_get.py kloofendal_48d_partly_cloudy_puresky laminate_floor_02 painted_plaster_wall \
  Sofa_01 potted_plant_01 fancy_picture_frame_01 wooden_table_02 dining_chair_02 desk_lamp_arm_01
ls -la $D/chars $D/anims | awk '{print $5, $9}'
