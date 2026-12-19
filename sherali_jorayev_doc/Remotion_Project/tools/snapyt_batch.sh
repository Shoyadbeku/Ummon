#!/bin/bash
cd "$(dirname "$0")"
while read id h; do
  [ -z "$id" ] && continue
  out=../dl/$id.mp4
  [ -s "$out" ] && continue
  for try in 1; do
    echo "== $id try $try"
    timeout 1500 node dl.js "https://www.youtube.com/watch?v=$id" "$out" "$h" 2>>err.log && break
    sleep 5
  done
done < list.txt
echo ALLDONE
