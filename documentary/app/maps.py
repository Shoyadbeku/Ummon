"""Animated satellite map engine (Web Mercator), rendered frame by frame on the CPU.

Background imagery: Sentinel-2 cloudless 2016 by EOX IT Services GmbH (CC BY 4.0,
contains modified Copernicus Sentinel data 2016), with NASA GIBS Blue Marble (public
domain) as fallback. Borders: Natural Earth (public domain).
"""

import concurrent.futures as cf
import functools
import json
import math
import os
import threading

import cv2
import numpy as np

from . import graphics as gx
from .common import CACHE_DIR, DATA_DIR, http_get

TILE = 256
PROVIDERS = [
    {"name": "eox-s2cloudless-2016", "max_z": 13,
     "url": "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg",
     "credit": "Sentinel-2 cloudless 2016 by EOX IT Services GmbH (CC BY 4.0; contains modified Copernicus Sentinel data 2016)"},
    {"name": "nasa-gibs-bluemarble", "max_z": 8,
     "url": "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpeg",
     "credit": "NASA Blue Marble via NASA GIBS (public domain)"},
]
OCEAN = (60, 38, 18)
MAX_Z = 12


def lonlat_to_xy(lon, lat):
    lat = max(-85.0, min(85.0, lat))
    x = (lon + 180.0) / 360.0
    s = math.sin(math.radians(lat))
    y = 0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)
    return x, y


def _project_ring(ring):
    a = np.asarray(ring, np.float64)
    lat = np.clip(a[:, 1], -85, 85)
    x = (a[:, 0] + 180.0) / 360.0
    s = np.sin(np.radians(lat))
    y = 0.5 - np.log((1 + s) / (1 - s)) / (4 * np.pi)
    return np.stack([x, y], 1)


@functools.lru_cache(None)
def countries():
    """{qid: {"iso3", "name", "polys": [[outer, holes...]], "bbox", "label"}} in mercator 0..1."""
    with open(os.path.join(DATA_DIR, "countries.geojson")) as fh:
        gj = json.load(fh)
    out = {}
    for f in gj["features"]:
        p = f["properties"]
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        proj = [[_project_ring(r) for r in poly] for poly in polys]
        areas = [abs(_area(pp[0])) for pp in proj]
        main = int(np.argmax(areas))
        # Bounding box: main polygon plus polygons that are reasonably large and near it.
        mx0, my0 = proj[main][0].min(0)
        mx1, my1 = proj[main][0].max(0)
        bb = [mx0, my0, mx1, my1]
        for pp, ar in zip(proj, areas):
            if ar > areas[main] * 0.15:
                x0, y0 = pp[0].min(0)
                x1, y1 = pp[0].max(0)
                if max(x0 - mx1, mx0 - x1, y0 - my1, my0 - y1) < (mx1 - mx0) * 1.2:
                    bb = [min(bb[0], x0), min(bb[1], y0), max(bb[2], x1), max(bb[3], y1)]
        cx, cy = _centroid(proj[main][0])
        rec = {"iso3": p["iso3"], "name": p["name"], "qid": p["qid"], "polys": proj,
               "bboxes": [(*pp[0].min(0), *pp[0].max(0)) for pp in proj],
               "bbox": bb, "label": (cx, cy), "area": sum(areas)}
        key = p["qid"] or p["iso3"]
        out[key] = rec
    return out


def _area(r):
    x, y = r[:, 0], r[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def _centroid(r):
    x, y = r[:, 0], r[:, 1]
    cross = x * np.roll(y, -1) - np.roll(x, -1) * y
    a = cross.sum() / 2
    if abs(a) < 1e-12:
        return float(x.mean()), float(y.mean())
    return float(((x + np.roll(x, -1)) * cross).sum() / (6 * a)), float(((y + np.roll(y, -1)) * cross).sum() / (6 * a))


# ------------------------------------------------------------------ tiles

class TileStore:
    def __init__(self):
        self.mem = {}
        self.lock = threading.Lock()
        self.provider_ok = {}
        self.used = set()

    def _path(self, prov, z, x, y):
        return os.path.join(CACHE_DIR, "tiles", prov["name"], str(z), str(x), f"{y}.jpg")

    def _fetch(self, z, x, y):
        for prov in PROVIDERS:
            if z > prov["max_z"] or self.provider_ok.get(prov["name"]) is False:
                continue
            path = self._path(prov, z, x, y)
            if not os.path.exists(path):
                r = http_get(prov["url"].format(z=z, x=x, y=y), host_delay=0.02, timeout=20, retries=3)
                if r is None or r.status_code != 200 or len(r.content) < 200:
                    if r is not None and r.status_code in (401, 403):
                        self.provider_ok[prov["name"]] = False
                    continue
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path + ".part", "wb") as fh:
                    fh.write(r.content)
                os.replace(path + ".part", path)
            img = cv2.imread(path, cv2.IMREAD_COLOR)
            if img is not None:
                self.used.add(prov["credit"])
                return img if img.shape[:2] == (TILE, TILE) else cv2.resize(img, (TILE, TILE))
        return None

    def get(self, z, x, y):
        n = 1 << z
        x %= n
        if y < 0 or y >= n:
            return None
        key = (z, x, y)
        with self.lock:
            if key in self.mem:
                return self.mem[key]
        img = self._fetch(z, x, y)
        if img is None and z > 0:  # upsample from the parent tile
            parent = self.get(z - 1, x // 2, y // 2)
            if parent is not None:
                qx, qy = (x % 2) * 128, (y % 2) * 128
                img = cv2.resize(parent[qy:qy + 128, qx:qx + 128], (TILE, TILE), interpolation=cv2.INTER_CUBIC)
        with self.lock:
            if len(self.mem) > 3000:
                self.mem.clear()
            self.mem[key] = img
        return img

    def prefetch(self, keys, workers=8):
        keys = [k for k in set(keys) if k not in self.mem]
        with cf.ThreadPoolExecutor(workers) as ex:
            list(ex.map(lambda k: self.get(*k), keys))


TILES = TileStore()


def tile_level(z):
    return int(max(0, min(MAX_Z, math.ceil(z - 0.25))))


def view_tiles(cam, W, H):
    cx, cy, z = cam
    zt = tile_level(z)
    scale = 2 ** (z - zt)
    n = 1 << zt
    px, py = cx * TILE * n, cy * TILE * n
    hw, hh = W / 2 / scale + 2, H / 2 / scale + 2
    tx0, tx1 = int(math.floor((px - hw) / TILE)), int(math.floor((px + hw) / TILE))
    ty0, ty1 = int(math.floor((py - hh) / TILE)), int(math.floor((py + hh) / TILE))
    return zt, scale, px, py, tx0, tx1, ty0, ty1


def base_layer(cam, W, H):
    zt, scale, px, py, tx0, tx1, ty0, ty1 = view_tiles(cam, W, H)
    n = 1 << zt
    mosaic = np.empty(((ty1 - ty0 + 1) * TILE, (tx1 - tx0 + 1) * TILE, 3), np.uint8)
    mosaic[:] = OCEAN
    for ty in range(ty0, ty1 + 1):
        if ty < 0 or ty >= n:
            continue
        for tx in range(tx0, tx1 + 1):
            t = TILES.get(zt, tx, ty)
            if t is not None:
                mosaic[(ty - ty0) * TILE:(ty - ty0 + 1) * TILE, (tx - tx0) * TILE:(tx - tx0 + 1) * TILE] = t
    ox, oy = tx0 * TILE, ty0 * TILE
    if scale < 0.75:  # pre-filter to avoid shimmering when shrinking
        mosaic = cv2.GaussianBlur(mosaic, (0, 0), 0.5 / scale)
    M = np.array([[scale, 0, W / 2 - scale * (px - ox)], [0, scale, H / 2 - scale * (py - oy)]], np.float32)
    return cv2.warpAffine(mosaic, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                          borderValue=OCEAN)


def prefetch_path(cams, W, H):
    keys = []
    for cam in cams:
        zt, _, _, _, tx0, tx1, ty0, ty1 = view_tiles(cam, W, H)
        for ty in range(ty0, ty1 + 1):
            for tx in range(tx0, tx1 + 1):
                if 0 <= ty < (1 << zt):
                    keys.append((zt, tx % (1 << zt), ty))
    TILES.prefetch(keys)


# ------------------------------------------------------------------ camera

def fit_bbox(bb, W, H, fill=0.62):
    """Camera (cx, cy, z) that shows a mercator bbox filling `fill` of the frame."""
    x0, y0, x1, y1 = bb
    bw, bh = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
    z = math.log2(min(W * fill / (bw * TILE), H * fill / (bh * TILE)))
    return ((x0 + x1) / 2, (y0 + y1) / 2, max(min_zoom(W, H), min(z, MAX_Z - 0.3)))


def min_zoom(W, H):
    """Smallest zoom where the world still covers the whole frame (no empty bands)."""
    return math.log2(max(W, H) / TILE) + 0.03


def fly(c0, c1, e, W, H=None):
    """Interpolates two cameras with a zoom-out dip when they are far apart."""
    x = c0[0] + (c1[0] - c0[0]) * e
    y = c0[1] + (c1[1] - c0[1]) * e
    d = math.hypot(c1[0] - c0[0], c1[1] - c0[1])
    zmin = min(c0[2], c1[2])
    dip = 0.0
    if d > 1e-9:
        zfit = math.log2(W * 0.9 / (d * TILE))
        dip = max(0.0, zmin - zfit)
    z = c0[2] + (c1[2] - c0[2]) * e - dip * 4 * e * (1 - e)
    return (x, y, max(min_zoom(W, H or W), z))


# ------------------------------------------------------------------ overlays

def to_screen(pts, cam, W, H):
    cx, cy, z = cam
    ws = TILE * (2 ** z)
    out = np.empty_like(pts)
    out[:, 0] = (pts[:, 0] - cx) * ws + W / 2
    out[:, 1] = (pts[:, 1] - cy) * ws + H / 2
    return out


def _visible(bb, cam, W, H, margin=50):
    cx, cy, z = cam
    ws = TILE * (2 ** z)
    return not ((bb[2] - cx) * ws + W / 2 < -margin or (bb[0] - cx) * ws + W / 2 > W + margin or
                (bb[3] - cy) * ws + H / 2 < -margin or (bb[1] - cy) * ws + H / 2 > H + margin)


def _poly_int(pts):
    return np.round(pts * 16).astype(np.int32)  # 4 bits of sub-pixel precision


def grade(frame, dark=0.82):
    """Documentary colour grade: slightly darker, cooler, more contrast."""
    lut = _grade_lut(round(dark, 2))
    return cv2.LUT(frame, lut)


@functools.lru_cache(16)
def _grade_lut(dark):
    x = np.arange(256, dtype=np.float32) / 255
    curve = np.clip((x - 0.5) * 1.12 + 0.5, 0, 1) * dark
    b = np.clip(curve * 1.06 + 0.012, 0, 1)
    g = np.clip(curve * 1.0, 0, 1)
    r = np.clip(curve * 0.95, 0, 1)
    return np.stack([b, g, r], 1).reshape(256, 1, 3).__mul__(255).astype(np.uint8)


def draw_borders(frame, cam, W, H, alpha=0.35):
    over = frame.copy()
    for rec in countries().values():
        for pp, bb in zip(rec["polys"], rec["bboxes"]):
            if not _visible(bb, cam, W, H):
                continue
            pts = [_poly_int(to_screen(r, cam, W, H)) for r in pp[:1]]
            cv2.polylines(over, pts, True, (235, 235, 235), 2, cv2.LINE_AA, shift=4)
    cv2.addWeighted(over, alpha, frame, 1 - alpha, 0, dst=frame)


def _partial(pts, p):
    """First fraction p of a closed polyline (by length)."""
    if p >= 0.999:
        return pts, True
    seg = np.diff(np.vstack([pts, pts[:1]]), axis=0)
    ln = np.hypot(seg[:, 0], seg[:, 1])
    cum = np.cumsum(ln)
    total = cum[-1] if len(cum) else 0
    if total <= 0:
        return pts, True
    k = int(np.searchsorted(cum, total * p))
    return pts[:max(2, k + 1)], False


def highlight(frame, cam, W, H, qid, color, fill=1.0, border=1.0, dim_outside=0.0, lift=True):
    """Vivid country highlight: outside dimmed, raised shadow, colour fill, glowing border."""
    rec = countries().get(qid)
    if rec is None:
        return
    col = gx.hex_bgr(color)
    rings = []
    for pp, bb in zip(rec["polys"], rec["bboxes"]):
        if _visible(bb, cam, W, H, margin=200):
            rings += [to_screen(r, cam, W, H) for r in pp]
    if not rings:
        return
    mask = np.zeros((H, W), np.uint8)
    cv2.fillPoly(mask, [_poly_int(r) for r in rings], 255, cv2.LINE_AA, shift=4)
    if dim_outside > 0:
        dimmed = cv2.convertScaleAbs(frame, alpha=1 - 0.55 * dim_outside)
        a = (mask.astype(np.float32) / 255)[:, :, None]
        frame[:] = (frame * a + dimmed * (1 - a)).astype(np.uint8)
    if lift and fill > 0:
        off = max(4, int(min(W, H) * 0.008))
        sh = np.zeros_like(mask)
        M = np.float32([[1, 0, off], [0, 1, off * 1.6]])
        sh = cv2.warpAffine(mask, M, (W, H))
        sh = cv2.GaussianBlur(sh, (0, 0), off * 1.5)
        sh = cv2.subtract(sh, mask)
        a = (sh.astype(np.float32) / 255 * 0.75 * fill)[:, :, None]
        frame[:] = (frame * (1 - a)).astype(np.uint8)
    if fill > 0:
        ys, xs = np.nonzero(mask)
        if len(xs):
            x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
            roi = frame[y0:y1, x0:x1].astype(np.float32)
            m = (mask[y0:y1, x0:x1].astype(np.float32) / 255 * fill)[:, :, None]
            tint = np.array(col, np.float32)
            colored = np.minimum(255, roi * 1.12 + 10) * 0.58 + tint * 0.42
            frame[y0:y1, x0:x1] = (roi * (1 - m) + colored * m).astype(np.uint8)
    if border > 0:
        lines = []
        for r in rings[:200]:
            part, _ = _partial(r, border)
            lines.append(_poly_int(part))
        closed = border >= 0.999
        th = max(3, int(min(W, H) * 0.0045))
        glow = np.zeros((H // 2, W // 2, 3), np.uint8)
        cv2.polylines(glow, [l // 2 for l in lines], closed, col, th * 2, cv2.LINE_AA, shift=4)
        glow = cv2.GaussianBlur(glow, (0, 0), th * 1.6)
        glow = cv2.resize(glow, (W, H))
        cv2.add(frame, glow, dst=frame)
        cv2.add(frame, glow, dst=frame)
        cv2.polylines(frame, lines, closed, col, th, cv2.LINE_AA, shift=4)
        light = tuple(min(255, int(c * 0.4 + 255 * 0.6)) for c in col)
        cv2.polylines(frame, lines, closed, light, max(1, th // 3), cv2.LINE_AA, shift=4)


def route(frame, cam, W, H, a, b, p, color="#fdd835"):
    """Animated arc from mercator point a to b, drawn up to fraction p."""
    a, b = np.array(a), np.array(b)
    mid = (a + b) / 2
    d = b - a
    ctrl = mid + np.array([-d[1], d[0]]) * 0.25
    ts = np.linspace(0, max(0.001, p), 80)[:, None]
    pts = (1 - ts) ** 2 * a + 2 * (1 - ts) * ts * ctrl + ts ** 2 * b
    sp = to_screen(pts, cam, W, H)
    col = gx.hex_bgr(color)
    th = max(4, int(min(W, H) * 0.006))
    glow = np.zeros_like(frame)
    cv2.polylines(glow, [_poly_int(sp)], False, col, th * 3, cv2.LINE_AA, shift=4)
    glow = cv2.GaussianBlur(glow, (0, 0), th * 2)
    cv2.add(frame, glow, dst=frame)
    cv2.polylines(frame, [_poly_int(sp)], False, col, th, cv2.LINE_AA, shift=4)
    hx, hy = sp[-1]
    cv2.circle(frame, (int(hx), int(hy)), th * 2, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(frame, (int(hx), int(hy)), th * 2, col, max(2, th // 2), cv2.LINE_AA)


def pin(frame, x, y, t, color="#e53935", size=1.0):
    """City marker: dot with a pulsing ring."""
    col = gx.hex_bgr(color)
    r = int(14 * size)
    for k in range(2):
        ph = (t * 0.9 + k * 0.5) % 1.0
        rr = int(r + ph * r * 3.2)
        over = frame.copy()
        cv2.circle(over, (int(x), int(y)), rr, col, max(2, int(3 * size)), cv2.LINE_AA)
        cv2.addWeighted(over, (1 - ph) * 0.8, frame, 1 - (1 - ph) * 0.8, 0, dst=frame)
    cv2.circle(frame, (int(x), int(y)), r + 5, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(frame, (int(x), int(y)), r, col, -1, cv2.LINE_AA)


def credits_used():
    return sorted(TILES.used)


def fill_flat(frame, cam, W, H, qid, color, alpha=1.0, border=1.0, u=1.0):
    """Reference style: country painted in a solid vivid colour (terrain texture shows
    through faintly) with a thin white border. No glow, no dimming."""
    rec = countries().get(qid)
    if rec is None or alpha <= 0.01:
        return
    rings = []
    for pp, bb in zip(rec["polys"], rec["bboxes"]):
        if _visible(bb, cam, W, H, margin=100):
            rings += [to_screen(r, cam, W, H) for r in pp]
    if not rings:
        return
    mask = np.zeros((H, W), np.uint8)
    pts = [_poly_int(r) for r in rings]
    cv2.fillPoly(mask, pts, 255, cv2.LINE_AA, shift=4)
    ys, xs = np.nonzero(mask[::4, ::4])
    if len(xs) == 0:
        return
    x0, x1 = max(0, xs.min() * 4 - 4), min(W, xs.max() * 4 + 8)
    y0, y1 = max(0, ys.min() * 4 - 4), min(H, ys.max() * 4 + 8)
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    gray = cv2.cvtColor(frame[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)[:, :, None] / 255
    col = np.array(gx.hex_bgr(color), np.float32)
    paint = np.clip(col * (0.97 + 0.32 * (gray - 0.4)), 0, 255)
    m = (mask[y0:y1, x0:x1].astype(np.float32) / 255 * 0.95 * alpha)[:, :, None]
    frame[y0:y1, x0:x1] = (roi * (1 - m) + paint * m).astype(np.uint8)
    if border > 0.01:
        th = max(2, int(round(2.6 * u)))
        over = frame.copy() if border < 0.99 else frame
        cv2.polylines(over, pts, True, (255, 255, 255), th, cv2.LINE_AA, shift=4)
        if border < 0.99:
            cv2.addWeighted(over, border, frame, 1 - border, 0, dst=frame)


def brighten(frame):
    """Bright, saturated satellite look (reference style)."""
    return cv2.LUT(frame, _bright_lut())


@functools.lru_cache(1)
def _bright_lut():
    x = np.arange(256, dtype=np.float32) / 255
    y = np.clip((x - 0.5) * 1.08 + 0.53, 0, 1) ** 0.92
    return np.repeat((y * 255).astype(np.uint8)[:, None], 3, 1).reshape(256, 1, 3)
