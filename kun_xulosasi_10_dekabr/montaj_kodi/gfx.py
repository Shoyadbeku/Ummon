"""Motion graphics compositor: reads the base edit, draws news graphics, writes frames."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from edl import S, LT, NAMES, CARDS, MAPS, TICKER, FLASH, END, CREDITS

R = "/tmp/claude-0/s/833341996307/scratchpad"
FPS, W, H = 25, 1920, 1080
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(FD + f"Inter-{w}.otf", s)
    return _fc[k]

RED = (214, 32, 46); NAVY = (10, 20, 38); NAVY2 = (18, 36, 66); WHITE = (255, 255, 255)
GOLD = (245, 186, 40); GREY = (190, 198, 212); CYAN = (60, 170, 255)
BRAND = "SADO STUDIO"

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def tw(d, txt, f): return d.textbbox((0, 0), txt, font=f)[2]

def wrap(txt, f, maxw):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def layer_alpha(img, a):
    if a >= 1: return img
    im = img.copy(); al = im.getchannel("A").point(lambda v: int(v * a)); im.putalpha(al); return im

# ---------- static elements (cached) ----------
def make_bug():
    im = Image.new("RGBA", (420, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 14, 64], fill=RED)
    d.rectangle([14, 0, 420, 64], fill=(*NAVY, 215))
    d.text((32, 6), BRAND, font=F("Black", 26), fill=WHITE)
    d.text((32, 36), "KUN XULOSASI · 10.12.2026", font=F("SemiBold", 17), fill=GREY)
    return im

def make_ticker():
    f = F("SemiBold", 25); sep = "   ●   "
    txt = sep.join(TICKER) + sep
    d = ImageDraw.Draw(Image.new("L", (1, 1))); w = tw(d, txt, f)
    im = Image.new("RGBA", (w * 2, 46), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for k in range(2): dd.text((k * w, 8), txt, font=f, fill=WHITE)
    return im, w

def make_ticker_frame():
    im = Image.new("RGBA", (W, 46), (*NAVY, 235)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 210, 46], fill=RED)
    d.text((22, 9), "YANGILIKLAR", font=F("ExtraBold", 23), fill=WHITE)
    return im

def make_lt(tag, text):
    ft, fh = F("ExtraBold", 24), F("Bold", 40)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    lines = wrap(text, fh, 1180)
    wt = tw(d, tag, ft) + 36
    ww = max(tw(d, l, fh) for l in lines) + 60
    hh = 30 + 52 * len(lines)
    im = Image.new("RGBA", (max(ww, wt) + 10, 44 + hh), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rectangle([0, 0, wt, 42], fill=RED); dd.text((18, 8), tag, font=ft, fill=WHITE)
    dd.rectangle([0, 44, ww, 44 + hh], fill=(*WHITE, 245))
    dd.rectangle([0, 44, 8, 44 + hh], fill=RED)
    for i, l in enumerate(lines): dd.text((30, 44 + 14 + 52 * i), l, font=fh, fill=NAVY)
    return im

def make_name(name, role):
    fn, fr = F("ExtraBold", 38), F("Medium", 26)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = max(tw(d, name, fn), tw(d, role, fr)) + 60
    im = Image.new("RGBA", (w, 104), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rectangle([0, 0, w, 58], fill=(*NAVY, 235)); dd.rectangle([0, 0, 8, 104], fill=GOLD)
    dd.text((26, 8), name, font=fn, fill=WHITE)
    dd.rectangle([0, 58, w, 104], fill=(*WHITE, 240)); dd.text((26, 64), role, font=fr, fill=NAVY)
    return im

def make_credit(txt):
    f = F("SemiBold", 21); d = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = tw(d, txt, f) + 28
    im = Image.new("RGBA", (w, 34), (0, 0, 0, 150)); ImageDraw.Draw(im).text((14, 5), txt, font=f, fill=(235, 235, 235))
    return im

def make_tag(txt):
    f = F("Bold", 20); d = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = tw(d, txt, f) + 26
    im = Image.new("RGBA", (w, 32), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rectangle([0, 0, w, 32], fill=(255, 255, 255, 225)); dd.text((13, 4), txt, font=f, fill=NAVY)
    return im

# ---------- cards ----------
def panel(w, h):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(h):  # vertical gradient
        c = tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * y / h) for i in range(3))
        d.line([(0, y), (w, y)], fill=(*c, 232))
    d.rectangle([0, 0, w, 8], fill=RED)
    return im

def card_layers(kind, dt):
    """Return list of (image, (x,y), delay) layers for a card."""
    L = []
    def txt(s, f, fill=WHITE):
        d = ImageDraw.Draw(Image.new("L", (1, 1))); bb = d.textbbox((0, 0), s, font=f)
        im = Image.new("RGBA", (bb[2] + 8, bb[3] + 12), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), s, font=f, fill=fill)
        return im
    def centered(im, y, delay): L.append((im, ((W - im.width) // 2, y), delay))
    if kind == "intro":
        centered(panel(1300, 470), 260, 0)
        centered(txt("KUN XULOSASI", F("Black", 120)), 330, 0.15)
        centered(txt("10-dekabr, 2026 · Payshanba", F("SemiBold", 46), GOLD), 480, 0.35)
        centered(txt("Isroil  ·  Fors ko‘rfazi  ·  Ukraina  ·  O‘zbekiston  ·  Iqtisodiyot  ·  Sport", F("Medium", 32), GREY), 580, 0.6)
    elif kind == "section":
        centered(panel(1100, 300), 340, 0)
        centered(txt(dt["title"], F("Black", 110)), 380, 0.12)
        centered(txt(dt["sub"], F("SemiBold", 44), GOLD), 520, 0.3)
    elif kind == "stat":
        rows = dt.get("rows"); h = 560 if rows or dt.get("big") else 420
        y0 = (H - h) // 2 - 30
        centered(panel(1240, h), y0, 0)
        centered(txt(dt["kicker"], F("Bold", 30), GOLD), y0 + 40, 0.1)
        centered(txt(dt["title"], F("ExtraBold", 62)), y0 + 90, 0.2)
        if dt.get("big"):
            centered(txt(dt["big"], F("Black", 170)), y0 + 190, 0.35)
            centered(txt(dt["sub"], F("Medium", 38), GREY), y0 + 420, 0.55)
        if rows:
            for i, (a, b) in enumerate(rows):
                y = y0 + 210 + i * 140
                ia, ib = txt(a, F("Black", 100), WHITE), txt(b, F("Medium", 40), GREY)
                tot = ia.width + 40 + ib.width; x = (W - tot) // 2
                L.append((ia, (x, y), 0.35 + 0.25 * i)); L.append((ib, (x + ia.width + 40, y + 46), 0.45 + 0.25 * i))
        if dt.get("foot"):
            centered(txt(dt["foot"], F("SemiBold", 30), (255, 140, 140)), y0 + h - 60, 0.9)
    elif kind == "quote":
        lines = wrap(dt["text"], F("Bold", 64), 1300)
        h = 250 + 84 * len(lines); y0 = (H - h) // 2 - 30
        centered(panel(1440, h), y0, 0)
        centered(txt(dt["kicker"], F("Bold", 32), GOLD), y0 + 44, 0.1)
        for i, l in enumerate(lines): centered(txt(l, F("Bold", 64)), y0 + 110 + 84 * i, 0.2 + 0.12 * i)
        centered(txt(dt["src"], F("Medium", 30), GREY), y0 + h - 70, 0.5)
    elif kind == "vote":
        y0 = 230; centered(panel(1240, 560), y0, 0)
        centered(txt(dt["kicker"], F("Bold", 30), GOLD), y0 + 40, 0.1)
        centered(txt(dt["title"], F("ExtraBold", 60)), y0 + 88, 0.2)
        for j, ((num, lab), x, col) in enumerate([(dt["a"], 520, CYAN), (dt["b"], 1060, RED)]):
            L.append((txt(num, F("Black", 160), col), (x, y0 + 180), 0.35 + 0.15 * j))
            L.append((txt(lab, F("Bold", 36), GREY), (x + 10, y0 + 375), 0.45 + 0.15 * j))
        centered(txt(dt["need"], F("SemiBold", 38), WHITE), y0 + 470, 0.8)
    elif kind == "score":
        y0 = 220; centered(panel(1380, 600), y0, 0)
        centered(txt(dt["kicker"], F("Bold", 30), GOLD), y0 + 40, 0.1)
        (na, sa), (nb, sb) = dt["a"], dt["b"]
        L.append((txt(na, F("ExtraBold", 58)), (360, y0 + 130), 0.2))
        ib = txt(nb, F("ExtraBold", 58)); L.append((ib, (1560 - ib.width, y0 + 130), 0.25))
        L.append((txt(sa, F("Black", 190), GOLD), (690, y0 + 190), 0.4))
        L.append((txt(":", F("Black", 150)), (930, y0 + 210), 0.45))
        L.append((txt(sb, F("Black", 190)), (1110, y0 + 190), 0.5))
        centered(txt(dt["foot"], F("Bold", 38)), y0 + 440, 0.7)
        centered(txt(dt["note"], F("Medium", 32), GREY), y0 + 505, 0.9)
    elif kind == "point":
        y0 = 380; centered(panel(1300, 260), y0, 0)
        n = txt(dt["n"], F("Black", 150), GOLD); L.append((n, (390, y0 + 40), 0.1))
        L.append((txt(dt["text"], F("ExtraBold", 66)), (560, y0 + 88), 0.2))
    elif kind == "outro":
        centered(panel(1200, 380), 300, 0)
        centered(txt("Tomosha qilganingiz uchun rahmat!", F("ExtraBold", 66)), 360, 0.15)
        centered(txt("Keyingi yangiliklar dasturida ko‘rishguncha", F("Medium", 40), GREY), 460, 0.35)
        centered(txt(BRAND, F("Black", 58), GOLD), 545, 0.55)
    return L

# ---------- maps ----------
GEO = None
def load_geo():
    global GEO
    if GEO is None:
        GEO = json.load(open(f"{R}/geo/ne50.geojson"))["features"]
    return GEO

def render_map(spec, scale=1.25):
    """Return (image WxH*scale, project fn)."""
    cx, cy = spec["center"]; span = spec["span"]
    MW, MH = int(W * scale), int(H * scale)
    k = math.cos(math.radians(cy))
    sx = MW / span
    def P(lon, lat):
        return ((lon - cx) * k * sx + MW / 2, -(lat - cy) * sx + MH / 2)
    im = Image.new("RGB", (MW, MH), (12, 32, 58)); d = ImageDraw.Draw(im, "RGBA")
    # subtle grid
    for g in range(-180, 181, 5):
        x, _ = P(g, cy); d.line([(x, 0), (x, MH)], fill=(255, 255, 255, 14))
        _, y = P(cx, g if -90 <= g <= 90 else 0); d.line([(0, y), (MW, y)], fill=(255, 255, 255, 14))
    for f in load_geo():
        iso = f["properties"].get("ADM0_A3") or f["properties"].get("ISO_A3")
        fill = (226, 46, 60, 235) if iso in spec["hi"] else (88, 108, 136, 255) if iso in spec.get("dim", []) else (62, 80, 106, 255)
        geom = f["geometry"]; polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            for ri, ring in enumerate(poly):
                pts = [P(lo, la) for lo, la in ring]
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
                if max(xs) < -50 or min(xs) > MW + 50 or max(ys) < -50 or min(ys) > MH + 50: continue
                d.polygon(pts, fill=fill if ri == 0 else (12, 32, 58, 255), outline=(230, 236, 245, 150))
    for name, lo, la in spec["labels"]:
        x, y = P(lo, la); f = F("ExtraBold", int(40 * scale)) if name.isupper() else F("SemiBoldItalic" if False else "Medium", int(30 * scale))
        w = tw(d, name, f); d.text((x - w / 2, y), name, font=f, fill=(255, 255, 255, 220) if name.isupper() else (170, 200, 235, 220))
    im = im.filter(ImageFilter.SMOOTH)
    return im, P

_mapcache = {}
def map_frame(name, lt, dur):
    if name not in _mapcache: _mapcache[name] = render_map(MAPS[name])
    base, P = _mapcache[name]; spec = MAPS[name]
    MW, MH = base.size
    z = 1.0 + 0.12 * ease(lt / max(dur, 0.1))   # slow push-in
    cw, ch = MW / 1.25 / z * 1.0, MH / 1.25 / z
    # focus on first point
    fx, fy = P(*(spec.get("focus") or spec["pts"][0][1:]))
    ox = min(max(fx - cw / 2 + (MW / 2 - fx) * 0.65, 0), MW - cw); oy = min(max(fy - ch / 2 + (MH / 2 - fy) * 0.65, 0), MH - ch)
    fr = base.crop((int(ox), int(oy), int(ox + cw), int(oy + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")
    s = W / cw
    d = ImageDraw.Draw(fr, "RGBA")
    def T(lon, lat):
        x, y = P(lon, lat); return ((x - ox) * s, (y - oy) * s)
    if spec.get("arrow") and lt > 0.5:
        (a0, a1) = spec["arrow"]; p0, p1 = T(*a0), T(*a1)
        q = ease((lt - 0.5) / 1.0)
        px, py = p0[0] + (p1[0] - p0[0]) * q, p0[1] + (p1[1] - p0[1]) * q
        d.line([p0, (px, py)], fill=(*GOLD, 255), width=7)
        ang = math.atan2(py - p0[1], px - p0[0])
        d.polygon([(px, py), (px - 30 * math.cos(ang - 0.45), py - 30 * math.sin(ang - 0.45)),
                   (px - 30 * math.cos(ang + 0.45), py - 30 * math.sin(ang + 0.45))], fill=(*GOLD, 255))
    for i, (lab, lo, la) in enumerate(spec["pts"]):
        a = ease((lt - 0.25 - 0.3 * i) / 0.4)
        if a <= 0: continue
        x, y = T(lo, la)
        ph = (lt * 1.2 + i * 0.3) % 1.0
        r = 14 + 46 * ph
        d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, int(200 * (1 - ph) * a)), width=4)
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(*GOLD, int(255 * a)), outline=(255, 255, 255, int(255 * a)), width=3)
        f = F("Bold", 40); w = tw(d, lab, f)
        bx, by = x + 26, y - 26
        if bx + w + 30 > W - 40: bx = x - 26 - w - 30
        d.rectangle([bx, by, bx + w + 28, by + 56], fill=(*NAVY, int(220 * a)))
        d.text((bx + 14, by + 5), lab, font=f, fill=(255, 255, 255, int(255 * a)))
    # title chip
    a = ease(lt / 0.4); ft = F("Black", 44); w = tw(d, spec["title"], ft)
    d.rectangle([90, 110, 90 + w + 50, 180], fill=(*RED, int(240 * a)))
    d.text((115, 118), spec["title"], font=ft, fill=(255, 255, 255, int(255 * a)))
    return fr

HOOK = [(0.15, 2.6, "ISROILDA HUKUMAT ALMASHISH ARAFASIDA"), (2.8, 5.5, "FORS KO‘RFAZIDA TANGLIK KUCHAYMOQDA"),
        (5.75, 9.0, "AQSH MARKAZIY BANKI STAVKANI YANA OSHIRDI"), (9.35, 13.7, "O‘ZBEKISTON TARIXIY G‘ALABAGA BIR QADAM YAQIN")]
_hook = {}
def hook_img(s):
    if s not in _hook:
        f = F("Black", 76); lines = wrap(s, f, 1500)
        im = Image.new("RGBA", (W, 110 * len(lines) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, l in enumerate(lines):
            w = tw(d, l, f); x = 110
            d.rectangle([x - 20, 10 + 110 * i, x + w + 24, 110 + 110 * i], fill=(*NAVY, 215))
            d.rectangle([x - 20, 10 + 110 * i, x - 10, 110 + 110 * i], fill=RED)
            d.text((x, 18 + 110 * i), l, font=f, fill=WHITE)
        _hook[s] = im
    return _hook[s]

# ---------- per-frame composition ----------
def comp(fr, im, x, y):
    x, y = int(x), int(y)
    if x >= W or y >= H or x + im.width <= 0 or y + im.height <= 0: return
    cx, cy = max(0, -x), max(0, -y)
    if cx or cy or x + im.width > W or y + im.height > H:
        im = im.crop((cx, cy, min(im.width, W - x), min(im.height, H - y)))
    fr.alpha_composite(im, (x + cx, y + cy))

def shot_at(t):
    cur = None
    for s in S:
        if s[0] <= t + 1e-6: cur = s
    return cur

def setup():
    bug = make_bug(); tick_strip, tick_w = make_ticker(); tick_frame = make_ticker_frame()
    lt_imgs = {i: make_lt(tg, tx) for i, (_, _, tg, tx) in enumerate(LT)}
    nm_imgs = {i: make_name(n, r) for i, (_, _, n, r) in enumerate(NAMES)}
    cards = {i: card_layers(k, d) for i, (_, _, k, d) in enumerate(CARDS)}
    cred_cache, tag_cache = {}, {}
    CTX.update(locals())

def main():
    setup()
    nframes = round(END * FPS)
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{R}/seg/list.txt",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                            "-pix_fmt", "yuv420p", f"{R}/video_gfx.mp4"], stdin=subprocess.PIPE)
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    for fi in range(nframes):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: raw = last
        last = raw
        enc.stdin.write(compose(fi, raw).convert("RGB").tobytes())
        if fi % 250 == 0: print(f"{fi/FPS:7.1f}s", flush=True)
    enc.stdin.close(); enc.wait(); dec.kill()

CTX = {}
def compose(fi, raw):
    globals().update(CTX)
    if True:
        t = fi / FPS
        sh = shot_at(t); clip = sh[1]; lt = t - sh[0]
        nxt = [s[0] for s in S if s[0] > sh[0]]; sdur = (nxt[0] if nxt else END) - sh[0]
        if clip.startswith("MAP:"):
            fr = map_frame(clip[4:], lt, sdur)
        else:
            fr = Image.frombuffer("RGB", (W, H), raw, "raw", "RGB", 0, 1).convert("RGBA")
        in_card = None
        for i, (c0, c1, k, dd) in enumerate(CARDS):
            if c0 <= t < c1: in_card = i
        # hook text
        for h0, h1, s in HOOK:
            if h0 <= t < h1:
                a = ease((t - h0) / 0.25) * (1 - ease((t - (h1 - 0.2)) / 0.2)); im = hook_img(s)
                comp(fr, layer_alpha(im, a), int(-60 * (1 - ease((t - h0) / 0.3))), 760 - im.height + 110)
        # source credit / archive tag (video shots only)
        if not clip.startswith("MAP:") and in_card is None and clip in CREDITS:
            txt = "MANBA: " + CREDITS[clip] + " / YouTube" if "YouTube" not in CREDITS[clip] else "MANBA: " + CREDITS[clip]
            if txt not in cred_cache: cred_cache[txt] = make_credit(txt)
            im = cred_cache[txt]; a = ease(lt / 0.3)
            comp(fr, layer_alpha(im, a), W - im.width - 40, H - 46 - im.height - 14)
            tg = sh[3].get("tag")
            if tg:
                if tg not in tag_cache: tag_cache[tg] = make_tag(tg)
                comp(fr, layer_alpha(tag_cache[tg], a), W - tag_cache[tg].width - 40, 100)
        if clip.startswith("MAP:"):
            ct = "XARITA: Natural Earth (public domain)"
            if ct not in cred_cache: cred_cache[ct] = make_credit(ct)
            comp(fr, cred_cache[ct], W - cred_cache[ct].width - 40, H - 46 - 34 - 14)
        # cards
        if in_card is not None:
            c0, c1, k, dd = CARDS[in_card]; ct = t - c0
            out = ease((t - (c1 - 0.25)) / 0.25) if k != "outro" else 0
            for im, (x, y), delay in cards[in_card]:
                a = ease((ct - delay) / 0.35) * (1 - out)
                if a <= 0: continue
                comp(fr, layer_alpha(im, a), x, int(y + 30 * (1 - a)))
        # lower thirds
        for i, (l0, l1, _, _) in enumerate(LT):
            if l0 <= t < l1:
                im = lt_imgs[i]; a = ease((t - l0) / 0.35); b = ease((t - (l1 - 0.3)) / 0.3)
                x = int(90 - (im.width + 100) * (1 - a) - (im.width + 100) * b)
                comp(fr, im, x, H - 46 - 40 - im.height)
        for i, (n0, n1, _, _) in enumerate(NAMES):
            if n0 <= t < n1:
                im = nm_imgs[i]; a = ease((t - n0) / 0.35) * (1 - ease((t - (n1 - 0.3)) / 0.3))
                comp(fr, layer_alpha(im, a), 90, 150)
        # persistent bug + ticker (not during hook / intro / outro)
        if 13.9 <= t < 333.6:
            a = ease((t - 13.9) / 0.6)
            comp(fr, layer_alpha(bug, a), 60, 40)
            comp(fr, layer_alpha(tick_frame, a), 0, H - 46)
            off = int((t - 13.9) * 110) % tick_w
            strip = tick_strip.crop((off, 0, off + W - 230, 46))
            comp(fr, layer_alpha(strip, a), 230, H - 46)
        # flash on section change
        for fl in FLASH:
            if fl - 0.04 <= t < fl + 0.2:
                a = 1 - ease((t - fl) / 0.2) if t >= fl else 0.6
                comp(fr, Image.new("RGBA", (W, H), (255, 255, 255, int(200 * a))), 0, 0)
        # fade in/out
        if t < 0.3 or t > END - 0.8:
            a = min(t / 0.3, (END - t) / 0.8)
            fr = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), fr, max(0, min(1, a)))
        return fr

if __name__ == "__main__":
    main()
