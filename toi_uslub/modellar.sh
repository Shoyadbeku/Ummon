#!/bin/bash
# models.txt dagi mint.gg (CC0) modellarni web/m/ ga yuklaydi
cd "$(dirname "$0")"; mkdir -p web/m; [ -f .catalog.json ] || curl -sSL -o .catalog.json https://raw.githubusercontent.com/mintdotgg/free-3d-models/main/catalog.json
python3 -c "
import json;w=open('models.txt').read().split()
for x in json.load(open('.catalog.json')):
    if x['slug'] in w: print(x['slug'],x['glbUrl'])" | xargs -P8 -n2 sh -c 'curl -sSL -o web/m/$0.glb "$1"'
