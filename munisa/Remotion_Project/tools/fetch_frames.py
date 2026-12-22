"""Download the public YouTube frames listed in sources.json. Usage: python3 tools/fetch_frames.py <research_dir>
Photos (research_dir/ph) are listed with their URLs in Authentic_Media_Sources.csv."""
import json, pathlib, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
out = pathlib.Path(sys.argv[1]) / 'fr'; out.mkdir(parents=True, exist_ok=True)
ids = [v[0] for v in json.load(open(pathlib.Path(__file__).with_name('sources.json'))).values()]
def get(a):
    i, n = a
    for r in (n, n.replace('maxres', 'hq')):
        try:
            d = urllib.request.urlopen(f'https://i.ytimg.com/vi/{i}/{r}.jpg', timeout=12).read()
            if len(d) > 3000: (out / f'{i}_{n[-1]}.jpg').write_bytes(d); return
        except Exception: pass
    print('missing', i, n)
with ThreadPoolExecutor(8) as e: list(e.map(get, [(i, n) for i in ids for n in ('maxresdefault', 'maxres1', 'maxres2', 'maxres3')]))
