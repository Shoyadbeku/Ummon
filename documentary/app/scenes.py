"""Shot renderers. Each shot draws itself for a local time t (seconds since shot start)."""

import math
import subprocess

import cv2
import numpy as np

from . import graphics as gx
from . import maps

ACCENT = "#fdd835"


def label_name(ent):
    """Display name: Uzbek label for places (Shvetsiya), otherwise the usual name."""
    if not ent:
        return ""
    if ent["kind"] in ("country", "place") and ent.get("uz"):
        return ent["uz"]
    return ent["en"]


class Ctx:
    """Shared state for one render: size, plan entities, colours, sprite caches."""

    def __init__(self, plan, W, H):
        self.plan, self.W, self.H = plan, W, H
        self.portrait = H > W
        self.u = min(W, H) / 1080.0  # unit scale
        self.ents = plan["entities"]
        self.colors = plan.get("colors", {})
        self.cache = {}

    def color(self, qid, default="#e53935"):
        return self.colors.get(qid, default)

    def sprite(self, key, fn):
        if key not in self.cache:
            self.cache[key] = fn()
        return self.cache[key]

    def country_of(self, qid):
        """Country (as a key of maps.countries()) for an entity id."""
        e = self.ents.get(qid) or {}
        if qid in maps.countries():
            return qid
        c = e.get("country")
        return c if c in maps.countries() else None


# ------------------------------------------------------------------ overlays shared by shots

def draw_stat(ctx, frame, stat, tl, remaining):
    """Animated number counter (e.g. 10 mln kishi, $2,5 mlrd, 1943)."""
    show = min(3.2, remaining + tl)
    if tl < 0 or tl > show:
        return
    e = gx.ease_out_cubic(tl / 0.9)
    v = stat["value"]
    if stat["kind"] == "year":
        cur = int(round(v - 40 * (1 - e)))
        text = str(cur)
    else:
        cur = v * e
        from .analyze import format_number
        text = format_number(cur if e < 1 else v, stat.get("label") or None)
        if e >= 1:
            text = stat["text"]
    size = int(96 * ctx.u)
    spr = ctx.sprite(("stat", text), lambda: gx.pill(text, size, bg="#0d1117", fg="#ffffff",
                                                         accent=ACCENT, weight="black", alpha=225))
    op = min(1.0, tl / 0.25) * min(1.0, (show - tl) / 0.3)
    sc = 0.85 + 0.15 * gx.ease_out_back(tl / 0.45)
    cx = ctx.W / 2 if ctx.portrait else ctx.W * 0.28
    cy = ctx.H * (0.17 if ctx.portrait else 0.16)
    gx.blit_center(frame, spr, cx, cy, op, sc)


def draw_credit(ctx, frame, text, opacity=0.8):
    if not text:
        return
    size = max(14, int(19 * ctx.u))
    spr = ctx.sprite(("credit", text), lambda: gx.text_sprite(text[:110], size, "regular", "#dfe6ee",
                                                              shadow=True))
    gx.blit(frame, spr, ctx.W - spr.shape[1] - int(10 * ctx.u), ctx.H - spr.shape[0] - int(6 * ctx.u), opacity)


def media_credit(m):
    if not m:
        return ""
    who = (m.get("author") or "").replace("\n", " ")
    who = who[:50] + ("…" if len(who) > 50 else "")
    parts = [p for p in (who, m.get("license"), m.get("source")) if p]
    return " / ".join(parts)


def name_pill(ctx, text, sub=None, accent=ACCENT, size=None):
    size = size or int(54 * ctx.u)
    return ctx.sprite(("pill", text, sub, accent, size),
                      lambda: gx.pill(text.upper(), size, accent=accent, sub=sub, spacing=0.03))


# ------------------------------------------------------------------ map shot

class MapShot:
    def __init__(self, ctx, shot, prev_cam):
        self.ctx, self.shot = ctx, shot
        W, H = ctx.W, ctx.H
        self.dur = shot["end"] - shot["start"]
        focus = shot.get("focus")
        self.focus_ent = ctx.ents.get(focus) or {}
        self.country = ctx.country_of(focus) if focus else None
        self.point = None
        crec = maps.countries().get(self.country) if self.country else None
        if self.focus_ent.get("kind") == "place" and self.focus_ent.get("lat") is not None:
            self.point = maps.lonlat_to_xy(self.focus_ent["lon"], self.focus_ent["lat"])
            self.target = (self.point[0], self.point[1], 8.6)
            wide = maps.fit_bbox(crec["bbox"], W, H) if crec else (self.point[0], self.point[1], 5.0)
        elif crec:
            self.target = maps.fit_bbox(crec["bbox"], W, H)
            wide = (self.target[0], self.target[1], max(maps.min_zoom(W, H), self.target[2] - 1.4))
        else:
            self.target = (0.5, 0.42, maps.min_zoom(W, H) + 0.3)
            wide = (0.5, 0.42, maps.min_zoom(W, H))
        self.route = None
        rf = shot.get("route_from")
        if rf and ctx.ents.get(rf):
            a_ent = ctx.ents[rf]
            a = self._point_of(a_ent)
            b = self.point or (self.target[0], self.target[1])
            if a:
                self.route = (a, b)
                x0, x1 = sorted([a[0], b[0]])
                y0, y1 = sorted([a[1], b[1]])
                self.target = maps.fit_bbox((x0, y0, x1, y1), W, H, fill=0.55)
        if shot.get("role") == "opening" or prev_cam is None and shot["id"] == 0:
            zs = max(maps.min_zoom(W, H), self.target[2] - 3)
            self.start_cam = (self.target[0], self.target[1], min(zs, self.target[2]))
            self.t_fly = min(3.2, self.dur * 0.6)
        elif shot.get("transition") == "fly" and prev_cam is not None:
            self.start_cam = prev_cam
            self.t_fly = min(2.4, self.dur * 0.6)
        else:
            self.start_cam = wide
            self.t_fly = min(2.0, self.dur * 0.55)
        self.drift = 0.18 if self.dur > 3 else 0.08
        self.media = (shot.get("media") or [None])[0]
        self.card = None
        if self.media and self.media.get("img") is not None and self.point:
            cw = int(ctx.W * (0.5 if ctx.portrait else 0.26))
            ch = int(cw * 0.68)
            self.card = gx.photo_card(self.media["img"], cw, ch, radius=int(22 * ctx.u), border=int(8 * ctx.u))

    def _point_of(self, ent):
        if ent.get("lat") is not None:
            return maps.lonlat_to_xy(ent["lon"], ent["lat"])
        rec = maps.countries().get(ent["qid"])
        return rec["label"] if rec else None

    def cam(self, t):
        if t < self.t_fly:
            c = maps.fly(self.start_cam, self.target, gx.smoother(t / self.t_fly), self.ctx.W, self.ctx.H)
        else:
            c = self.target
        k = max(0.0, t - self.t_fly * 0.6) / max(1.0, self.dur)
        z = c[2] + self.drift * k
        hh = self.ctx.H / 2 / (maps.TILE * 2 ** z)  # keep the view inside the map vertically
        y = min(max(c[1], hh), 1 - hh) if hh < 0.5 else 0.5
        return (c[0], y, z)

    def end_cam(self):
        return self.cam(self.dur)

    def prefetch(self):
        cams = [self.cam(t) for t in np.linspace(0, self.dur, max(2, int(self.dur * 6)))]
        maps.prefetch_path(cams, self.ctx.W, self.ctx.H)

    def background(self, t, dark=0.82, dim=1.0, labels=True):
        ctx = self.ctx
        W, H = ctx.W, ctx.H
        cam = self.cam(t)
        f = maps.grade(maps.base_layer(cam, W, H), dark)
        maps.draw_borders(f, cam, W, H, 0.28)
        hl_t = t - self.t_fly * 0.55
        if self.country:
            p = gx.ease_in_out(hl_t / 1.3) if hl_t > 0 else 0
            strength = 0.55 if self.point else 1.0
            maps.highlight(f, cam, W, H, self.country, ctx.color(self.country), fill=p * strength,
                           border=p, dim_outside=p * dim)
        if self.route:
            rp = gx.ease_in_out((t - self.t_fly * 0.7) / 1.6)
            if rp > 0:
                maps.route(f, cam, W, H, self.route[0], self.route[1], rp)
        if labels:
            self._labels(f, cam, t, hl_t)
        return f

    def _labels(self, f, cam, t, hl_t):
        ctx = self.ctx
        W, H = ctx.W, ctx.H
        if self.point:
            sx, sy = maps.to_screen(np.array([self.point]), cam, W, H)[0]
            pt = t - self.t_fly * 0.8
            if pt > 0:
                maps.pin(f, sx, sy, pt, ctx.color(self.country or "", "#e53935"), ctx.u)
                name = label_name(self.focus_ent).upper()
                spr = ctx.sprite(("city", name), lambda: gx.pill(name, int(46 * ctx.u), accent="#e53935"))
                op = min(1.0, pt / 0.4)
                gx.blit(f, spr, sx + 26 * ctx.u, sy - spr.shape[0] / 2 - 4 * pt ** 0.3, op)
        elif self.country and hl_t > 0.6:
            rec = maps.countries()[self.country]
            ent = ctx.ents.get(self.country) or {"en": rec["name"], "kind": "country"}
            name = (label_name(ent) or rec["name"]).upper()
            lx, ly = maps.to_screen(np.array([rec["label"]]), cam, W, H)[0]
            lx, ly = min(max(lx, W * 0.25), W * 0.75), min(max(ly, H * 0.2), H * 0.82)
            spr = ctx.sprite(("country", name), lambda: gx.text_sprite(
                name, int(84 * ctx.u), "black", "#ffffff", spacing=0.12, stroke=0))
            lt = hl_t - 0.6
            gx.blit_center(f, spr, lx, ly + 20 * (1 - gx.ease_out_cubic(lt / 0.6)),
                           min(1.0, lt / 0.5), 0.9 + 0.1 * gx.ease_out_cubic(lt / 0.6))

    def frame(self, t):
        f = self.background(t)
        if self.card is not None:
            ct = t - max(0.8, self.t_fly * 0.9)
            if ct > 0:
                ctx = self.ctx
                e = gx.ease_out_back(ct / 0.6)
                cx = ctx.W * (0.5 if ctx.portrait else 0.78)
                cy = ctx.H * (0.78 if ctx.portrait else 0.7) + (1 - e) * ctx.H * 0.15
                gx.blit_center(f, self.card, cx, cy, min(1.0, ct / 0.3), 0.8 + 0.2 * e,
                               -3 + 1.2 * math.sin(t * 0.7))
                draw_credit(ctx, f, "Foto: " + media_credit(self.media))
        return f


# ------------------------------------------------------------------ portrait shot

class PortraitShot:
    """Floating portrait card of a real person over a map of their country."""

    def __init__(self, ctx, shot, prev_cam):
        self.ctx, self.shot = ctx, shot
        self.dur = shot["end"] - shot["start"]
        qid = shot["entities"][0]
        self.ent = ctx.ents.get(qid, {})
        bg_shot = dict(shot, focus=ctx.country_of(qid) or shot.get("focus"), transition="whip", role=None,
                       media=None, route_from=None)
        self.bg = MapShot(ctx, bg_shot, None)
        self.bg.t_fly = 0.01
        self.bg.start_cam = self.bg.target
        self.bg.target = (self.bg.target[0], self.bg.target[1], self.bg.target[2] + 0.3)
        self.media = (shot.get("media") or [None])[0]
        W = ctx.W
        cw = int(W * (0.62 if ctx.portrait else 0.27))
        ch = int(cw * 1.28)
        self.card = None
        if self.media and self.media.get("img") is not None:
            img = self.media["img"]
            self.card = gx.photo_card(img, cw, ch, radius=int(30 * ctx.u), border=int(10 * ctx.u),
                                      focus=gx.face_focus(img))
        years = ""
        if self.ent.get("born"):
            years = f"{self.ent['born']}–{self.ent['died']}" if self.ent.get("died") else f"{self.ent['born']}"
        self.pill = name_pill(ctx, self.ent.get("en", ""), sub=years or None)
        self.angle0 = -4 if shot["id"] % 2 else 4

    def prefetch(self):
        self.bg.prefetch()

    def end_cam(self):
        return None

    def frame(self, t):
        ctx = self.ctx
        f = self.bg.background(t, dark=0.62, labels=False)
        f = cv2.GaussianBlur(f, (0, 0), 2.2 * ctx.u)
        cx = ctx.W * (0.5 if ctx.portrait else 0.36)
        cy = ctx.H * (0.43 if ctx.portrait else 0.47)
        e = gx.ease_out_back(t / 0.65)
        out = max(0.0, (t - (self.dur - 0.3)) / 0.3)
        if self.card is not None:
            ang = self.angle0 * (1 - gx.ease_out_cubic(t / 0.8)) + (1.5 if self.angle0 > 0 else -1.5) \
                + 0.8 * math.sin(t * 0.8)
            y = cy + (1 - e) * ctx.H * 0.35 + 8 * ctx.u * math.sin(t * 1.1)
            gx.blit_center(f, self.card, cx, y, min(1.0, t / 0.25) * (1 - out),
                           (0.75 + 0.25 * e) * (1 + 0.025 * t / max(1, self.dur)), ang)
            py = cy + self.card.shape[0] * 0.5 - 10 * ctx.u
        else:
            py = cy
        pt = t - 0.3
        if pt > 0:
            pe = gx.ease_out_cubic(pt / 0.5)
            px = cx if ctx.portrait else ctx.W * 0.68
            if not ctx.portrait:
                py = ctx.H * 0.5
            gx.blit_center(f, self.pill, px - (1 - pe) * 120 * ctx.u, py, min(1.0, pt / 0.3) * (1 - out))
        draw_credit(ctx, f, "Foto: " + media_credit(self.media) if self.media else "")
        return f


# ------------------------------------------------------------------ photo shot

class PhotoShot:
    """A real photo with slow Ken Burns motion; layered over its own blurred copy."""

    def __init__(self, ctx, shot, prev_cam):
        self.ctx, self.shot = ctx, shot
        self.dur = shot["end"] - shot["start"]
        qid = shot["entities"][0]
        self.ent = ctx.ents.get(qid, {})
        media = [m for m in (shot.get("media") or []) if m.get("img") is not None]
        photos = [m for m in media if m.get("role") != "logo"]
        logos = [m for m in media if m.get("role") == "logo"]
        idx = shot.get("variant", 0) + shot.get("pick", 0)
        self.media = photos[idx % len(photos)] if photos else None
        self.logo = logos[0] if logos else None
        self.fallback = None
        if self.media is None:
            # No photo of this subject: show where it is from instead of a random picture.
            self.fallback = MapShot(ctx, dict(shot, type="map", focus=ctx.country_of(qid) or shot.get("focus")),
                                    prev_cam)
        W, H = ctx.W, ctx.H
        self.pill = name_pill(ctx, self.ent.get("en", ""))
        self.zoom_in = shot["id"] % 2 == 0
        if self.media:
            img = self.media["img"]
            ar_img = img.shape[1] / img.shape[0]
            ar_frame = W / H
            self.full = abs(math.log(ar_img / ar_frame)) < 0.35
            big = gx.cover(img, int(W * 1.2), int(H * 1.2))
            self.big = big
            if not self.full:
                bg = gx.cover(img, W // 4, H // 4)
                bg = cv2.GaussianBlur(bg, (0, 0), 6)
                self.bg = (cv2.resize(bg, (W, H)) * 0.45).astype(np.uint8)
                cw = int(W * (0.9 if ctx.portrait else 0.62))
                ch = int(min(cw / ar_img, H * (0.5 if ctx.portrait else 0.72)))
                self.card = gx.photo_card(img, cw, ch, radius=int(26 * ctx.u))
        if self.logo is not None:
            li = self.logo["img"]
            s = int((110 if shot.get("stats") else 140) * ctx.u)
            lw = int(min(s * 2.2, s * li.shape[1] / li.shape[0]))
            pad = int(16 * ctx.u)
            canvas = np.full((s + 2 * pad, lw + 2 * pad, 3), 255, np.uint8)
            canvas[pad:pad + s, pad:pad + lw] = cv2.resize(li, (lw, s), interpolation=cv2.INTER_AREA)
            spr = np.dstack([canvas, gx.rounded_mask(canvas.shape[1], canvas.shape[0], int(18 * ctx.u))])
            self.logo_spr = gx.add_shadow(spr, 10, (0, 6), 0.5)

    def prefetch(self):
        if self.fallback:
            self.fallback.prefetch()

    def end_cam(self):
        return self.fallback.end_cam() if self.fallback else None

    def frame(self, t):
        if self.fallback:
            f = self.fallback.frame(t)
            self._pill(f, t)
            return f
        ctx = self.ctx
        W, H = ctx.W, ctx.H
        k = t / max(1.0, self.dur)
        if self.full:
            s = 1 / 1.2 * ((1.0 + 0.12 * k) if self.zoom_in else (1.12 - 0.12 * k))
            bh, bw = self.big.shape[:2]
            dx = (bw * s - W) * (0.5 + (0.08 * (k - 0.5) if self.zoom_in else -0.08 * (k - 0.5)))
            M = np.float32([[s, 0, -dx], [0, s, -(bh * s - H) * 0.45]])
            f = cv2.warpAffine(self.big, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            f = maps.grade(f, 0.95)
        else:
            s = 1.0 + 0.05 * k
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
            f = cv2.warpAffine(self.bg, M, (W, H), borderMode=cv2.BORDER_REFLECT)
            e = gx.ease_out_cubic(t / 0.6)
            gx.blit_center(f, self.card, W / 2, H * (0.46 if ctx.portrait else 0.47) + (1 - e) * 60 * ctx.u,
                           min(1.0, t / 0.2), (0.94 + 0.06 * e) * (1 + 0.03 * k))
        if self.logo is not None:
            lt = t - 0.5
            if lt > 0:
                lx = (W * 0.5 if not self.shot.get("stats") else W * 0.2) if ctx.portrait else W * 0.88
                ly = (H * (0.17 if not self.shot.get("stats") else 0.065)) if ctx.portrait else H * 0.15
                gx.blit_center(f, self.logo_spr, lx, ly, min(1.0, lt / 0.3),
                               0.8 + 0.2 * gx.ease_out_back(lt / 0.5))
        gx.apply_vignette(f, 0.35)
        self._pill(f, t)
        draw_credit(ctx, f, "Foto: " + media_credit(self.media))
        return f

    def _pill(self, f, t):
        ctx = self.ctx
        pt = t - 0.35
        if pt <= 0:
            return
        e = gx.ease_out_cubic(pt / 0.5)
        y = ctx.H * (0.8 if ctx.portrait else 0.86)
        gx.blit_center(f, self.pill, ctx.W / 2 - (1 - e) * 140 * ctx.u, y, min(1.0, pt / 0.3))


# ------------------------------------------------------------------ gallery shot

class GalleryShot:
    """Several subjects named in quick succession: cards pop in exactly as each is said."""

    def __init__(self, ctx, shot, prev_cam):
        self.ctx, self.shot = ctx, shot
        self.dur = shot["end"] - shot["start"]
        bg_shot = dict(shot, type="map", transition="whip", role=None, media=None, route_from=None)
        self.bg = MapShot(ctx, bg_shot, None)
        self.bg.t_fly = 0.01
        self.bg.start_cam = self.bg.target
        n = len(shot["entities"])
        W, H = ctx.W, ctx.H
        if ctx.portrait:
            if n == 2:
                cw, ch = int(W * 0.66), int(H * 0.3)
                pos = [(W * 0.5, H * 0.3), (W * 0.5, H * 0.66)]
            else:
                cw, ch = int(W * 0.44), int(H * 0.26)
                pos = [(W * 0.27, H * 0.3), (W * 0.73, H * 0.34), (W * 0.27, H * 0.64), (W * 0.73, H * 0.68)]
        else:
            cw = int(W * min(0.3, 0.86 / n))
            ch = int(cw * 1.15)
            pos = [(W * (0.5 + (k - (n - 1) / 2) * (cw / W + 0.03)), H * (0.44 + 0.03 * (k % 2))) for k in range(n)]
        self.items = []
        by_ent = {}
        for m in shot.get("media") or []:
            if m.get("img") is not None and m.get("role") != "logo":
                by_ent.setdefault(m.get("entity"), m)
        for k, q in enumerate(shot["entities"]):
            ent = ctx.ents.get(q, {})
            m = by_ent.get(q)
            card = None
            if m is not None:
                focus = gx.face_focus(m["img"]) if ent.get("kind") == "person" else (0.5, 0.45)
                card = gx.photo_card(m["img"], cw, ch, radius=int(24 * ctx.u), border=int(7 * ctx.u), focus=focus)
            pill = name_pill(ctx, ent.get("en", ""), size=int(40 * ctx.u))
            t0 = shot["times"][k] - shot["start"] if shot.get("times") else k * 0.8
            self.items.append({"card": card, "pill": pill, "t0": max(0.0, t0), "pos": pos[k % len(pos)],
                               "ang": (-3, 2.5, 3, -2)[k % 4], "media": m, "ch": ch})

    def prefetch(self):
        self.bg.prefetch()

    def end_cam(self):
        return None

    def frame(self, t):
        ctx = self.ctx
        f = self.bg.background(t, dark=0.6, labels=False)
        f = cv2.GaussianBlur(f, (0, 0), 1.6 * ctx.u)
        latest = None
        for it in self.items:
            lt = t - it["t0"]
            if lt <= 0:
                continue
            latest = it
            e = gx.ease_out_back(lt / 0.5)
            x, y = it["pos"]
            y += 6 * ctx.u * math.sin(t * 1.1 + it["t0"])
            if it["card"] is not None:
                gx.blit_center(f, it["card"], x, y, min(1.0, lt / 0.2), 0.6 + 0.4 * e, it["ang"] * (2 - e))
                py = y + it["ch"] * 0.5
            else:
                py = y
            gx.blit_center(f, it["pill"], x, py, min(1.0, lt / 0.25), 0.8 + 0.2 * e)
        if latest is not None and latest["media"] is not None:
            draw_credit(ctx, f, "Foto: " + media_credit(latest["media"]))
        return f


# ------------------------------------------------------------------ video shot

class VideoShot:
    """Archival footage (e.g. public-domain film on Wikimedia Commons)."""

    def __init__(self, ctx, shot, prev_cam):
        self.ctx, self.shot = ctx, shot
        self.dur = shot["end"] - shot["start"]
        self.ent = ctx.ents.get(shot["entities"][0], {})
        self.media = next(m for m in shot["media"] if m.get("role") == "video")
        W, H = ctx.W, ctx.H
        clip = self.media.get("duration", 0) or 0
        start = max(0.0, min(clip * 0.15, clip - self.dur - 0.1)) if clip else 0
        self.proc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-ss", f"{start:.2f}", "-i", self.media["path"], "-an",
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30",
             "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        self.last = np.zeros((H, W, 3), np.uint8)
        self.pill = name_pill(ctx, self.ent.get("en", ""))

    def prefetch(self):
        pass

    def end_cam(self):
        return None

    def frame(self, t):
        W, H = self.ctx.W, self.ctx.H
        buf = self.proc.stdout.read(W * H * 3) if self.proc else b""
        if len(buf) == W * H * 3:
            self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
        f = maps.grade(self.last.copy(), 0.95)
        gx.apply_vignette(f, 0.4)
        if t > 0.35:
            gx.blit_center(f, self.pill, W / 2, H * (0.8 if self.ctx.portrait else 0.86), min(1.0, (t - 0.35) / 0.3))
        draw_credit(self.ctx, f, "Video: " + media_credit(self.media))
        return f

    def close(self):
        if self.proc:
            self.proc.kill()


def make_shot(ctx, shot, prev_cam):
    kind = shot["type"]
    has_video = any(m.get("role") == "video" and m.get("path") for m in shot.get("media") or [])
    if kind == "photo" and has_video and shot.get("use_video"):
        return VideoShot(ctx, shot, prev_cam)
    if kind == "portrait" and not any(m.get("img") is not None for m in shot.get("media") or []):
        kind = "map"  # no authentic photo: show the person's country instead
        shot = dict(shot, focus=ctx.country_of(shot["entities"][0]) or shot.get("focus"))
    return {"map": MapShot, "portrait": PortraitShot, "photo": PhotoShot,
            "gallery": GalleryShot}.get(kind, MapShot)(ctx, shot, prev_cam)
