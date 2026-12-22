"""Satellite tiles (EOX Sentinel-2 cloudless 2016, CC BY 4.0) and elevation/bathymetry tiles (AWS Terrain Tiles)."""
import math, os, urllib.request, json, sys
from concurrent.futures import ThreadPoolExecutor
LAT, LON = -24.4867, -46.6742
os.makedirs("tiles", exist_ok=True)
def xy(lat, lon, z):
    n = 2**z
    return (lon+180)/360*n, (1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
def get(j):
    u, f = j
    if os.path.exists(f): return
    for t in range(3):
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "DocuMediaSearch/1.0"}), timeout=12).read()
            open(f, "wb").write(d); return
        except Exception as e: er = e
    print("fail", u, er)
jobs = []
for z in range(3, 15):
    # centre between Sao Paulo coast and the island for the wide levels, island only for the close ones
    cx, cy = xy(LAT, LON, z)
    rx, ry = 5, 3
    for x in range(int(cx)-rx, int(cx)+rx+1):
        for y in range(int(cy)-ry, int(cy)+ry+1):
            n = 2**z
            if 0 <= y < n: jobs.append((f"https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x%n}.jpg", f"tiles/s_{z}_{x}_{y}.jpg"))
for z in range(3, 15):
    cx, cy = xy(LAT, LON, z)
    for x in range(int(cx)-5, int(cx)+6):
        for y in range(int(cy)-3, int(cy)+4):
            if 0 <= y < 2**z: jobs.append((f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x%2**z}/{y}.png", f"tiles/t_{z}_{x}_{y}.png"))
z = 10
cx, cy = xy(LAT+0.15, LON-0.05, z)
for x in range(int(cx)-3, int(cx)+4):
    for y in range(int(cy)-2, int(cy)+3):
        jobs.append((f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png", f"tiles/t_{z}_{x}_{y}.png"))
with ThreadPoolExecutor(16) as x: list(x.map(get, jobs))
print(len(jobs), len(os.listdir("tiles")))
