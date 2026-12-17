#!/bin/bash
# "Sovuq shok refleksi" videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
for c in Megan; do [ -s $D/chars/$c.fbx ] || curl -sSL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
for a in Breathing_Idle Forward_Jump Treading_Water Floating Swimming Female_Walk Terrified; do
  [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; sleep 1; done
H=$(dirname "$0")
# qishki ko'l HDRI (fon ko'rinadi: 4k), qor teksturasi
PH_RES=4k python3 -I $H/ph_get.py winter_lake_01
python3 -I $H/ph_get.py snow_02 kloofendal_48d_partly_cloudy_puresky
# ayol bosh suyagi (BlenderKit, bepul) -> Draco'siz nusxa (rentgen)
BK=/tmp/claude-0/assets/bk; mkdir -p $BK
[ -s $BK/49c13194.glb ] || $H/bk_get.sh "female skull" 49c13194 $BK
if [ ! -s $BK/49c13194_u.glb ]; then
  [ -x /tmp/claude-0/tools/node_modules/.bin/gltf-transform ] || (mkdir -p /tmp/claude-0/tools && cd /tmp/claude-0/tools && npm i --silent @gltf-transform/cli@4.1.1)
  /tmp/claude-0/tools/node_modules/.bin/gltf-transform copy $BK/49c13194.glb $BK/49c13194_u.glb
fi
ls -la $D/chars $D/anims $BK | awk '{print $5, $9}'
