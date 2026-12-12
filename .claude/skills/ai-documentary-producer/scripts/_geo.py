"""TopoJSON (world-atlas) o'quvchi va kamera hisoblash — Remotion'dagi xarita/geo.ts bilan bir xil mantiq."""
from __future__ import annotations

import json
import math
import re
from functools import lru_cache

from _umumiy import REMOTION_DIR

ATLAS = REMOTION_DIR / "public" / "xarita" / "countries-50m.json"
LUGAT = REMOTION_DIR / "src" / "xarita" / "davlatlar.json"


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[ʻ‘’ʼ`']", "'", s.lower())).strip()


@lru_cache(maxsize=1)
def lugat() -> dict[str, str]:
    return json.loads(LUGAT.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _topo() -> dict:
    if not ATLAS.exists():
        raise FileNotFoundError(f"{ATLAS} yo'q. Avval: python3 scripts/xarita-tayyorlash.py")
    return json.loads(ATLAS.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _arclar() -> list[list[tuple[float, float]]]:
    t = _topo()
    sx, sy = t["transform"]["scale"]
    tx, ty = t["transform"]["translate"]
    natija = []
    for arc in t["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        natija.append(pts)
    return natija


def _halqa(ids: list[int]) -> list[tuple[float, float]]:
    arcs = _arclar()
    pts: list[tuple[float, float]] = []
    for i in ids:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        pts.extend(a if not pts else a[1:])
    return pts


def atlas_nomi(nom: str) -> str:
    return lugat().get(_norm(nom), nom)


def davlat_polygonlari(nom: str) -> list[list[tuple[float, float]]] | None:
    """Davlatning tashqi halqalarini (lon, lat) ro'yxati sifatida qaytaradi."""
    an = _norm(atlas_nomi(nom))
    for g in _topo()["objects"]["countries"]["geometries"]:
        if _norm(g.get("properties", {}).get("name", "")) == an or str(g.get("id")) == nom:
            if g["type"] == "Polygon":
                return [_halqa(g["arcs"][0])]
            if g["type"] == "MultiPolygon":
                return [_halqa(p[0]) for p in g["arcs"]]
    return None


def davlat_bormi(nom: str) -> bool:
    return davlat_polygonlari(nom) is not None


def mercator(lon: float, lat: float) -> tuple[float, float]:
    lat = max(-85.05, min(85.05, lat))
    r = math.radians(lat)
    return (lon + 180) / 360, (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2


def zoom_eni(w: float, eni: int) -> float:
    return math.log2(eni / w / (512 * (eni / 1920)))


def kamera_davlatlar(nomlar: list[str], eni: int = 1920, boyi: int = 1080, toldirish: float = 0.6) -> dict | None:
    x1 = y1 = math.inf
    x2 = y2 = -math.inf
    topildi = False
    for nom in nomlar:
        pol = davlat_polygonlari(nom)
        if not pol:
            continue
        topildi = True
        qutilar = []
        for p in pol:
            lons = [q[0] for q in p]
            lats = [q[1] for q in p]
            lo1, lo2 = min(lons), max(lons)
            if lo2 - lo1 > 180:  # antimeridian
                lons = [lo + 360 if lo < 0 else lo for lo in lons]
                lo1, lo2 = min(lons), max(lons)
            qutilar.append((lo1, min(lats), lo2, max(lats), (lo2 - lo1) * (max(lats) - min(lats))))
        eng = max(q[4] for q in qutilar)
        for lo1, la1, lo2, la2, s in qutilar:
            if s < eng * 0.15:
                continue
            ax, ay = mercator(lo1, la2)
            bx, by = mercator(lo2, la1)
            x1, y1, x2, y2 = min(x1, ax), min(y1, ay), max(x2, bx), max(y2, by)
    if not topildi:
        return None
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    w = max((x2 - x1) / toldirish, (y2 - y1) / toldirish * eni / boyi, 1e-4)
    zoom = min(9.0, max(1.2, zoom_eni(w, eni)))
    lon = cx * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * cy))))
    return {"markaz": [round(lon - 360 if lon > 180 else lon, 4), round(lat, 4)], "zoom": round(zoom, 3)}


def kamera_nuqtalar(nuqtalar: list[tuple[float, float]], eni: int = 1920, boyi: int = 1080, toldirish: float = 0.55) -> dict:
    xs, ys = zip(*[mercator(lo, la) for lo, la in nuqtalar])
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    w = max((max(xs) - min(xs)) / toldirish, (max(ys) - min(ys)) / toldirish * eni / boyi, 0.004)
    lon = cx * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * cy))))
    return {"markaz": [round(lon, 4), round(lat, 4)], "zoom": round(min(9.0, max(1.2, zoom_eni(w, eni))), 3)}
