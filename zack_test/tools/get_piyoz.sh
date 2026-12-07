#!/usr/bin/env bash
# "Piyoz va ko'z yoshi" videosi uchun barcha bepul assetlar (login kerak emas).
# Foydalanish: get_piyoz.sh /tmp/claude-0/assets
set -euo pipefail
A=${1:?assets dir}; T=$(cd "$(dirname "$0")" && pwd)
"$T/get_mixamo.sh" "$A/mixamo" Megan -- Texting_While_Standing Crying Breathing_Idle
python3 "$T/get_polyhaven.py" "$A/ph" model:yellow_onion model:wooden_cutting_board model:wooden_bowl_01 \
  model:potted_plant_01 model:vintage_electric_kettle model:food_apple_01 model:lemon model:food_kiwi_01 \
  tex:wood_floor tex:long_white_tiles hdri:kloofendal_48d_partly_cloudy_puresky
# BlenderKit: oshxona (984fd8f8) va muzlatkich (1d8e72d5); Draco siqilishini yechamiz
for id in 984fd8f8 1d8e72d5; do
  [ -s "$A/bk/${id}_d.glb" ] && continue
  "$T/bk_get.sh" "$([ $id = 984fd8f8 ] && echo 'Compact moder kitchen' || echo refrigerator)" $id "$A/bk"
  gltf-transform copy "$A/bk/$id.glb" "$A/bk/${id}_d.glb"
done
