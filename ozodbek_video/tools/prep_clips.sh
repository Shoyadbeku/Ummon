#!/bin/bash
# Manba videolardan kerakli bo'laklarni kesish. bash prep_clips.sh <manbalar papkasi> <chiqish papkasi>
# nom  id  boshlanish  davomiylik(chiqishda)  tezlik  crop(w:h:x:y yoki v<markaz 0..1>)  chiqish o'lchami
S=$1; O=$2; mkdir -p "$O"
one(){ n=$1 id=$2 ss=$3 d=$4 sp=$5 c=$6 sz=$7
 case $c in v*) c="ih*9/16:ih:(iw-ih*9/16)*${c#v}:0";; f) c="iw:ih:0:0";; esac
 [[ $n = arch* || $n = oz_0* || $n = oz_solo || $n = oz_suit || $n = oz_1993 ]] && X="hqdn3d=3:3:7:7," || X=""
 [[ $n = maq_door || $n = maq_hand ]] && F="minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc" || F=fps=30   # sekinlashtirilgan lavha silliq bo'lsin
 ffmpeg -v error -y -threads 1 -ss $ss -i "$S/$id.mp4" -an -vf "${X}crop=$c,scale=$sz:flags=lanczos,unsharp=5:5:0.6,setpts=(PTS-STARTPTS)/$sp,$F" -t $d -c:v libx264 -preset fast -crf 20 -g 15 -pix_fmt yuv420p -movflags +faststart "$O/$n.mp4" && echo "$n ok"; }
export -f one; export S O
xargs -P4 -L1 bash -c 'one "$@"' _ <<'L'
arch_hand KecvabaLqiY 47.5 4 1 435:350:168:2 1080:868
city_night jqqoPoFKwco 6 3 1.6 v0.5 1080:1920
city_arch jqqoPoFKwco 78 3.5 1.5 v0.45 1080:1920
city_top jqqoPoFKwco 12 3 1.5 v0.5 1080:1920
andijon_b e1kZPW3dvq8 140 3 1.4 v0.5 1080:1920
maq_girl 6vN3bMv3Hxs 11.35 1.6 0.8 v0.75 1080:1920
maq_hand 6vN3bMv3Hxs 20.72 1.0 0.42 v0.45 1080:1920
maq_trio 6vN3bMv3Hxs 13.6 1.5 0.9 v0.5 1080:1920
maq_door 6vN3bMv3Hxs 23.75 2.98 0.29 v0.52 1080:1920
gala_dance 3DI5kkVyZ84 58.5 3 1 v0.5 1080:1920
gala_blue 3DI5kkVyZ84 59.8 3 1 v0.5 1080:1920
gala_clap 3DI5kkVyZ84 23.3 3 1 v0.5 1080:1920
gala_spin 3DI5kkVyZ84 69 3 1 v0.55 1080:1920
crowd_red Wc4EdJEuA_w 9.6 5 1 v0.5 1080:1920
crowd_drone pz1IiMjS1Vs 8 4 2 v0.5 1080:1920
mic gAw3LiODpZA 1.2 3.4 1 v0.72 1080:1920
mixer 0vU0Ae1FKAw 3 3.5 1 v0.6 1080:1920
vinyl iiaFNHYWU-0 6 5 1.4 v0.75 1080:1920
smoke 32d70oK4K9Y 1 6 1 v0.5 1080:1920
money 40x9fa-Cf40 0.5 6.6 1.3 v0.5 1080:1920
oz_sing g_uas0mKRLI 44.0 2.45 1 ih*9/16:ih:(iw-ih*9/16)*(0.40+0.068*t):0 1080:1920
oz_shush g_uas0mKRLI 86.6 1.4 1 v0.38 1080:1920
oz_talk 1DtcWI4CDUk 135.4 2.0 1 v0.41 1080:1920
oz_studio 6LpHDhhklhw 216.4 2.0 1 1080:1080:390:0 1080:1080
oz_stage u7NMgQ4cW0Y 10.3 1.5 1.5 v0.5 1080:1920
oz_mehr u7NMgQ4cW0Y 195.0 1.3 0.9 v0.5 1080:1920
oz_1993 NrvMPneqY-o 3.0 2.1 1 960:778:560:0 960:778
oz_06a 5wybVVfVJgQ 5917.2 3.6 1 320:350:80:4 640:700
oz_06b 5wybVVfVJgQ 160.1 3.6 1 320:350:90:4 640:700
oz_08 HiKSLdus6yk 1680.1 3.6 1 320:350:50:4 640:700
oz_solo 5wybVVfVJgQ 575.1 2.4 1 435:350:22:4 1080:868
oz_intv 1DtcWI4CDUk 327.0 1.9 1 v0.37 1080:1920
oz_hall Gp4tsUViTRU 53.35 1.9 0.95 v0.3 1080:1920
oz_dep 6LpHDhhklhw 351.0 3.7 1 640:640:640:130 1080:1080
oz_big u7NMgQ4cW0Y 434.2 4.4 1 1215:1080:400:0 1080:960
oz_orch u7NMgQ4cW0Y 168.1 1.5 1.2 v0.52 1080:1920
oz_suit 5wybVVfVJgQ 163.6 4.0 1 350:350:70:4 1080:1080
oz_vazir 1DtcWI4CDUk 112.0 1.7 1 v0.39 1080:1920
yu_face EQx6hniiI8s 130.2 2.6 1 v0.2 1080:1920
yu_duet EQx6hniiI8s 169.0 1.4 1 1300:1080:60:0 1080:898
yu_bg EQx6hniiI8s 41.0 3.9 1 v0.48 1080:1920
oz_ask u7NMgQ4cW0Y 515.8 5.2 1 640:640:600:60 1080:1080
L
