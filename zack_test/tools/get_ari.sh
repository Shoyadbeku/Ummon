#!/usr/bin/env bash
# "Asalari chaqishi" videosi uchun barcha bepul assetlar (login kerak emas).
# Foydalanish: get_ari.sh /tmp/claude-0/assets
set -euo pipefail
A=${1:?assets dir}; T=$(cd "$(dirname "$0")" && pwd)
GT=${GLTF_TRANSFORM:-gltf-transform}
"$T/get_mixamo.sh" "$A/mixamo" Megan -- Breathing_Idle Hit_Reaction_4 Look_Around_2 Reacting Terrified Looking_Down
PH_DIR="$A/ph/" python3 -I "$T/ph_get.py" kloofendal_48d_partly_cloudy_puresky aerial_grass_rock potted_plant_01
# BlenderKit: asalari (11415f25, rig: qanot/qorin/oyoq suyaklari), bog' skameykasi (e437c852); Draco'ni yechamiz
for spec in "11415f25|Honey bee" "e437c852|Garden Bench"; do
  id=${spec%%|*}; q=${spec#*|}
  [ -s "$A/bk/${id}_d.glb" ] && continue
  "$T/bk_get.sh" "$q" "$id" "$A/bk"
  "$GT" copy "$A/bk/$id.glb" "$A/bk/${id}_d.glb"
done
