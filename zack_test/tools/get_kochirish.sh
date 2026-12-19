#!/bin/bash
# "Kim kimdan ko'chiryapti" (testdan ko'chirish) videosi uchun assetlar (hammasi bepul, login kerak emas)
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}; mkdir -p $D/chars $D/anims
get() { # 429 (rate limit) bo'lsa kutib qayta urinadi
  for i in 1 2 3 4 5 6; do
    curl -sSL -o "$1" "$2"; s=$(stat -c %s "$1" 2>/dev/null || echo 0)
    [ "$s" -gt 2000 ] && return 0
    grep -q "Entry not found" "$1" 2>/dev/null && { echo "yo'q: $2"; rm -f "$1"; return 1; }
    sleep $((30 * i)); done; rm -f "$1"; echo "FAIL $2"; }
for c in Brian Joe Kate Megan Jody David Lewis; do [ -s $D/chars/$c.fbx ] || get $D/chars/$c.fbx "$B/character_refined/$c.fbx"; done
for a in Typing Writing Seated_Idle Sitting_Idle_3 Sitting_Idle_4 Sitting_Idle_5 Hand_Raising Sitting_Talking Thinking Looking_Down \
         Walking Standing_Idle Stand_Up Stand_To_Sit Sitting_Disbelief Shrugging Look_Around Head_Nod_Yes Annoyed_Head_Shake Talking Reading; do
  [ -s $D/anims/$a.fbx ] || get $D/anims/$a.fbx "$B/animation_motion/$a.fbx"; done
H=$(dirname "$0")
python3 -I $H/ph_get.py SchoolDesk_01 SchoolChair_01 wall_clock stationery_supplies WoodenTable_01 potted_plant_01 clipboard steel_frame_shelves_01 \
  laminate_floor_02 painted_plaster_wall kloofendal_48d_partly_cloudy_puresky
ls -la $D/chars $D/anims | awk '{print $5, $9}'
