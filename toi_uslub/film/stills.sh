# bash stills.sh NOM ulush  -> har kadrdan bitta rasm, varaqlar
cd "$(dirname "$0")"; N=$1; U=${2:-0.6}; rm -rf st_$N; mkdir st_$N
python3 - $U > /tmp/.sl <<'P'
import re,sys
u=float(sys.argv[1]);t=[float(x) for x in re.findall(r"^Z\(([\d.]+)",open('web/story.js').read(),re.M)]+[342]
print(*[int((a+(b-a)*u)*25) for a,b in zip(t,t[1:])])
P
A=($(cat /tmp/.sl)); n=${#A[@]}; for k in 0 1 2; do l=""; for((i=k;i<n;i+=3));do l+="${A[i]},";done; HASH="#s0.4" node render.mjs st_$N "${l%,}" 1 0.9 2>&1 | grep -v GPU & done; wait
i=0; ls st_$N/f*.jpg | awk '{printf "file %c%s%c\n",39,$0,39}' > st_$N.txt
ffmpeg -v error -y -pattern_type glob -i "st_$N/f*.jpg" -vf "scale=480:-1,tile=4x5:padding=4" st_$N/sheet%d.jpg; ls st_$N | wc -l
