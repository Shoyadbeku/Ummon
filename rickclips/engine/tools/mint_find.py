#!/usr/bin/env python3
"""Search and download mint.gg CC0 models (realistic style by default).

  python3 tools/mint_find.py tank                 # list realistic models matching "tank"
  python3 tools/mint_find.py oak tree --cat trees # filter by category
  python3 tools/mint_find.py --get alder-tree military-cargo-truck   # download to web/models/<slug>.glb
  add --style any to include stylized / low-poly ones (fallback only)

The catalog (catalog.json from github.com/mintdotgg/free-3d-models) is cached in tools/.mint_catalog.json.
Downloads use curl (mint's CDN answers 403 to Python urllib).
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '.mint_catalog.json')
MODELS = os.path.join(HERE, '..', 'web', 'models')
URL = 'https://raw.githubusercontent.com/mintdotgg/free-3d-models/main/catalog.json'


def catalog():
    if not os.path.exists(CACHE):
        subprocess.run(['curl', '-sSL', '-o', CACHE, URL], check=True)
    return json.load(open(CACHE))


def main(a):
    style, cat, get = 'realistic', None, False
    if '--style' in a:
        i = a.index('--style'); style = a[i + 1]; del a[i:i + 2]
    if '--cat' in a:
        i = a.index('--cat'); cat = a[i + 1]; del a[i:i + 2]
    if '--get' in a:
        a.remove('--get'); get = True
    d = catalog()
    by = {x['slug']: x for x in d}
    if get:
        os.makedirs(MODELS, exist_ok=True)
        for s in a:
            x = by.get(s)
            if not x:
                print('not found:', s); continue
            out = os.path.join(MODELS, s + '.glb')
            subprocess.run(['curl', '-sSL', '-o', out, x['glbUrl']], check=True)
            print(f"{s}: {os.path.getsize(out) // 1024} KB, style {x.get('style')}")
            lst = os.path.join(MODELS, 'list.txt')
            names = set(open(lst).read().split()) if os.path.exists(lst) else set()
            names.add(s); open(lst, 'w').write('\n'.join(sorted(names)) + '\n')
        return
    words = [w.lower() for w in a]
    hits = [x for x in d
            if (style == 'any' or x.get('style') == style)
            and (not cat or x.get('category') == cat)
            and all(w in (x['slug'] + ' ' + x.get('name', '')).lower() for w in words)]
    for x in hits[:80]:
        print(f"{x['slug']:45s} {x.get('category',''):16s} {x.get('style',''):10s} {x.get('glbBytes',0)//1024:6d} KB")
    print(len(hits), 'match(es)')


if __name__ == '__main__':
    main(sys.argv[1:])
