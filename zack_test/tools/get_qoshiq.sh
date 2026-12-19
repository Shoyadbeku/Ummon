#!/bin/bash
# "Qoshiq va uy orbitada" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Brian Megan; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
for a in Terrified Reacting Fishing_Cast Fishing_Idle Kneeling_Idle Looking_Around Standing_Idle Cheering Male_Crouch_Pose_4 \
         Pulling_A_Rope Surprised Scared; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; done
H=$(dirname "$0")
python3 -I $H/ph_get.py kloofendal_48d_partly_cloudy_puresky laminate_floor_02 painted_plaster_wall asphalt_02 concrete_pavement \
  aerial_grass_rock brown_mud_leaves_01 roof_09 potted_plant_01 wood_table_001 marble_01
K=/tmp/claude-0/assets/bk
for x in "single family residential house:d72f1565" "satellite:eed181f3" "stainless steel cooking pot:167ce761" \
         "wooden spoon:b8d32ddb" "fishing rod:d9a1b75a"; do
  q=${x%%:*}; p=${x##*:}; [ -s $K/$p.glb ] || $H/bk_get.sh "$q" $p $K
done
mkdir -p /tmp/claude-0/tools && [ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || (cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
for p in d72f1565 eed181f3 167ce761 b8d32ddb d9a1b75a; do
  [ -s $K/${p}_u.glb ] || /tmp/claude-0/tools/node_modules/.bin/gltf-transform copy $K/$p.glb $K/${p}_u.glb; done
ls -la $D/chars $D/anims $K | awk '{print $5, $9}'
# Yer teksturasi: Solar System Scope (CC BY 4.0, solarsystemscope.com)
E=/tmp/claude-0/assets/earth; mkdir -p $E
for t in earth_day:2k_earth_daymap earth_clouds:2k_earth_clouds stars:2k_stars; do
  [ -s $E/${t%%:*}.jpg ] || curl -sSL -o $E/${t%%:*}.jpg "https://www.solarsystemscope.com/textures/download/${t##*:}.jpg"; done
