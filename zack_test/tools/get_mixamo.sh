#!/usr/bin/env bash
# Mixamo qahramon va harakatlarini HF to'plamidan yuklash (login kerak emas).
# Foydalanish: get_mixamo.sh OUT_DIR Megan Kate -- Stomach_Hit Taking_Item ...
# Argumentsiz: Megan, Kate va mashina voqeasi harakatlari /tmp/claude-0/assets/mixamo ga
# (chars/ + anims/ — mixchar.load_character uchun; char/ + anim/ — mixchar.import_character uchun).
set -euo pipefail
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
if [ $# -le 1 ]; then
  D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
  for c in Megan Kate; do curl -sSfL -o $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
  for a in Angry_Point Angry_Gesture_3 Annoyed_Head_Shake Dismissing_Gesture_2 Catwalk_Walk_Start_Turn_180_Right_2 Female_Walk Entering_Car; do
    curl -sSfL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; done
  exit 0
fi
OUT=${1:?out dir}; shift
mkdir -p "$OUT/char" "$OUT/anim"
mode=char
for x in "$@"; do
  if [ "$x" = "--" ]; then mode=anim; continue; fi
  if [ $mode = char ]; then src="character_refined/$x.fbx"; dst="$OUT/char/$x.fbx"
  else src="animation_motion/$x.fbx"; dst="$OUT/anim/$x.fbx"; fi
  [ -s "$dst" ] || curl -sSfL --retry 4 -o "$dst" "$B/$src"
  echo "ok $dst"
done
