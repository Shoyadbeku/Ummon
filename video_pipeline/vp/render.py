"""Kadrlarni chizish: xarita, davlatni bo'yash, rasm kartochkalari, subtitr."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

PALETTE = ["#7B2FF7", "#E3121B", "#2F80ED", "#F2C200", "#16A34A", "#FF6B00", "#D6338C", "#0EA5A4"]

FONT_CANDIDATES = [
    "fonts/Poppins-ExtraBold.ttf",
    "fonts/Montserrat-ExtraBold.ttf",
    "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf",
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]


def find_font(base_dir, override=None):
    for c in ([override] if override else []) + FONT_CANDIDATES:
        p = c if os.path.isabs(c) else os.path.join(base_dir, c)
        if os.path.exists(p):
            return p
    return None


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------- easing ----------
def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def ease_io(x):
    x = clamp01(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_back(x, s=1.9):
    x = clamp01(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


# ---------- kamera ----------
class Camera:
    """Kalit kadrlar: (t0, t1, holat0, holat1, tur). Holat = (cx, cy, scale)."""

    def __init__(self, W, H):
        self.W, self.H = W, H
        self.segs = []
        self.state = None
        self.t = 0.0

    def start(self, t, st):
        self.state, self.t = st, t

    def hold(self, until, drift=0.012):
        if until <= self.t:
            return
        cx, cy, s = self.state
        s1 = s * (1 + drift * (until - self.t))
        self.segs.append((self.t, until, self.state, (cx, cy, s1), "lin"))
        self.state, self.t = (cx, cy, s1), until

    def move(self, t0, t1, st, kind="ease"):
        self.hold(t0)
        t0 = max(t0, self.t)
        t1 = max(t1, t0 + 0.05)
        self.segs.append((t0, t1, self.state, st, kind))
        self.state, self.t = st, t1

    def at(self, t):
        st = self.state
        for t0, t1, a, b, kind in self.segs:
            if t <= t1:
                st = a if t < t0 else self._interp(a, b, (t - t0) / (t1 - t0), kind)
                break
        cx, cy, s = st
        half = self.H / 2 / s  # xarita chetidan (qutb) tashqariga chiqmaslik
        if 256 > 2 * half:
            cy = min(max(cy, half), 256 - half)
        return (cx, cy, s)

    def _interp(self, a, b, u, kind):
        if kind == "crash":  # kosmosdan tez sho'ng'ish
            e = 1 - (1 - u) ** 4
            L0, L1 = math.log2(a[2]), math.log2(b[2])
            return (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, 2 ** (L0 + (L1 - L0) * e))
        if kind == "lin":
            e = u
            return (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e, a[2] * (b[2] / a[2]) ** e)
        e = ease_io(u)
        cx, cy = a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e
        L0, L1 = math.log2(a[2]), math.log2(b[2])
        if kind == "fly":
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            s_mid = min(a[2], b[2], 0.75 * self.W / max(d, 1e-6))
            Lm = math.log2(s_mid)
            if Lm < min(L0, L1):
                Lc = 2 * Lm - 0.5 * (L0 + L1)
                L = (1 - e) ** 2 * L0 + 2 * e * (1 - e) * Lc + e ** 2 * L1
                return (cx, cy, 2 ** L)
        return (cx, cy, 2 ** (L0 + (L1 - L0) * e))


# ---------- reja ----------
class Plan:
    def __init__(self, timeline, countries, W, H, base_dir, font_path, close_zoom=1.8, card_scale=1.0):
        self.W, self.H = W, H
        self.tl = timeline
        self.duration = timeline["duration"]
        self.base_dir = base_dir
        self.font_path = font_path
        self.scenes = []
        for k, sc in enumerate(timeline["scenes"]):
            c = countries.find(sc["iso"])
            col = hex_rgb(sc.get("color") or PALETTE[k % len(PALETTE)])
            x0, y0, x1, y1 = c.main_bbox
            if sc.get("bbox"):
                from .geo import lonlat_to_world
                bx, by = lonlat_to_world([sc["bbox"][0], sc["bbox"][2]], [sc["bbox"][3], sc["bbox"][1]])
                x0, x1, y0, y1 = bx[0], bx[1], by[0], by[1]
            bw, bh = max(x1 - x0, 1e-4), max(y1 - y0, 1e-4)
            fit = min(0.86 * W / bw, 0.6 * H / bh, 2 ** 13)
            self.scenes.append({
                **sc, "c": c, "rgb": col, "center": ((x0 + x1) / 2, (y0 + y1) / 2),
                "fit": fit, "close": fit * (sc.get("zoom") or close_zoom),
                "anchors": self._anchors(c, len(sc["people"])),
            })
        self.card_w = int(0.52 * W * card_scale)
        self.card_h = int(self.card_w * 1.27)
        self._build_camera()
        self._build_cards()
        self._build_words()

    # --- kartochkalar to'xtaydigan nuqtalar (davlat ichida, bir-biridan uzoq)
    def _anchors(self, c, n):
        if n == 0:
            return []
        x0, y0, x1, y1 = c.main_bbox
        R = 220
        sc = R / max(x1 - x0, y1 - y0)
        w, h = max(2, int((x1 - x0) * sc) + 2), max(2, int((y1 - y0) * sc) + 2)
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        for i in c.main_idx:
            for r, ring in enumerate(c.polygons[i]):
                pts = [((x - x0) * sc, (y - y0) * sc) for x, y in ring]
                if len(pts) > 2:
                    d.polygon(pts, fill=255 if r == 0 else 0)
        for size in (21, 13, 7, 3, 1):
            e = m.filter(ImageFilter.MinFilter(size)) if size > 1 else m
            ys, xs = np.nonzero(np.asarray(e) > 128)
            if len(xs) >= n:
                break
        if len(xs) == 0:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            return [(cx, cy)] * n
        pts = np.stack([xs, ys], 1).astype(np.float64)
        ctr = pts.mean(0)
        # markazga yaqinroq hududdan tanlaymiz
        dist = np.hypot(*(pts - ctr).T)
        keep = dist <= np.percentile(dist, 70)
        pts = pts[keep] if keep.sum() >= n else pts
        chosen = [pts[np.argmin(np.hypot(*(pts - ctr).T))]]
        dmin = np.hypot(*(pts - chosen[0]).T)
        while len(chosen) < n:
            j = int(np.argmax(dmin))
            chosen.append(pts[j])
            dmin = np.minimum(dmin, np.hypot(*(pts - pts[j]).T))
        # birinchi kartochka markazdan uzoqroq tursin, oxirgisi markazda: tartibni burchak bo'yicha
        return [(x0 + p[0] / sc, y0 + p[1] / sc) for p in chosen]

    def _build_camera(self):
        cam = Camera(self.W, self.H)
        scs = self.scenes
        s0 = scs[0]
        hook = self.tl.get("hook") or {}
        if hook.get("crash_zoom"):
            cam.start(0.0, (*s0["center"], max(s0["fit"] * 0.08, 1.15 * self.H / 256)))
            cam.move(0.0, 1.0, (*s0["center"], s0["fit"]), "crash")
        else:
            cam.start(0.0, (*s0["center"], s0["fit"] * 0.72))
            cam.move(0.0, max(0.9, min(s0["t"] + 0.8, 1.6)), (*s0["center"], s0["fit"]))
        for k, sc in enumerate(scs):
            if k > 0:
                fly_start = max(sc["t"] - 0.5, cam.t)
                cam.move(fly_start, max(sc["t"] + 0.75, fly_start + 0.9), (*sc["center"], sc["fit"]), "fly")
            for j, p in enumerate(sc["people"]):
                ax, ay = sc["anchors"][j]
                cx = sc["center"][0] + (ax - sc["center"][0]) * 0.55
                cy = sc["center"][1] + (ay - sc["center"][1]) * 0.55
                t0 = max(p["t"] - 0.15, cam.t)
                cam.move(t0, t0 + 0.6, (cx, cy, sc["close"] * (1 + 0.03 * min(j, 4))))
            if sc["question"]:
                cam.hold(sc["t"] + 1.2)
        out = self.tl.get("outro")
        if out:
            last = scs[-1]
            t0 = max(out["t"] - 0.2, cam.t)
            cam.move(t0, t0 + 1.8, (*last["center"], last["fit"] * out.get("zoom", 0.3)))
        cam.hold(self.duration + 1.0)
        self.cam = cam

    def _build_cards(self):
        self.cards = []
        out = self.tl.get("outro")
        for k, sc in enumerate(self.scenes):
            nxt = self.scenes[k + 1]["t"] - 0.5 if k + 1 < len(self.scenes) else (out["t"] if out else None)
            ppl = sc["people"]
            park_k = 0.5 * min(1.0, math.sqrt(4 / max(1, len(ppl))))
            for j, p in enumerate(ppl):
                park = ppl[j + 1]["t"] if j + 1 < len(ppl) else nxt
                self.cards.append({
                    "scene": k, "t": p["t"], "park": park, "anchor": sc["anchors"][j],
                    "park_w": park_k * self.card_w / sc["close"],  # dunyo birligida
                    "image": p.get("image"), "name": p["name"], "rgb": sc["rgb"], "sprite": None,
                    "bg": p.get("bg"), "fg": p.get("fg"), "fit": p.get("fit", "cover"),
                })

    def _build_words(self):
        ws = self.tl["words"]
        self.words = []
        for i, w in enumerate(ws):
            end = w["end"] + 0.35
            if i + 1 < len(ws):
                end = min(max(end, w["end"]), ws[i + 1]["start"]) if ws[i + 1]["start"] - w["end"] < 0.7 else end
            self.words.append((w["start"], end, w["text"]))

    def tile_keys(self, tiles, fps):
        keys = set()
        n = int(self.duration * fps) + 1
        for f in range(0, n, 2):
            cx, cy, s = self.cam.at(f / fps)
            keys |= tiles.needed(cx, cy, s, self.W, self.H)
        return keys


# ---------- chizuvchi ----------
class Renderer:
    def __init__(self, plan, tiles):
        self.p = plan
        self.tiles = tiles
        W = plan.W
        self.W, self.H = plan.W, plan.H
        self.font_path = plan.font_path
        self._word_cache = {}
        self.sub_size = int(0.064 * W)
        self.outline_w = max(2, int(0.0035 * W))

    # --- yordamchi: rasmdan kartochka
    def _load_photo(self, card):
        path = card["image"]
        if path and not os.path.isabs(path):
            path = os.path.join(self.p.base_dir, path)
        cw, ch = self.p.card_w, self.p.card_h
        if path and os.path.exists(path):
            src = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
            fit = card.get("fit") or "cover"
            if fit == "auto":  # kartochkaga yaqin bo'yli rasm to'ldiriladi, qolganlari butunligicha
                ar = src.size[0] / src.size[1]
                fit = "cover" if 0.62 <= ar <= 0.95 else "contain"
            if fit == "contain":
                # logotip: kesmasdan, fon rangida markazga
                bgc = card.get("bg") or "auto"
                if bgc == "auto":
                    a = np.asarray(src)
                    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
                    opaque = edge[edge[:, 3] > 200]
                    bg_rgb = tuple(int(v) for v in np.median(opaque[:, :3], 0)) if len(opaque) > len(edge) * 0.5 \
                        else (255, 255, 255)
                else:
                    bg_rgb = hex_rgb(bgc)
                bg = Image.new("RGBA", (cw, ch), bg_rgb + (255,))
                k = min(cw * 0.86 / src.size[0], ch * 0.7 / src.size[1])
                lg = src.resize((max(1, int(src.size[0] * k)), max(1, int(src.size[1] * k))), Image.LANCZOS)
                bg.alpha_composite(lg, ((cw - lg.size[0]) // 2, (ch - lg.size[1]) // 2))
                return bg.convert("RGB")
            im = Image.new("RGBA", src.size, (255, 255, 255, 255))
            im.alpha_composite(src)
            im = im.convert("RGB")
            iw, ih = im.size
            target = cw / ch
            if iw / ih > target:
                nw = int(ih * target)
                x0 = (iw - nw) // 2
                im = im.crop((x0, 0, x0 + nw, ih))
            else:
                nh = int(iw / target)
                y0 = int((ih - nh) * 0.3)  # yuz odatda tepada
                im = im.crop((0, y0, iw, y0 + nh))
            return im.resize((cw, ch), Image.LANCZOS)
        if card.get("bg"):
            # brend uslubidagi kartochka: o'z rangida katta nom
            im = Image.new("RGB", (cw, ch), hex_rgb(card["bg"]))
            d = ImageDraw.Draw(im)
            fg = hex_rgb(card.get("fg") or "#FFFFFF")
            if self.font_path:
                size = int(cw * 0.3)
                f = ImageFont.truetype(self.font_path, size)
                while f.getlength(card["name"]) > cw * 0.84 and size > 12:
                    size = int(size * 0.92)
                    f = ImageFont.truetype(self.font_path, size)
                d.text((cw / 2, ch / 2), card["name"], font=f, fill=fg, anchor="mm")
            return im
        # rasm yo'q: bosh harflar bilan vaqtinchalik rasm
        r, g, b = card["rgb"]
        grad = np.linspace(0, 1, ch)[:, None, None]
        top = np.array([r * 0.55 + 60, g * 0.55 + 60, b * 0.55 + 60])
        bot = np.array([r * 0.25, g * 0.25, b * 0.25])
        arr = (top * (1 - grad) + bot * grad) * np.ones((1, cw, 1))
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im)
        initials = "".join(w[0] for w in card["name"].split()[:2]).upper()
        if self.font_path:
            f = ImageFont.truetype(self.font_path, int(cw * 0.32))
            d.text((cw / 2, ch * 0.45), initials, font=f, fill=(255, 255, 255), anchor="mm")
            f2 = ImageFont.truetype(self.font_path, int(cw * 0.07))
            d.text((cw / 2, ch * 0.75), card["name"], font=f2, fill=(235, 235, 235), anchor="mm")
        return im

    def _sprite(self, card):
        if card["sprite"] is not None:
            return card["sprite"]
        W = self.W
        cw, ch = self.p.card_w, self.p.card_h
        rad = int(0.03 * W)
        bev = int(0.024 * W)
        pad = int(0.06 * W)
        SW, SH = cw + 2 * pad, ch + 2 * pad
        sp = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
        # yumshoq soya
        sh = Image.new("L", (SW, SH), 0)
        ImageDraw.Draw(sh).rounded_rectangle(
            (pad + bev * 0.6, pad + bev * 1.3, pad + cw + bev * 1.3, pad + ch + bev * 1.6), rad, fill=150)
        sh = sh.filter(ImageFilter.GaussianBlur(W * 0.018))
        sp.paste((0, 0, 0, 255), (0, 0), sh)
        # 3D qirra (davlat rangining to'q tusi)
        r, g, b = card["rgb"]
        dark = (int(r * 0.42), int(g * 0.42), int(b * 0.42), 255)
        d = ImageDraw.Draw(sp)
        for k in range(bev, 0, -1):
            d.rounded_rectangle((pad + k, pad + k, pad + cw + k, pad + ch + k), rad, fill=dark)
        # oq hoshiya
        rim = max(3, int(0.007 * W))
        d.rounded_rectangle((pad, pad, pad + cw, pad + ch), rad, fill=(236, 236, 240, 255))
        photo = self._load_photo(card).resize((cw - 2 * rim, ch - 2 * rim), Image.LANCZOS)
        m = Image.new("L", photo.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, photo.size[0] - 1, photo.size[1] - 1), rad - rim, fill=255)
        sp.paste(photo, (pad + rim, pad + rim), m)
        # ichki yengil soya (shisha effekti)
        gl = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(gl).rounded_rectangle((0, 0, cw - 1, ch - 1), rad, outline=255, width=int(0.012 * W))
        gl = gl.filter(ImageFilter.GaussianBlur(W * 0.006))
        ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ov.putalpha(gl.point(lambda v: int(v * 0.35)))
        sp.alpha_composite(ov, (pad, pad))
        card["sprite"] = (sp, pad)
        return card["sprite"]

    # --- so'z sprite
    def _word_sprite(self, text):
        if text in self._word_cache:
            return self._word_cache[text]
        size = self.sub_size
        font = ImageFont.truetype(self.font_path, size) if self.font_path else ImageFont.load_default()
        while self.font_path and font.getlength(text) > 0.88 * self.W and size > 20:
            size = int(size * 0.9)
            font = ImageFont.truetype(self.font_path, size)
        tw = int(font.getlength(text)) + size * 2
        th = int(size * 2.4)
        im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        sh = Image.new("L", (tw, th), 0)
        sw = max(2, size // 14)
        ImageDraw.Draw(sh).text((tw / 2, th / 2 + size * 0.06), text, font=font, fill=230, anchor="mm",
                                stroke_width=sw, stroke_fill=230)
        sh = sh.filter(ImageFilter.GaussianBlur(size * 0.12))
        im.paste((0, 0, 0, 255), (0, 0), sh)
        ImageDraw.Draw(im).text((tw / 2, th / 2), text, font=font, fill=(255, 255, 255, 255), anchor="mm",
                                stroke_width=max(1, size // 30), stroke_fill=(20, 20, 30, 255))
        self._word_cache[text] = im
        return im

    # --- davlatni bo'yash
    def _countries(self, frame, t, cam):
        cx, cy, s = cam
        W, H = self.W, self.H
        arr = None
        for k, sc in enumerate(self.p.scenes):
            if sc["question"]:
                continue
            a = ease_out((t - (sc["t"] - 0.15)) / 0.35)
            if a <= 0:
                continue
            c = sc["c"]
            # ekrandagi chegaralar
            polys = []
            bx0 = by0 = 1e9
            bx1 = by1 = -1e9
            for pi, poly in enumerate(c.polygons):
                x0, y0, x1, y1 = c.bboxes[pi]
                sx0, sy0 = (x0 - cx) * s + W / 2, (y0 - cy) * s + H / 2
                sx1, sy1 = (x1 - cx) * s + W / 2, (y1 - cy) * s + H / 2
                if sx1 < -20 or sy1 < -20 or sx0 > W + 20 or sy0 > H + 20:
                    continue
                if (sx1 - sx0) < 1.5 and (sy1 - sy0) < 1.5:
                    continue
                polys.append([(r - (cx, cy)) * s + (W / 2, H / 2) for r in poly])
                bx0, by0, bx1, by1 = min(bx0, sx0), min(by0, sy0), max(bx1, sx1), max(by1, sy1)
            if not polys:
                continue
            P = 24
            rx0, ry0 = max(0, int(bx0) - P), max(0, int(by0) - P)
            rx1, ry1 = min(W, int(bx1) + P + 1), min(H, int(by1) + P + 1)
            if rx1 - rx0 < 2 or ry1 - ry0 < 2:
                continue
            rw, rh = rx1 - rx0, ry1 - ry0
            SS = 2
            mask = Image.new("L", (rw * SS, rh * SS), 0)
            line = Image.new("L", (rw * SS, rh * SS), 0)
            dm, dl = ImageDraw.Draw(mask), ImageDraw.Draw(line)
            off = np.array([rx0, ry0])
            for poly in polys:
                for ri, ring in enumerate(poly):
                    pts = ((ring - off) * SS).ravel().tolist()
                    if len(pts) < 6:
                        continue
                    dm.polygon(pts, fill=255 if ri == 0 else 0)
            for poly in polys:
                for ring in poly:
                    pts = ((ring - off) * SS).ravel().tolist()
                    if len(pts) < 6:
                        continue
                    dl.line(pts + pts[:2], fill=255, width=self.outline_w * SS, joint="curve")
            mask = mask.resize((rw, rh), Image.BILINEAR)
            line = line.resize((rw, rh), Image.BILINEAR)
            if arr is None:
                arr = np.asarray(frame, dtype=np.float32) / 255.0
            reg = arr[ry0:ry1, rx0:rx1]
            m = np.asarray(mask, dtype=np.float32)[..., None] / 255.0
            # 3D soya: pastga siljigan qora soya
            dy = max(2, int(0.007 * W))
            shm = np.zeros_like(m)
            shm[dy:] = m[:-dy]
            shm = np.asarray(Image.fromarray((shm[..., 0] * 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(dy * 0.8)), dtype=np.float32)[..., None] / 255.0
            reg *= 1 - 0.6 * shm * (1 - m) * a
            # rang + relyef teksturasi
            lum = (reg[..., 0:1] * 0.3 + reg[..., 1:2] * 0.59 + reg[..., 2:3] * 0.11)
            msum = float(m.sum())
            mean = float((lum * m).sum() / msum) if msum > 1 else 0.3
            tex = np.clip(lum / max(mean, 0.05), 0, 2.2)  # relyef: o'rtachaga nisbatan
            col = np.array(sc["rgb"], np.float32) / 255.0
            fill = np.clip(col * (0.5 + 0.42 * tex) + 0.05 * (tex - 1), 0, 1)
            reg[:] = reg * (1 - m * a) + fill * m * a
            # oq chegara + porlash
            ln = np.asarray(line, dtype=np.float32)[..., None] / 255.0
            glow = np.asarray(line.filter(ImageFilter.GaussianBlur(self.outline_w * 2.2)),
                              dtype=np.float32)[..., None] / 255.0
            reg[:] = reg + (1 - reg) * np.clip(glow * 1.6, 0, 1) * 0.45 * a
            reg[:] = reg * (1 - ln * a) + ln * a
        if arr is None:
            return frame
        return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))

    def _draw_cards(self, frame, t, cam):
        cx, cy, s = cam
        W, H = self.W, self.H
        center = (W / 2, H * 0.49)
        items = []
        for c in self.p.cards:
            if t < c["t"]:
                continue
            ax, ay = c["anchor"]
            park_pos = ((ax - cx) * s + W / 2, (ay - cy) * s + H / 2)
            park_w = c["park_w"] * s
            u_pop = (t - c["t"]) / 0.35
            alpha = clamp01((t - c["t"]) / 0.12)
            if c["park"] is not None and t >= c["park"]:
                e = ease_io((t - c["park"]) / 0.5)
                pos = (center[0] + (park_pos[0] - center[0]) * e, center[1] + (park_pos[1] - center[1]) * e)
                w = self.p.card_w + (park_w - self.p.card_w) * e
                z = 0 if e >= 1 else 1
            else:
                k = 0.55 + 0.45 * ease_back(u_pop)
                pos, w, z = center, self.p.card_w * k, 2
            items.append((z, c["t"], c, pos, w, alpha))
        items.sort(key=lambda x: (x[0], x[1]))
        for _, _, c, pos, w, alpha in items:
            if w < 8:
                continue
            sp, pad = self._sprite(c)
            k = w / self.p.card_w
            sw, sh = int(sp.size[0] * k), int(sp.size[1] * k)
            if sw < 4 or sh < 4:
                continue
            x = int(pos[0] - sw / 2)
            y = int(pos[1] - sh / 2)
            if x > W or y > H or x + sw < 0 or y + sh < 0:
                continue
            im = sp.resize((sw, sh), Image.BILINEAR)
            if alpha < 1:
                im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
            frame.alpha_composite(im, (x, y))

    def _draw_question(self, frame, t, cam):
        cx, cy, s = cam
        for sc in self.p.scenes:
            if not sc["question"]:
                continue
            a = clamp01((t - sc["t"] - 0.3) / 0.5)
            if a <= 0:
                continue
            x, y = (sc["center"][0] - cx) * s + self.W / 2, (sc["center"][1] - cy) * s + self.H / 2
            size = int(0.14 * self.W)
            font = ImageFont.truetype(self.font_path, size) if self.font_path else ImageFont.load_default()
            lay = Image.new("RGBA", frame.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((x, y), sc["label"], font=font, fill=(255, 255, 255, int(120 * a)),
                                     anchor="mm", stroke_width=max(2, size // 25),
                                     stroke_fill=(255, 255, 255, int(60 * a)))
            frame.alpha_composite(lay)

    # --- hook: katta sarlavha, sanagich va kollaj
    def _title_sprite(self, text, color):
        key = ("T", text, color)
        if key in self._word_cache:
            return self._word_cache[key]
        W = self.W
        size = int(0.105 * W)
        font = ImageFont.truetype(self.font_path, size) if self.font_path else ImageFont.load_default()
        # 2 qatorga bo'lish
        words = text.split()
        lines = text.split("\n")
        if len(lines) == 1 and self.font_path and font.getlength(text) > 0.9 * W and len(words) > 1:
            best = None
            for i in range(1, len(words)):
                a, b = " ".join(words[:i]), " ".join(words[i:])
                m = max(font.getlength(a), font.getlength(b))
                if best is None or m < best[0]:
                    best = (m, [a, b])
            lines = best[1]
        while self.font_path and max(font.getlength(x) for x in lines) > 0.92 * W and size > 20:
            size = int(size * 0.92)
            font = ImageFont.truetype(self.font_path, size)
        lh = int(size * 1.12)
        tw = int(max(font.getlength(x) for x in lines)) + size
        th = lh * len(lines) + size
        im = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        sh = Image.new("L", (tw, th), 0)
        sw = max(3, size // 9)
        ds = ImageDraw.Draw(sh)
        for i, ln in enumerate(lines):
            ds.text((tw / 2, size / 2 + lh * i + lh / 2 + size * 0.08), ln, font=font, fill=255, anchor="mm",
                    stroke_width=sw, stroke_fill=255)
        im.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(size * 0.1)))
        d = ImageDraw.Draw(im)
        fill = hex_rgb(color) if color else (255, 214, 0)
        for i, ln in enumerate(lines):
            d.text((tw / 2, size / 2 + lh * i + lh / 2), ln, font=font, fill=fill + (255,), anchor="mm",
                   stroke_width=sw, stroke_fill=(0, 0, 0, 255))
        self._word_cache[key] = im
        return im

    def _draw_hook(self, frame, t):
        h = self.p.tl.get("hook")
        if not h:
            return
        W, H = self.W, self.H
        cols = list(h.get("collages", [])) + ([h["collage"]] if h.get("collage") else [])
        cam = self.p.cam.at(t)
        sc0 = self.p.scenes[0]
        into = ((sc0["center"][0] - cam[0]) * cam[2] + W / 2, (sc0["center"][1] - cam[1]) * cam[2] + H / 2)
        for col in cols:
            if not (col["t"] <= t < col["end"] + 0.45):
                continue
            pool = self.p.cards
            if col.get("count") and len(pool) > col["count"]:
                step = len(pool) / col["count"]
                pool = [pool[int(i * step)] for i in range(col["count"])]
            n = len(pool)
            cw = 0.27 * W
            for i, c in enumerate(pool):
                t0 = col["t"] + (0 if col["t"] <= 0 else i * 0.07)  # 0-soniyada hammasi birinchi kadrdanoq
                if t < t0:
                    continue
                ang = -math.pi / 2 + 2 * math.pi * i / n
                x = W / 2 + 0.33 * W * math.cos(ang)
                y = H * 0.5 + 0.22 * H * math.sin(ang)
                k = 1.0 if col["t"] <= 0 else ease_back((t - t0) / 0.3)
                if col["t"] <= 0:  # ozgina "nafas olish"
                    k *= 1 + 0.04 * math.sin(t * 9 + i)
                ex = t - (col["end"] - 0.25 + i * 0.02)
                if ex > 0:
                    e = ease_io(ex / 0.4)
                    if col.get("into"):  # davlat ichiga so'rilib ketadi
                        x, y = x + (into[0] - x) * e, y + (into[1] - y) * e
                    k *= 1 - e
                if k <= 0.02:
                    continue
                sp, _ = self._sprite(c)
                s_ = cw / self.p.card_w * k
                im = sp.resize((max(2, int(sp.size[0] * s_)), max(2, int(sp.size[1] * s_))), Image.BILINEAR)
                im = im.rotate(((i * 37) % 17 - 8), resample=Image.BILINEAR, expand=True)
                frame.alpha_composite(im, (int(x - im.size[0] / 2), int(y - im.size[1] / 2)))
        for ti in h.get("titles", []):
            if not (ti["t"] <= t < ti["end"]):
                continue
            text = ti["text"]
            if ti.get("count"):
                v = int(ti["count"] * ease_out((t - ti["t"]) / 0.9))
                text = f"{v:,}".replace(",", " ")
                if ti.get("suffix"):
                    text += "\n" + ti["suffix"].strip()
            im = self._title_sprite(text, ti.get("color"))
            # 0-soniyadagi sarlavha birinchi kadrdanoq to'liq ko'rinsin (muqova uchun)
            k = 1.0 if ti["t"] <= 0 else 0.6 + 0.4 * ease_back((t - ti["t"]) / 0.25)
            if t > ti["end"] - 0.15:
                k *= 1 - ease_io((t - (ti["end"] - 0.15)) / 0.15)
            if k <= 0.02:
                continue
            if abs(k - 1) > 1e-3:
                im = im.resize((max(2, int(im.size[0] * k)), max(2, int(im.size[1] * k))), Image.BILINEAR)
            frame.alpha_composite(im, (int(W / 2 - im.size[0] / 2), int(H * 0.15 - im.size[1] / 2)))

    def _draw_subtitle(self, frame, t):
        for t0, t1, text in self.p.words:
            if t0 <= t < t1:
                im = self._word_sprite(text)
                k = 0.82 + 0.18 * ease_out((t - t0) / 0.09)
                if k < 0.999:
                    im = im.resize((max(1, int(im.size[0] * k)), max(1, int(im.size[1] * k))), Image.BILINEAR)
                frame.alpha_composite(im, (int(self.W / 2 - im.size[0] / 2), int(self.H * 0.765 - im.size[1] / 2)))
                break

    def frame(self, t):
        cam = self.p.cam.at(t)
        base = self.tiles.render(*cam, self.W, self.H)
        base = self._countries(base, t, cam)
        fr = base.convert("RGBA")
        self._draw_question(fr, t, cam)
        self._draw_cards(fr, t, cam)
        self._draw_hook(fr, t)
        if self.p.tl.get("subtitles", True):
            self._draw_subtitle(fr, t)
        return fr.convert("RGB")
