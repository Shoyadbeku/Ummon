#!/bin/bash
# "Qachon uylanasan?" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Josh Kate Martha Brian Megan James Joe Jody David Lewis; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
for a in Seated_Idle Sitting_Talking Sitting_Talking_2 Sitting_And_Pointing Sitting_Disapproval Sitting_Laughing Sitting_Disbelief_2 \
         Sitting_Disbelief_3 Asking_Question Pointing_2 Kneeling_Down Kneeling Kneeling_Pointing Telling_A_Secret Talking_2 Happy_Idle \
         Clapping Dancing Sad_Idle Sad_Idle_2 Terrified Reacting Shrugging Standing_Idle Idle_7 Laughing Talking_At_Watercooler; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; done
H=$(dirname "$0")
python3 -I $H/ph_get.py kloofendal_overcast_puresky laminate_floor_02 painted_plaster_wall concrete_pavement \
  dining_table dining_chair_02 Chandelier_01 Chandelier_02 tea_set_01 brass_candleholders food_pomegranate_01 carrot_cake \
  wall_clock potted_plant_01 fancy_picture_frame_01 sofa_02 round_wooden_table_01 anthurium_botany_01 shrub_01 island_tree_01 \
  marble_01 grass_path_2 rocky_trail
BK=/tmp/claude-0/assets/bk; mkdir -p $BK
for id in c3bb3fa5 5c86cf76; do
  case $id in c3bb3fa5) q="ring box";; 5c86cf76) q="umbrella";; esac
  [ -s $BK/$id.glb ] || $H/bk_get.sh "$q" $id $BK
  [ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || (mkdir -p /tmp/claude-0/tools && cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
  [ -s $BK/${id}_u.glb ] || /tmp/claude-0/tools/node_modules/.bin/gltf-transform copy $BK/$id.glb $BK/${id}_u.glb
done
ls -la $D/chars $D/anims $BK | awk '{print $5, $9}'
