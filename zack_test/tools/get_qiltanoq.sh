#!/usr/bin/env bash
# "Tomoqqa qadalgan qiltanoq" videosi uchun barcha bepul assetlar (login kerak emas).
# Foydalanish: GLTF_TRANSFORM=/tmp/claude-0/tools/node_modules/.bin/gltf-transform get_qiltanoq.sh /tmp/claude-0/assets
set -euo pipefail
A=${1:?assets dir}; T=$(cd "$(dirname "$0")" && pwd)
GT=${GLTF_TRANSFORM:-gltf-transform}
"$T/get_mixamo.sh" "$A/mixamo" Megan -- Breathing_Idle Drinking Reacting Focus Relieved_Sigh Shaking_It_Off \
  Happy_Idle Standing_Yell_2 Texting_While_Standing Annoyed_Head_Shake Dismissing_Gesture_2
python3 -I "$T/get_polyhaven.py" "$A/ph" model:wooden_cutting_board model:wooden_bowl_01 model:potted_plant_01 \
  model:vintage_electric_kettle model:food_lime_01 model:lemon model:carved_wooden_plate model:fish_knife \
  model:WoodenTable_02 model:dining_chair_02 model:Shelf_01 model:ceramic_vase_01 model:ceramic_vase_03 \
  model:fancy_picture_frame_01 model:hanging_picture_frame_02 model:modern_ceiling_lamp_01 model:ArmChair_01 \
  tex:wood_floor tex:long_white_tiles hdri:kloofendal_48d_partly_cloudy_puresky
# BlenderKit: oshxona (984fd8f8), yirtilgan non bo'lagi (3e4255ab), non (fb7ac20d)
for spec in "984fd8f8|Compact moder kitchen" "3e4255ab|Torn bread" "fb7ac20d|Artisan Bread"; do
  id=${spec%%|*}; q=${spec#*|}
  [ -s "$A/bk/${id}_d.glb" ] && continue
  "$T/bk_get.sh" "$q" "$id" "$A/bk"
  "$GT" copy "$A/bk/$id.glb" "$A/bk/${id}_d.glb"
done
