"""«Tez» style: fast-paced map documentary (as in the user's reference video).

* Hook: from frame 0 the main country is painted on the map and the camera punches in.
* One continuous map. The camera flies country to country (~1 s), pushes in slowly and
  nudges at every new card, so the picture never stands still.
* A poster-style card (2:3, rounded, shadow) enters on the exact word; the previous card
  slides up into a stack. When the story moves to another country the cards stay pinned
  to the map and shrink away with the zoom-out.
* One-word captions, big and white, synchronised to the voice.

Every frame is a pure function of time, so the video renders in parallel chunks and a
single card can be re-rendered without touching the rest.
"""

import math
import re

import cv2
import numpy as np

from . import graphics as gx
from . import maps
from .analyze import find_numbers, format_number
from .transcribe import sentences as split_sentences

PALETTE = ["#ffae00", "#a24bff", "#ffd60a", "#a11d1d", "#2b5cff", "#f08cf0", "#4c2fd6", "#1f9fff",
           "#ff5a36", "#18b37a"]
FLY = 1.05            # seconds for a flight between places
CARD_IN = 0.24        # card fade/zoom-in time
STACK_MOVE = 0.35     # previous card sliding into the stack
WORLD_WORDS = re.compile(r"^(dunyo|jahon|olam|world)", re.I)


# ------------------------------------------------------------------ planning

def build(words, duration, mentions, topic, ents):
    """Turns timed words + linked mentions into map segments, cards and captions."""
    sents = split_sentences(words)

    def sentence_end(t):
        for s in sents:
            if s["start"] - 0.01 <= t <= s["end"] + 0.01:
                return s["end"]
        return t + 2.0

    first_country = next((m["qid"] for m in mentions if m["kind"] == "country" and m["t"] < 8), None)
    home = topic or first_country
    segs = [{"start": 0.0, "kind": "country" if home else "world", "focus": home}]
    cards = []
    current_country = home

    def push(seg):
        last = segs[-1]
        if last["kind"] == seg["kind"] and last.get("focus") == seg.get("focus"):
            return
        if seg["start"] - last["start"] < 0.7 and len(segs) > 1:
            segs[-1] = dict(seg, start=last["start"])
        else:
            segs.append(seg)

    events = [("m", m["t"], m) for m in mentions]
    for w in words:
        if WORLD_WORDS.match(w["w"]):
            events.append(("world", w["s"], None))
    events.sort(key=lambda e: e[1])
    returns = []  # (time, focus) when a city/world detour goes back to the country
    for kind, t, m in events:
        while returns and returns[0][0] <= t:
            rt, rf = returns.pop(0)
            push({"start": rt, "kind": "country", "focus": rf})
        if kind == "world":
            push({"start": max(0.0, t - 0.15), "kind": "world", "focus": current_country})
            returns = [(sentence_end(t), current_country)]
            continue
        if m["kind"] == "country" and m["qid"] in maps.countries():
            current_country = m["qid"]
            push({"start": max(0.0, t - 0.1), "kind": "country", "focus": m["qid"]})
            returns = []
        elif m["kind"] == "place" and m.get("lat") is not None:
            push({"start": max(0.0, t - 0.1), "kind": "place", "focus": m["qid"],
                  "country": m.get("country") if m.get("country") in maps.countries() else current_country})
            returns = [(sentence_end(t), current_country)]
            if m.get("image"):
                cards.append({"t": t, "qid": m["qid"], "kind": "photo"})
        else:
            cards.append({"t": t, "qid": m["qid"], "kind": "photo"})
    for rt, rf in returns:
        if rt < duration - 0.5:
            push({"start": rt, "kind": "country", "focus": rf})
    # The ending question ("Keyingi videoda qaysi davlat...") opens up to the world.
    for s in sents:
        if re.search(r"keyingi\s+video|qaysi\s+davlat", s["text"], re.I) and s["start"] > duration * 0.5:
            push({"start": s["start"], "kind": "question", "focus": current_country})
            break
    for n in find_numbers(words):
        if n["kind"] in ("count", "money") or n["kind"] == "year":
            cards.append({"t": n["t"], "kind": "number", "text": n["text"], "value": n["value"],
                          "label": n.get("label", ""), "num_kind": n["kind"]})
    cards.sort(key=lambda c: c["t"])
    # The same subject named again shows its next photo (never the same picture twice in a row).
    seen = {}
    for c in cards:
        if c.get("qid"):
            c["variant"] = seen.get(c["qid"], 0)
            seen[c["qid"]] = c["variant"] + 1
    # Drop cards that would flash for less than 0.5 s.
    kept = []
    for c in cards:
        if kept and c["t"] - kept[-1]["t"] < 0.45:
            if c["kind"] == "photo" and kept[-1]["kind"] == "number":
                kept[-1] = c
            continue
        kept.append(c)
    for i, s in enumerate(segs):
        s["end"] = segs[i + 1]["start"] if i + 1 < len(segs) else duration
        s["id"] = i
    colors = {}
    for s in segs:
        for q in (s.get("focus"), s.get("country")):
            if q in maps.countries() and q not in colors:
                colors[q] = PALETTE[len(colors) % len(PALETTE)]
    return {"segments": segs, "cards": kept, "colors": colors}


def shots_for_ui(tl, ents, duration):
    """Scene list for the interface / research step (one item per map segment and card)."""
    shots = []
    for s in tl["segments"]:
        f = s.get("focus")
        shots.append({"start": s["start"], "end": s["end"], "type": "map", "entities": [f] if f else [],
                      "focus": f, "seg": s["id"]})
    for k, c in enumerate(tl["cards"]):
        nxt = tl["cards"][k + 1]["t"] if k + 1 < len(tl["cards"]) else duration
        shots.append({"start": c["t"], "end": max(c["t"] + 0.6, nxt), "type": "card" if c["kind"] == "photo" else "number",
                      "entities": [c["qid"]] if c.get("qid") else [], "card": k, "variant": c.get("variant", 0),
                      "stats": [{"text": c["text"]}] if c["kind"] == "number" else []})
    shots.sort(key=lambda s: (s["start"], s["type"] != "map"))
    for i, s in enumerate(shots):
        s["id"] = i
    return shots


# ------------------------------------------------------------------ rendering

class Timeline:
    def __init__(self, plan, W, H, words, show_captions=True):
        self.W, self.H = W, H
        self.u = min(W, H) / 1080.0
        self.portrait = H > W
        self.ents = plan["entities"]
        self.tl = plan["timeline"]
        self.colors = self.tl["colors"]
        self.words = words if show_captions else []
        self.segs = self.tl["segments"]
        self._cams()
        self.cards = []
        media = {}
        for s in plan["shots"]:
            if s["type"] == "card" and s.get("media"):
                media[s["card"]] = [m for m in s["media"] if m.get("img") is not None and m.get("role") != "logo"] or \
                    [m for m in s["media"] if m.get("img") is not None]
        for k, c in enumerate(self.tl["cards"]):
            spr = None
            if c["kind"] == "photo":
                ms = media.get(k) or []
                if ms:
                    spr = self._photo_card(ms[0]["img"], self.ents.get(c["qid"], {}).get("kind") == "person")
            else:
                spr = self._number_card(c)
            if spr is not None:
                self.cards.append(dict(c, spr=spr, seg=self.seg_index(c["t"])))
        for i, c in enumerate(self.cards):
            c["idx"] = sum(1 for d in self.cards[:i] if d["seg"] == c["seg"])
        self.cache = {}

    # ---------------------------------------------------------- camera
    def _target(self, seg):
        W, H = self.W, self.H
        f = seg.get("focus")
        if seg["kind"] == "place":
            e = self.ents.get(f, {})
            x, y = maps.lonlat_to_xy(e["lon"], e["lat"])
            return (x, y, 7.6)
        rec = maps.countries().get(f) if f else None
        if seg["kind"] in ("question", "world") and rec is not None:
            lon = rec["label"][0] * 360.0 - 180.0 if rec else 15.0
            x, y = maps.lonlat_to_xy(lon, 33.0)
            return (x, y, maps.min_zoom(W, H) + (0.7 if seg["kind"] == "question" else 0.45))
        if seg["kind"] == "world" or rec is None:
            x, y = rec["label"] if rec else (0.5, 0.4)
            return (x, y, maps.min_zoom(W, H) + 0.15)
        return maps.fit_bbox(rec["bbox"], W, H, fill=0.95)

    def _cams(self):
        self.targets = [self._target(s) for s in self.segs]
        t0 = self.targets[0]
        self.start_cam = (t0[0], t0[1], max(maps.min_zoom(self.W, self.H), t0[2] - 1.5))

    def seg_index(self, t):
        i = 0
        for k, s in enumerate(self.segs):
            if s["start"] <= t:
                i = k
        return i

    def _hold(self, i, t):
        """Camera while staying on segment i: slow push-in plus a nudge per card."""
        seg = self.segs[i]
        x, y, z = self.targets[i]
        since = max(0.0, t - seg["start"] - FLY)
        if seg["kind"] in ("world", "question"):
            return (x + 0.012 * since, y, z + min(0.25, 0.04 * since))  # slow drift across the globe
        z += min(0.4, 0.07 * since)
        view = self.W / (maps.TILE * 2 ** z)
        k = 0
        for c in self.tl["cards"]:
            if seg["start"] <= c["t"] <= t and c["t"] < seg["end"]:
                e = gx.smoother((t - c["t"]) / 0.7)
                sign = 1 if k % 2 == 0 else -1
                x += sign * 0.035 * view * e
                y += -sign * 0.02 * view * e
                z += (0.06 if k % 2 == 0 else -0.04) * e
                k += 1
        return (x, y, z)

    def cam(self, t):
        i = self.seg_index(t)
        seg = self.segs[i]
        if i == 0:
            e = gx.smoother(t / 1.15)
            c0, c1 = self.start_cam, self._hold(0, t)
            c = maps.fly(c0, c1, e, self.W, self.H) if e < 1 else c1
        else:
            fly = min(FLY, max(0.4, seg["end"] - seg["start"] - 0.2))
            if t < seg["start"] + fly:
                prev = self._hold(i - 1, seg["start"])
                c = maps.fly(prev, self._hold(i, t), gx.smoother((t - seg["start"]) / fly), self.W, self.H)
            else:
                c = self._hold(i, t)
        z = c[2]
        hh = self.H / 2 / (maps.TILE * 2 ** z)
        y = min(max(c[1], hh), 1 - hh) if hh < 0.5 else 0.5
        return (c[0], y, z)

    def all_cams(self, step=0.2, t_end=None):
        t_end = t_end or self.segs[-1]["end"]
        return [self.cam(t) for t in np.arange(0, t_end + step, step)]

    # ---------------------------------------------------------- sprites
    def _card_size(self):
        if self.portrait:
            w = int(self.W * 0.56)
        else:
            w = int(self.H * 0.4)
        return w, int(w * 1.48)

    def _photo_card(self, img, person):
        w, h = self._card_size()
        focus = gx.face_focus(img) if person else (0.5, 0.45)
        return gx.photo_card(img, w, h, radius=int(26 * self.u), border=0, focus=focus)

    def _number_card(self, c):
        num = gx.text_sprite(c["text"].upper(), int(104 * self.u), "black", "#ffffff", shadow=False)
        w = max(int(self._card_size()[0] * 1.1), num.shape[1] + int(40 * self.u))
        w = min(w, int(self.W * 0.92))
        h = int(num.shape[0] + 50 * self.u)
        col = self.colors.get(self.segs[self.seg_index(c["t"])].get("focus"), "#ffae00")
        top = np.array(gx.hex_bgr(col), np.float32)
        grad = np.linspace(1.0, 0.55, h)[:, None, None] * top
        img = np.broadcast_to(grad, (h, w, 3)).astype(np.uint8).copy()
        card = np.dstack([img, gx.rounded_mask(w, h, int(26 * self.u))])
        gx.blit_onto_sprite(card, num[:min(h, num.shape[0]), :min(w, num.shape[1])],
                            max(0, (w - num.shape[1]) // 2), max(0, (h - num.shape[0]) // 2))
        return gx.add_shadow(card, blur=max(10, w // 30), offset=(0, max(8, w // 45)), opacity=0.6)

    # ---------------------------------------------------------- frame
    def _stack_pos(self, level, side):
        W, H = self.W, self.H
        if self.portrait:
            main = (0.5 * W, 0.43 * H)
            l1 = ((0.27 if side == 0 else 0.73) * W, 0.13 * H)
            l2 = ((0.12 if side == 0 else 0.88) * W, -0.02 * H)
        else:
            main = (0.5 * W, 0.45 * H)
            l1 = ((0.24 if side == 0 else 0.76) * W, 0.32 * H)
            l2 = ((0.07 if side == 0 else 0.93) * W, 0.2 * H)
        return [(main, 1.0, 1.0), (l1, 0.74, 1.0), (l2, 0.58, 0.0)][min(level, 2)]

    def _draw_cards(self, f, t, cam):
        i = self.seg_index(t)
        for c in self.cards:
            if c["t"] > t:
                continue
            same = [d for d in self.cards if d["seg"] == c["seg"]]
            newer = [d for d in same if d["t"] > c["t"] and d["t"] <= t]
            level = len(newer)
            if level >= 3:
                continue
            side = c["idx"] % 2
            (px, py), sc, op = self._stack_pos(level, side)
            if level >= 1:
                e = gx.ease_in_out((t - newer[-1]["t"]) / STACK_MOVE)
                (qx, qy), qs, qo = self._stack_pos(level - 1, side)
                px, py = qx + (px - qx) * e, qy + (py - qy) * e
                sc, op = qs + (sc - qs) * e, qo + (op - qo) * e
            lt = t - c["t"]
            a = min(1.0, lt / CARD_IN) * op
            sc *= 1.12 - 0.12 * gx.ease_out_cubic(lt / 0.3)
            py += 5 * self.u * math.sin(t * 1.3 + c["t"])
            if c["seg"] != i:
                # The story moved on: the card stays pinned to the map and shrinks away.
                s_end = self.segs[c["seg"]]["end"]
                c0 = self.cam(s_end - 1e-3)
                k = 2 ** (cam[2] - c0[2])
                ws = maps.TILE * 2 ** c0[2]
                mx, my = c0[0] + (px - self.W / 2) / ws, c0[1] + (py - self.H / 2) / ws
                (px, py), = maps.to_screen(np.array([[mx, my]]), cam, self.W, self.H)
                sc *= k
                a *= max(0.0, 1 - (t - s_end) / 0.8)
                if a <= 0.01 or sc < 0.05:
                    continue
            gx.blit_center(f, c["spr"], px, py, a, sc)

    def _caption(self, f, t):
        if not self.words:
            return
        cur = None
        for k, w in enumerate(self.words):
            nxt = self.words[k + 1]["s"] if k + 1 < len(self.words) else w["e"] + 0.5
            if w["s"] <= t < max(w["e"] + 0.15, min(nxt, w["e"] + 0.6)):
                cur = w
        if cur is None:
            return
        key = ("cap", cur["w"])
        if key not in self.cache:
            size = int(76 * self.u)
            self.cache[key] = gx.text_sprite(cur["w"], size, "black", "#ffffff", stroke=max(3, int(5 * self.u)),
                                             stroke_color="#111111", shadow=True)
        lt = t - cur["s"]
        sc = 1.0 + 0.12 * (1 - gx.ease_out_cubic(lt / 0.12))
        y = self.H * (0.75 if self.portrait else 0.85)
        gx.blit_center(f, self.cache[key], self.W / 2, y, 1.0, sc)

    def frame(self, t):
        W, H = self.W, self.H
        cam = self.cam(t)
        f = maps.brighten(maps.base_layer(cam, W, H))
        i = self.seg_index(t)
        seg = self.segs[i]
        # Country fills: the current one fades in on arrival, the previous one fades out.
        fills = {}
        cur_c = seg.get("country") if seg["kind"] == "place" else seg.get("focus")
        if cur_c in maps.countries():
            if i == 0:
                a = 1.0
            else:
                a = gx.ease_in_out((t - seg["start"] - FLY * 0.55) / 0.35)
                prev = self.segs[i - 1]
                prev_c = prev.get("country") if prev["kind"] == "place" else prev.get("focus")
                if prev_c == cur_c:
                    a = 1.0
            fills[cur_c] = a * (0.55 if seg["kind"] == "place" else 1.0)
        if i > 0:
            prev = self.segs[i - 1]
            prev_c = prev.get("country") if prev["kind"] == "place" else prev.get("focus")
            if prev_c in maps.countries() and prev_c != cur_c:
                fills[prev_c] = max(fills.get(prev_c, 0), 1 - gx.ease_in_out((t - seg["start"]) / 0.45))
        for q, a in fills.items():
            maps.fill_flat(f, cam, W, H, q, self.colors.get(q, PALETTE[0]), a, a, self.u)
        if seg["kind"] == "place":
            e = self.ents.get(seg["focus"], {})
            pt = maps.lonlat_to_xy(e["lon"], e["lat"])
            (sx, sy), = maps.to_screen(np.array([pt]), cam, W, H)
            lt = t - seg["start"] - FLY * 0.7
            if lt > 0:
                maps.pin(f, sx, sy, lt, self.colors.get(cur_c, "#ff3b30"), self.u)
        if seg["kind"] == "question":
            self._question(f, t, cam, seg)
        self._draw_cards(f, t, cam)
        if seg["kind"] == "world" and seg["start"] > 3:
            self._recap(f, t, seg)
        self._caption(f, t)
        return f

    QUESTION = ["Q142", "Q43", "Q183", "Q79", "Q38", "Q794", "Q29", "Q1033", "Q232", "Q851", "Q145",
                "Q159", "Q265", "Q148"]

    def _question(self, f, t, cam, seg):
        """'Which country next?': other countries light up one after another."""
        shown = set(self.colors)
        cands = [q for q in self.QUESTION if q not in shown and q in maps.countries()]
        lt = t - seg["start"] - FLY * 0.6
        if lt <= 0 or not cands:
            return
        k = int(lt / 0.55)
        ph = (lt % 0.55) / 0.55
        q = cands[k % len(cands)]
        a = math.sin(math.pi * min(1.0, ph * 1.15))
        maps.fill_flat(f, cam, self.W, self.H, q, PALETTE[(k + 1) % len(PALETTE)], a, a, self.u)

    def _recap(self, f, t, seg):
        """Back on the globe: everything the story mentioned returns as small cards."""
        done = [c for c in self.cards if c["kind"] == "photo" and c["t"] < seg["start"]]
        if len(done) < 3:
            return
        lt = t - seg["start"] - 0.5
        n = len(done)
        R = min(self.W, self.H) * 0.36
        for k, c in enumerate(done):
            ct = lt - k * 0.13
            if ct <= 0:
                continue
            ang = -math.pi / 2 + 2 * math.pi * k / n + 0.08 * t
            px = self.W / 2 + R * math.cos(ang)
            py = self.H * 0.45 + R * 1.25 * math.sin(ang)
            e = gx.ease_out_back(ct / 0.35)
            gx.blit_center(f, c["spr"], px, py, min(1.0, ct / 0.15), 0.42 * e)


def events_for_sound(plan):
    """(kind, time) list for the sound designer."""
    tl = plan["timeline"]
    ev = [("impact", 0.02), ("riser", 0.0)]
    for s in tl["segments"][1:]:
        ev.append(("whoosh_long", s["start"] - 0.05))
    for c in tl["cards"]:
        ev.append(("pop", c["t"]))
        ev.append(("whoosh", c["t"] - 0.18))
        if c["kind"] == "number":
            ev.append(("ticks", c["t"]))
    return ev
