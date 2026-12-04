#!/bin/bash
D=$(cd "$(dirname "$0")" && pwd); J=$D/cj.txt
curl -s -c $J -b $J -A "Mozilla/5.0" -m 30 https://www.snapyt.app/ -o $D/h.html
N=$(curl -s -c $J -b $J -A "Mozilla/5.0" -m 30 -H "Origin: https://www.snapyt.app" --data "action=vd_fresh_nonce" https://www.snapyt.app/wp-admin/admin-ajax.php | python3 -c "import json,sys;print(json.load(sys.stdin)['data']['nonce'])")
R=$(curl -s -c $J -b $J -A "Mozilla/5.0" -m 120 -H "Referer: https://www.snapyt.app/" -H "Origin: https://www.snapyt.app" \
  --data-urlencode "action=process_video_url" --data-urlencode "security=$N" --data-urlencode "video_url=$1" https://www.snapyt.app/wp-admin/admin-ajax.php)
echo "$R"
