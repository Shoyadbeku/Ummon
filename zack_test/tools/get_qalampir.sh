#!/usr/bin/env bash
# "Achchiq qalampir" videosi uchun barcha bepul assetlar (login kerak emas).
# Foydalanish: get_qalampir.sh /tmp/claude-0/assets
set -euo pipefail
A=${1:?assets dir}; T=$(cd "$(dirname "$0")" && pwd)
GT=${GLTF_TRANSFORM:-gltf-transform}
"$T/get_mixamo.sh" "$A/mixamo" Megan -- Breathing_Idle Texting_While_Standing Drinking Wiping_Sweat \
  Relieved_Sigh Standing_Yell_2 Reacting Crying Shaking_It_Off Happy_Idle
python3 -I "$T/get_polyhaven.py" "$A/ph" model:wooden_cutting_board model:wooden_bowl_01 model:potted_plant_01 \
  model:vintage_electric_kettle model:food_lime_01 model:lemon tex:wood_floor tex:long_white_tiles \
  hdri:kloofendal_48d_partly_cloudy_puresky
# BlenderKit: oshxona (984fd8f8), likopchadagi achchiq qalampirlar (78949041); Draco siqilishini yechamiz
for spec in "984fd8f8|Compact moder kitchen" "78949041|red hot chilli peppers on plate"; do
  id=${spec%%|*}; q=${spec#*|}
  [ -s "$A/bk/${id}_d.glb" ] && continue
  "$T/bk_get.sh" "$q" "$id" "$A/bk"
  "$GT" copy "$A/bk/$id.glb" "$A/bk/${id}_d.glb"
done
