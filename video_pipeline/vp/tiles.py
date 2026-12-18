"""Sun'iy yo'ldosh xarita tile'larini yuklash, keshlash va kadr uchun yig'ish."""
import hashlib
import math
import os
import threading
import time
import urllib.request
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

DEFAULT_TILES = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
OCEAN = (14, 42, 58)
TILE = 256


def tile_zoom(scale, max_zoom):
    # scale = ekrandagi piksel / dunyo birligi; z-darajada 1 dunyo birligi = 2^z tile pikseli
    z = math.ceil(math.log2(max(scale, 1e-6)) - 0.5)
    return max(0, min(max_zoom, z))


def view_tiles(cx, cy, scale, W, H, max_zoom):
    z = tile_zoom(scale, max_zoom)
    n = 2 ** z
    k = n  # tile-px per world unit / 256 * 256
    left = (cx - W / 2 / scale) * k
    top = (cy - H / 2 / scale) * k
    right = (cx + W / 2 / scale) * k
    bottom = (cy + H / 2 / scale) * k
    x0, x1 = math.floor(left / TILE), math.floor(right / TILE)
    y0, y1 = math.floor(top / TILE), math.floor(bottom / TILE)
    return z, x0, x1, y0, y1, left, top


class TileSource:
    def __init__(self, cache_dir, url=DEFAULT_TILES, max_zoom=12, lru=900):
        self.url = url
        name = "esri" if url == DEFAULT_TILES else hashlib.md5(url.encode()).hexdigest()[:10]
        self.dir = os.path.join(cache_dir, "tiles", name)
        self.max_zoom = max_zoom
        self._lru = OrderedDict()
        self._lru_max = lru
        self._lock = threading.Lock()

    def _path(self, z, x, y):
        return os.path.join(self.dir, str(z), str(x), f"{y}.jpg")

    def _missing_path(self, z, x, y):
        return self._path(z, x, y) + ".missing"

    def fetch(self, z, x, y):
        p = self._path(z, x, y)
        if os.path.exists(p) or os.path.exists(self._missing_path(z, x, y)):
            return
        os.makedirs(os.path.dirname(p), exist_ok=True)
        url = self.url.format(z=z, x=x, y=y)
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "video-pipeline/1.0"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = r.read()
                tmp = p + f".{threading.get_ident()}.tmp"
                with open(tmp, "wb") as f:
                    f.write(data)
                os.replace(tmp, p)
                return
            except urllib.error.HTTPError as e:
                if e.code in (404, 400):
                    open(self._missing_path(z, x, y), "w").close()
                    return
                time.sleep(1.5 * (attempt + 1))
            except Exception:  # noqa: BLE001
                time.sleep(1.5 * (attempt + 1))
        print(f"[tiles] yuklab bo'lmadi: {url}")

    def prefetch(self, keys, workers=16):
        todo = [k for k in keys if not os.path.exists(self._path(*k)) and not os.path.exists(self._missing_path(*k))]
        if not todo:
            return
        print(f"[tiles] {len(todo)} ta xarita bo'lagi yuklanmoqda...")
        done = 0
        with ThreadPoolExecutor(workers) as ex:
            for _ in ex.map(lambda k: self.fetch(*k), todo):
                done += 1
                if done % 200 == 0:
                    print(f"[tiles]   {done}/{len(todo)}")

    def get(self, z, x, y):
        n = 2 ** z
        if y < 0 or y >= n:
            return None
        x %= n
        key = (z, x, y)
        with self._lock:
            im = self._lru.get(key)
            if im is not None:
                self._lru.move_to_end(key)
                return im
        p = self._path(z, x, y)
        if not os.path.exists(p):
            self.fetch(z, x, y)
        im = None
        if os.path.exists(p):
            try:
                im = Image.open(p).convert("RGB")
                im.load()
            except Exception:  # noqa: BLE001
                im = None
        if im is None and z > 0:
            parent = self.get(z - 1, x // 2, y // 2)
            if parent is not None:
                ox, oy = (x % 2) * 128, (y % 2) * 128
                im = parent.crop((ox, oy, ox + 128, oy + 128)).resize((TILE, TILE), Image.BILINEAR)
        with self._lock:
            self._lru[key] = im
            if len(self._lru) > self._lru_max:
                self._lru.popitem(last=False)
        return im

    def needed(self, cx, cy, scale, W, H):
        z, x0, x1, y0, y1, _, _ = view_tiles(cx, cy, scale, W, H, self.max_zoom)
        n = 2 ** z
        return {(z, x % n, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1) if 0 <= y < n}

    def render(self, cx, cy, scale, W, H):
        z, x0, x1, y0, y1, left, top = view_tiles(cx, cy, scale, W, H, self.max_zoom)
        canvas = Image.new("RGB", ((x1 - x0 + 1) * TILE, (y1 - y0 + 1) * TILE), OCEAN)
        for ty in range(y0, y1 + 1):
            for tx in range(x0, x1 + 1):
                im = self.get(z, tx, ty)
                if im is not None:
                    canvas.paste(im, ((tx - x0) * TILE, (ty - y0) * TILE))
        f = scale / (2 ** z)  # ekran px / tile px
        ox = left - x0 * TILE
        oy = top - y0 * TILE
        return canvas.transform((W, H), Image.AFFINE, (1 / f, 0, ox, 0, 1 / f, oy), resample=Image.BILINEAR)
