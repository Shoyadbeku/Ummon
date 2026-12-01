#!/bin/bash
cd /tmp/claude-0/-home-user-Ummon/fc6641a9-f891-5299-8e47-ba29467acef3/scratchpad
while IFS=$'\t' read -r name id ch title; do
  [ -s clips/$name.mp4 ] && continue
  for try in 1 2 3; do
    echo "### $name $id try $try"
    timeout 600 node tools/snap_dl.js "https://www.youtube.com/watch?v=$id" clips/$name.mp4 2>&1 | grep -E "OPT|PICK|SAVED|ERR|NOLINKS"
    [ -s clips/$name.mp4 ] && break; sleep 10
  done
done < clips/list.tsv
echo BATCH_DONE
