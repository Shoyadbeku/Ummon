#!/bin/bash
# Manba videolardan kerakli bo'laklarni kesish. bash prep_clips.sh <manbalar papkasi> <chiqish papkasi>
# nom  id  boshlanish  davomiylik(chiqishda)  tezlik  crop(w:h:x:y yoki v<markaz 0..1>)  chiqish o'lchami
S=$1; O=$2; mkdir -p "$O"
one(){ n=$1 id=$2 ss=$3 d=$4 sp=$5 c=$6 sz=$7
 case $c in v*) c="ih*9/16:ih:(iw-ih*9/16)*${c#v}:0";; f) c="iw:ih:0:0";; esac
 [ "${n:0:4}" = arch ] && X="hqdn3d=3:3:7:7," || X=""
 [ $n = maq_door ] && F="minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc" || F=fps=30   # sekinlashtirilgan lavha silliq bo'lsin
 ffmpeg -v error -y -threads 1 -ss $ss -i "$S/$id.mp4" -an -vf "${X}crop=$c,scale=$sz:flags=lanczos,unsharp=5:5:0.6,setpts=(PTS-STARTPTS)/$sp,$F" -t $d -c:v libx264 -preset fast -crf 20 -g 15 -pix_fmt yuv420p -movflags +faststart "$O/$n.mp4" && echo "$n ok"; }
export -f one; export S O
xargs -P4 -L1 bash -c 'one "$@"' _ <<'L'
arch_hook KecvabaLqiY 100.2 3.6 1 350:350:170:2 1080:1080
arch_face KecvabaLqiY 95.8 5.5 1 350:350:205:2 1080:1080
arch_b KecvabaLqiY 243 6 1 350:350:205:2 1080:1080
arch_c KecvabaLqiY 268 5.5 1 350:350:212:2 1080:1080
arch_hand KecvabaLqiY 47.5 4 1 435:350:168:2 1080:868
arch_first KecvabaLqiY 0.3 3.5 1 350:350:150:2 1080:1080
arch_doira KecvabaLqiY 70.5 5 1 600:350:0:2 1080:630
city_night jqqoPoFKwco 6 3 1.6 v0.5 1080:1920
city_arch jqqoPoFKwco 78 3.5 1.5 v0.45 1080:1920
city_top jqqoPoFKwco 12 3 1.5 v0.5 1080:1920
museum dhyVgcwWspo 34 5 1.3 v0.5 1080:1920
andijon_b e1kZPW3dvq8 140 3 1.4 v0.5 1080:1920
maq_girl 6vN3bMv3Hxs 11.35 1.6 0.8 v0.75 1080:1920
maq_hand 6vN3bMv3Hxs 20.72 1.2 0.7 v0.45 1080:1920
maq_trio 6vN3bMv3Hxs 13.6 1.5 0.9 v0.5 1080:1920
maq_door 6vN3bMv3Hxs 23.75 2.98 0.29 v0.52 1080:1920
maq_spot 6vN3bMv3Hxs 26.6 1.8 0.8 v0.5 1080:1920
gala_dance 3DI5kkVyZ84 58.5 3 1 v0.5 1080:1920
gala_blue 3DI5kkVyZ84 59.8 3 1 v0.5 1080:1920
gala_clap 3DI5kkVyZ84 23.3 3 1 v0.5 1080:1920
gala_spin 3DI5kkVyZ84 69 3 1 v0.55 1080:1920
gala_hall 3DI5kkVyZ84 7 3 1 v0.6 1080:1920
gala_pink 3DI5kkVyZ84 80 2 1 v0.4 1080:1920
crowd_red Wc4EdJEuA_w 9.6 5 1 v0.5 1080:1920
crowd_blue 5Ozo9fy4ajM 0 5 1.2 v0.5 1080:1920
crowd_drone pz1IiMjS1Vs 8 4 2 v0.5 1080:1920
crowd_top pz1IiMjS1Vs 20.5 4.4 1.35 v0.5 1080:1920
mic gAw3LiODpZA 1.2 3.4 1 v0.72 1080:1920
mixer 0vU0Ae1FKAw 3 3.5 1 v0.6 1080:1920
vinyl iiaFNHYWU-0 6 5 1.4 v0.75 1080:1920
stylus SW6XtTFUcKY 2 3 1 v0.5 1080:1920
smoke 32d70oK4K9Y 1 6 1 v0.5 1080:1920
sign s3F3Ba3xckg 7 3.6 1 v0.7 1080:1920
money 40x9fa-Cf40 0.5 6.6 1.3 1215:1080:350:0 1080:960
yul_b mb3ZLPuxolM 167 4 1 540:960:680:120 1080:1920
yul_c mb3ZLPuxolM 131 3 1 540:960:660:120 1080:1920
yul_dance mb3ZLPuxolM 216.5 4 1 540:960:700:120 1080:1920
L
