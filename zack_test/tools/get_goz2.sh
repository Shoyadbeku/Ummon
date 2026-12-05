#!/bin/bash
# "G'oz terisi 2" videosi uchun manbalar: get_goz.sh (ko'cha, teri, o'rmon) + xona (Poly Haven) + o'tirish harakatlari.
H=$(dirname "$0")
bash $H/get_goz.sh "$@"
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}
for a in Sitting_Idle_4; do [ -s $D/anims/$a.fbx ] || curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; done
python3 -I $H/ph_get.py Sofa_01 modern_coffee_table_01 potted_plant_01 fancy_picture_frame_01 laminate_floor_02 painted_plaster_wall
