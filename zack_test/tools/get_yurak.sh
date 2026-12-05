#!/bin/bash
# "Singan yurak sindromi" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
curl -sSL -o $D/chars/Kate.fbx "$B/character_refined/Kate.fbx" &
for a in Pacing_And_Talking_On_A_Phone Sad_Idle Crying Defeat Dying_6 Hit_Reaction_6 Reacting Relieved_Sigh Happy_Idle Breathing_Idle Block; do
  curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
wait
H=$(dirname "$0")
python3 -I $H/ph_get.py kloofendal_48d_partly_cloudy_puresky studio_small_09 laminate_floor_02 painted_plaster_wall \
  Sofa_01 potted_plant_01 fancy_picture_frame_01 modern_coffee_table_01
$H/bk_get.sh "heart anatomy" 652dce3c /tmp/claude-0/assets/bk      # Stylized Human Heart (BlenderKit, bepul)
mkdir -p /tmp/claude-0/tools && [ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || \
  (cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
/tmp/claude-0/tools/node_modules/.bin/gltf-transform copy /tmp/claude-0/assets/bk/652dce3c.glb /tmp/claude-0/assets/bk/652dce3c_u.glb
ls -la $D/chars $D/anims | awk '{print $5, $9}'
