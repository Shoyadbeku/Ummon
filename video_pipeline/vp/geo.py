"""Davlat chegaralari (Natural Earth) va Web Mercator proyeksiyasi.

Dunyo koordinatalari: Web Mercator, butun dunyo 0..256 birlik (0-zoom tile o'lchami).
"""
import json
import math
import os
import urllib.request

import numpy as np

NE_URLS = [
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson",
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
]
MAX_LAT = 85.05112878


def lonlat_to_world(lon, lat):
    lon = np.asarray(lon, dtype=np.float64)
    lat = np.clip(np.asarray(lat, dtype=np.float64), -MAX_LAT, MAX_LAT)
    x = (lon + 180.0) / 360.0 * 256.0
    r = np.radians(lat)
    y = (1.0 - np.log(np.tan(r) + 1.0 / np.cos(r)) / math.pi) / 2.0 * 256.0
    return x, y


def _ring_area(ring):
    x, y = ring[:, 0], ring[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


def _norm(s):
    return "".join(ch for ch in s.lower() if ch.isalnum())


class Country:
    def __init__(self, name, polygons):
        # polygons: list of list-of-rings (Nx2 world coords); ring 0 = tashqi chegara
        self.name = name
        self.polygons = polygons
        self.bboxes = []
        for poly in polygons:
            ext = poly[0]
            self.bboxes.append((ext[:, 0].min(), ext[:, 1].min(), ext[:, 0].max(), ext[:, 1].max()))
        self.bbox = (
            min(b[0] for b in self.bboxes), min(b[1] for b in self.bboxes),
            max(b[2] for b in self.bboxes), max(b[3] for b in self.bboxes),
        )
        self.main_idx = self._main_cluster()
        mb = [self.bboxes[i] for i in self.main_idx]
        self.main_bbox = (min(b[0] for b in mb), min(b[1] for b in mb),
                          max(b[2] for b in mb), max(b[3] for b in mb))

    def _main_cluster(self):
        """Asosiy hudud: eng katta poligon va unga yaqin orollar (Alyaska, Gviana kabi uzoq qismlarsiz)."""
        areas = [_ring_area(p[0]) for p in self.polygons]
        big = int(np.argmax(areas))
        bx0, by0, bx1, by1 = self.bboxes[big]
        pad = 0.08 * max(bx1 - bx0, by1 - by0)
        out = []
        for i, (x0, y0, x1, y1) in enumerate(self.bboxes):
            if areas[i] < areas[big] * 0.01 and i != big:
                continue  # mayda orollar kamera ramkasiga ta'sir qilmasin (bo'yaladi baribir)
            if x1 >= bx0 - pad and x0 <= bx1 + pad and y1 >= by0 - pad and y0 <= by1 + pad:
                out.append(i)
        return out or [big]


class CountryDB:
    def __init__(self, cache_dir):
        self.path = os.path.join(cache_dir, "ne_10m_admin_0_countries.geojson")
        if not os.path.exists(self.path):
            os.makedirs(cache_dir, exist_ok=True)
            last = None
            for url in NE_URLS:
                try:
                    print(f"[geo] Chegaralar yuklanmoqda: {url}")
                    urllib.request.urlretrieve(url, self.path + ".tmp")
                    os.replace(self.path + ".tmp", self.path)
                    break
                except Exception as e:  # noqa: BLE001
                    last = e
            else:
                raise RuntimeError(f"Natural Earth chegaralarini yuklab bo'lmadi: {last}")
        with open(self.path, encoding="utf-8") as f:
            self.features = json.load(f)["features"]
        self._cache = {}

    def find(self, key):
        """ISO3 kod (USA, GBR, FRA...) yoki inglizcha nom bo'yicha."""
        if key in self._cache:
            return self._cache[key]
        k = key.strip()
        hit = None
        for f in self.features:
            p = f["properties"]
            if k.upper() in (p.get("ADM0_A3"), p.get("ISO_A3"), p.get("ADM0_ISO"), p.get("ISO_A2")):
                hit = f
                break
        if hit is None:
            nk = _norm(k)
            for f in self.features:
                p = f["properties"]
                names = [p.get(n) or "" for n in ("NAME", "NAME_LONG", "NAME_EN", "NAME_SORT", "NAME_ALT", "NAME_CIAWF")]
                if any(_norm(n) == nk for n in names if n):
                    hit = f
                    break
        if hit is None:
            raise KeyError(f"Davlat topilmadi: {key!r}. script.json da 'iso' maydoniga ISO3 kod yozing (masalan USA, GBR, UZB).")
        g = hit["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out = []
        for poly in polys:
            rings = []
            for ring in poly:
                a = np.asarray(ring, dtype=np.float64)
                x, y = lonlat_to_world(a[:, 0], a[:, 1])
                rings.append(np.stack([x, y], axis=1))
            out.append(rings)
        c = Country(hit["properties"]["NAME"], out)
        self._cache[key] = c
        return c
