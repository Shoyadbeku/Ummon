#!/bin/bash
# "72 soat uxlamasangiz" videosi uchun assetlar: uyqusizlik assetlari + mast yurish, sharpa (hammasi bepul, login kerak emas)
H=$(dirname "$0"); bash $H/get_uyqusizlik.sh
B=https://huggingface.co/datasets/Linzhan/Mixamo-Animations-Characters/resolve/main
D=${1:-/tmp/claude-0/assets/mixamo}
curl -sSL -o $D/chars/Parasite.fbx "$B/character_refined/Parasite_L_Starkie.fbx" &
for a in Drunk_Walk Walking_10; do curl -sSL -o $D/anims/$a.fbx "$B/animation_motion/$a.fbx" & done
wait; ls -la $D/chars/Parasite.fbx $D/anims/Drunk_Walk.fbx $D/anims/Walking_10.fbx | awk '{print $5, $9}'
