#!/bin/bash
# usage: batch.sh ids.txt   (one youtube id per line)
D=/tmp/yulduz_work/dl
while read -r id; do
  [ -z "$id" ] && continue
  [ -s "$D/$id.mp4" ] && { echo "SKIP $id"; continue; }
  for try in 1 2 3; do
    if timeout 1500 node /tmp/yulduz_work/tools/snapyt.js "https://www.youtube.com/watch?v=$id" "$D/$id.mp4" > "$D/$id.log" 2>&1; then
      echo "OK $id $(grep PICK $D/$id.log)"; break
    else echo "FAIL $id try$try $(tail -1 $D/$id.log)"; sleep 5; fi
  done
done < "$1"
echo BATCHDONE
