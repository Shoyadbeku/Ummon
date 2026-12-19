#!/bin/bash
# "Telefonga mo'ralagan qo'shni" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Megan Brian; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
for a in Sitting_Idle_4 Sitting_Idle_5 Texting Texting_While_Standing Sitting_Disbelief Sitting_Disbelief_2 Sitting_Talking \
         Sitting_5 Sitting_2 Reacting Looking_Right Walking Walking_21 Sneak_Walk_2 Female_Walk Laying_Sleeping Laying_Idle_2 \
         Laying_Hand_Gesture Laying_Shaking_Head Shaking_Head_No Annoyed_Head_Shake Breathing_Idle Waking; do
  [ -s $D/anims/$a.fbx ] && [ $(stat -c %s $D/anims/$a.fbx) -gt 1000 ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; sleep 1; done
H=$(dirname "$0")
python3 -I $H/ph_get.py kloofendal_48d_partly_cloudy_puresky asphalt_02 concrete_pavement painted_plaster_wall \
  beige_wall_001 red_brick_03 rectangular_facade_tiles grey_plaster_02 laminate_floor_02 \
  street_lamp_01 tree_small_02 metal_trash_can alarm_clock_01 potted_plant_01 Shelf_01 fancy_picture_frame_01
ls -la $D/chars $D/anims | awk '{print $5, $9}'
