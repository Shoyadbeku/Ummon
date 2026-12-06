#!/usr/bin/env bash
# Montaj uchun materiallarni ASSETS papkaga yuklab oladi (repo'ga qo'yilmaydi: hajmi katta).
# Foydalanish: ASSETS=/yo'l/assets bash build/fetch_assets.sh
set -euo pipefail
cd "$(dirname "$0")"
A="${ASSETS:?ASSETS papkasini ko'rsating}"; mkdir -p "$A"/{mixkit,commons,official,maps,geo}
UA='NewsVideoResearch/1.0'
# 1) Mixkit kliplari (eng yuqori mavjud sifat)
for id in $(python3 -c "import json;print(' '.join(json.load(open('used_assets.json'))['mixkit']))"); do
  [ -s "$A/mixkit/$id.mp4" ] && continue
  for r in 2160 1080 720; do
    if curl -sfI "https://assets.mixkit.co/videos/$id/$id-$r.mp4" >/dev/null; then curl -sf -o "$A/mixkit/$id.mp4" "https://assets.mixkit.co/videos/$id/$id-$r.mp4"; break; fi
  done
done
# 2) Wikimedia Commons fotolar (3840px thumb)
python3 - "$A" <<'PY'
import json,sys,urllib.request,os,time
A=sys.argv[1]
for m in json.load(open('commons_meta.json')):
    fn=os.path.join(A,'commons',os.path.basename(m['file']))
    if os.path.exists(fn): continue
    try:
        open(fn,'wb').write(urllib.request.urlopen(urllib.request.Request(m['thumb'] or m['url'],headers={'User-Agent':'NewsVideoResearch/1.0'}),timeout=90).read()); time.sleep(3)
    except Exception as e: print('Commons:',m['title'],e)
PY
# 3) Rasmiy YHXB post kadri (Telegram veb-ko'rinishidan)
python3 - "$A" <<'PY'
import re,sys,urllib.request
A=sys.argv[1]; h=urllib.request.urlopen('https://t.me/s/fvyhxb/7509').read().decode('utf8','ignore')
for p in re.split(r'data-post="',h)[1:]:
    if p.startswith('fvyhxb/7509"'):
        u=re.findall(r"url\('(https://cdn[^']+)'\)",p)[0]
        open(A+'/official/yhxb_7509_frame.jpg','wb').write(urllib.request.urlopen(u).read())
PY
# 4) Sentinel-2 cloudless 2016 (EOX, CC BY 4.0) mozaikalari va geoBoundaries
python3 tiles.py 38 22 96 56 6 "$A/maps/world_z6.jpg"
python3 tiles.py 54 34 82 47 7 "$A/maps/asia_z7.jpg"
python3 tiles.py 69.5 39.6 73.6 41.6 10 "$A/maps/fergana_z10.jpg"
python3 tiles.py 71.10 40.20 71.80 40.78 12 "$A/maps/oltiariq_z12.jpg"
for L in "UZB ADM0" "UZB ADM1" "UZB ADM2"; do set -- $L
  u=$(curl -s "https://www.geoboundaries.org/api/current/gbOpen/$1/$2/" | python3 -c "import json,sys;print(json.load(sys.stdin)['simplifiedGeometryGeoJSON'])")
  curl -sL "$u" -o "$A/geo/uzb_$2.geojson"; done
echo "Tayyor: $A"
