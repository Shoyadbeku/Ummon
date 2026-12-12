#!/usr/bin/env python3
"""xarita-tayyorlash.py — xarita sahnalari uchun bepul ma'lumotlarni yuklab, Remotion'ga tayyorlaydi.

Manbalar (ikkalasi ham bepul):
  * Davlat chegaralari: Natural Earth (public domain) asosidagi `world-atlas` TopoJSON (jsDelivr CDN).
  * Sun'iy yo'ldosh fon: NASA GIBS "Blue Marble Shaded Relief + Bathymetry" plitkalari
    (Web Mercator, 0–8 darajalar). NASA tasvirlari public domain.

Plitkalar strategiyasi:
  * 0–4 darajalar butun dunyo uchun (≈340 plitka, ~4 MB) — har doim mavjud asosiy qatlam;
  * 5–8 darajalar faqat storyboard'dagi xarita sahnalari atrofi uchun (--storyboard berilsa),
    yoki --hudud lon1,lat1,lon2,lat2 bilan qo'lda.

Natija: remotion/public/xarita/{countries-50m.json, plitkalar/{z}/{x}/{y}.jpg, plitkalar.json}

Ishlatish:
  python3 xarita-tayyorlash.py                       # faqat asosiy qatlam
  python3 xarita-tayyorlash.py --storyboard loyiha/storyboard.json
  python3 xarita-tayyorlash.py --hudud 55,35,75,46 --maks-daraja 7
"""
from __future__ import annotations

import argparse
import math
import os
import ssl
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _umumiy import REMOTION_DIR, json_oqi, json_yoz

GIBS = ("https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/"
        "default/2004-08-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg")
ATLAS = "https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-50m.json"
ATLAS_110 = "https://cdn.jsdelivr.net/npm/world-atlas@2.0.2/countries-110m.json"
CHIQ = REMOTION_DIR / "public" / "xarita"


def _ctx() -> ssl.SSLContext:
    # Korporativ/proksi muhitlarda SSL_CERT_FILE yoki REQUESTS_CA_BUNDLE hurmat qilinadi
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    return ssl.create_default_context(cafile=ca) if ca and Path(ca).exists() else ssl.create_default_context()


def yukla(url: str, yol: Path, urinish: int = 4) -> bool:
    if yol.exists() and yol.stat().st_size > 0:
        return True
    yol.parent.mkdir(parents=True, exist_ok=True)
    for i in range(urinish):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ai-documentary-producer/1.0"})
            with urllib.request.urlopen(req, timeout=30, context=_ctx()) as r:
                data = r.read()
            yol.write_bytes(data)
            return True
        except Exception as e:  # noqa: BLE001
            if i == urinish - 1:
                print(f"  ! yuklanmadi: {url} ({e})")
            time.sleep(1.5 * (i + 1))
    return False


def lonlat_plitka(lon: float, lat: float, z: int) -> tuple[int, int]:
    lat = max(-85.05, min(85.05, lat))
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n)
    return min(n - 1, max(0, x)), min(n - 1, max(0, y))


def hudud_plitkalari(lon1, lat1, lon2, lat2, z) -> list[tuple[int, int, int]]:
    x1, y1 = lonlat_plitka(min(lon1, lon2), max(lat1, lat2), z)
    x2, y2 = lonlat_plitka(max(lon1, lon2), min(lat1, lat2), z)
    return [(z, x, y) for x in range(x1, x2 + 1) for y in range(y1, y2 + 1)]


def storyboard_hududlari(sb: dict, eni: int, boyi: int) -> list[tuple[float, float, float, float, float]]:
    """Har bir xarita sahnasi kamerasi uchun ko'rinadigan hudud va zoomni qaytaradi."""
    natija = []
    for s in sb.get("sahnalar", []):
        x = s.get("xarita")
        if not x:
            continue
        for kam in (x.get("kamera"), x.get("oldingi")):
            if not kam or "markaz" not in kam:
                continue
            lon, lat = kam["markaz"]
            z = float(kam.get("zoom", 4))
            # Ko'rinadigan hudud: dunyo eni = 512*2^z * (eni/1920) px
            dunyo = 512 * 2 ** z * eni / 1920
            yarim_lon = 360 * (eni / 2) / dunyo * 1.6  # zaxira bilan
            yarim_lat = yarim_lon * boyi / eni * 1.3
            natija.append((lon - yarim_lon, lat - yarim_lat, lon + yarim_lon, lat + yarim_lat, z))
    return natija


def main() -> None:
    p = argparse.ArgumentParser(description="Xarita ma'lumotlarini tayyorlash")
    p.add_argument("--storyboard", type=Path)
    p.add_argument("--hudud", help="lon1,lat1,lon2,lat2")
    p.add_argument("--maks-daraja", type=int, default=7, help="eng yuqori plitka darajasi (≤8)")
    p.add_argument("--oqimlar", type=int, default=8)
    a = p.parse_args()

    CHIQ.mkdir(parents=True, exist_ok=True)
    print("[1/3] Davlat chegaralari (world-atlas, Natural Earth)...")
    yukla(ATLAS, CHIQ / "countries-50m.json")
    yukla(ATLAS_110, CHIQ / "countries-110m.json")

    kerak: set[tuple[int, int, int]] = set()
    for z in range(0, 5):
        for x in range(2 ** z):
            for y in range(2 ** z):
                kerak.add((z, x, y))
    maks = min(8, a.maks_daraja)
    if a.hudud:
        lon1, lat1, lon2, lat2 = map(float, a.hudud.split(","))
        for z in range(5, maks + 1):
            kerak.update(hudud_plitkalari(lon1, lat1, lon2, lat2, z))
    if a.storyboard:
        sb = json_oqi(a.storyboard)
        eni, boyi = sb["meta"].get("eni", 1920), sb["meta"].get("boyi", 1080)
        for lon1, lat1, lon2, lat2, zk in storyboard_hududlari(sb, eni, boyi):
            # kamera zoomi + 1 darajagacha (o'tkir ko'rinish uchun)
            yuqori = min(maks, int(math.ceil(zk + math.log2(eni / 1920 * 2))) + 1)
            for z in range(5, yuqori + 1):
                kerak.update(hudud_plitkalari(lon1, lat1, lon2, lat2, z))

    print(f"[2/3] Sun'iy yo'ldosh plitkalari: {len(kerak)} ta (NASA GIBS)...")
    royxat = sorted(kerak)

    def bitta(t):
        z, x, y = t
        return t, yukla(GIBS.format(z=z, x=x, y=y), CHIQ / "plitkalar" / str(z) / str(x) / f"{y}.jpg")

    ok = []
    with ThreadPoolExecutor(a.oqimlar) as ex:
        for i, (t, b) in enumerate(ex.map(bitta, royxat), 1):
            if b:
                ok.append(t)
            if i % 100 == 0:
                print(f"  {i}/{len(royxat)}")
    # diskdagi barcha mavjud plitkalar (oldingi yuklashlar ham)
    mavjud = []
    for f in (CHIQ / "plitkalar").glob("*/*/*.jpg"):
        z, x = f.parent.parent.name, f.parent.name
        mavjud.append(f"{z}/{x}/{f.stem}")
    mavjud.sort()
    maks_z = max(int(m.split("/")[0]) for m in mavjud) if mavjud else 0
    json_yoz(CHIQ / "plitkalar.json", {"maksDaraja": maks_z, "mavjud": mavjud,
                                         "manba": "NASA GIBS BlueMarble_ShadedRelief_Bathymetry (public domain)"})
    print(f"[3/3] Tayyor: {len(mavjud)} ta plitka, maks daraja {maks_z}. {CHIQ}")


if __name__ == "__main__":
    main()
