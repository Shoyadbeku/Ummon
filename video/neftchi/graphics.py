"""Motion graphics: jadval, xarita, soat, hisob, ochkolar, tarix timeline, iqtibos va h.k."""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFilter

from engine import (GOLD, GREY, H, NAVY, RED, W, WHITE, clamp, ease_in_out, ease_out, font, lerp,
                    text_w)

GEO = os.environ.get("GEO_DIR", "geo")


def _bg_base():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line((0, y, W, y), fill=(int(10 + 14 * k), int(16 + 12 * k), int(30 + 22 * k)))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W * 0.15, -H * 0.3, W * 0.85, H * 0.7), fill=90)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    img = Image.composite(Image.new("RGB", (W, H), (28, 52, 96)), img, glow)
    return img


BG = _bg_base()


def bg(lt):
    img = BG.copy()
    d = ImageDraw.Draw(img, "RGBA")
    off = (lt * 18) % 80
    for x in range(-80, W + 80, 80):
        d.line((x + off, 0, x + off - 200, H), fill=(255, 255, 255, 9))
    return img, d


def center(d, y, txt, f, fill):
    d.text(((W - text_w(d, txt, f)) / 2, y), txt, font=f, fill=fill)


# ---------- 1. Turnir jadvali (29-turdan oldin, manba: UZPFL) ----------
TABLE = [("1", "NEFTCHI", "28", "67-26", "64"), ("2", "PAXTAKOR", "28", "49-28", "59"),
         ("3", "NAVBAHOR", "28", "49-27", "58"), ("4", "NASAF", "28", "41-24", "48"),
         ("5", "LOKOMOTIV", "28", "46-35", "46"), ("6", "OKMK", "28", "39-36", "45"),
         ("7", "BUXORO", "29", "40-36", "44"), ("8", "QIZILQUM", "28", "26-32", "38"),
         ("9", "DINAMO", "28", "42-41", "37")]


def standings(lt, dur, focus=("NEFTCHI", "PAXTAKOR")):
    img, d = bg(lt)
    ft, fr, fb = font("Black", 54, True), font("Bold", 34), font("ExtraBold", 36)
    a = ease_out(lt / 0.5)
    center(d, 70, "SUPERLIGA 2026 · 29-TURDAN OLDIN", ft, WHITE + (int(255 * a),))
    x0, y0, rw, rh = 360, 180, 1200, 86
    hdr = font("SemiBold", 24)
    for txt, x in (("O'YIN", 1060), ("TO'P", 1230), ("OCHKO", 1420)):
        d.text((x0 + x - 360, y0 - 36), txt, font=hdr, fill=GREY + (int(220 * a),))
    for i, row in enumerate(TABLE):
        p = ease_out((lt - 0.15 - i * 0.07) / 0.4)
        if p <= 0:
            continue
        y = y0 + i * rh
        hl = row[1] in focus
        is_dyn = row[1] == "DINAMO" and "DINAMO" in focus
        base = (255, 255, 255, int(28 * p)) if not hl else (255, 255, 255, int(235 * p))
        if is_dyn:
            base = (40, 110, 220, int(230 * p))
        xs = x0 + (1 - p) * 80
        d.rounded_rectangle((xs, y, xs + rw, y + rh - 10), 8, fill=base)
        col = NAVY if hl and not is_dyn else WHITE
        al = int(255 * p)
        if row[1] == "NEFTCHI" and hl:
            d.rectangle((xs, y, xs + 12, y + rh - 10), fill=GOLD + (al,))
        d.text((xs + 34, y + 20), row[0], font=fr, fill=col + (al,))
        d.text((xs + 110, y + 18), row[1], font=fb, fill=col + (al,))
        d.text((xs + 700, y + 20), row[2], font=fr, fill=col + (al,))
        d.text((xs + 850, y + 20), row[3], font=fr, fill=col + (al,))
        d.text((xs + 1070, y + 18), row[4], font=fb, fill=col + (al,))
    if "PAXTAKOR" in focus and lt > 2.0:
        p = ease_out((lt - 2.0) / 0.5)
        f = font("ExtraBold", 40)
        txt = "FARQ: 5 OCHKO · 2 TUR QOLDI"
        tw = text_w(d, txt, f)
        d.rounded_rectangle(((W - tw) / 2 - 30, 980 - 10 + (1 - p) * 30, (W + tw) / 2 + 30, 1040 + (1 - p) * 30), 8,
                            fill=RED + (int(240 * p),))
        center(d, 978 + (1 - p) * 30, txt, f, WHITE + (int(255 * p),))
    d.text((60, H - 50), "MANBA: UZPFL (rasmiy jadval)", font=font("SemiBold", 21), fill=(255, 255, 255, 170))
    return img


# ---------- 2. Xarita: Farg'ona va Zarafshon ----------
LON0, LON1, LAT0, LAT1 = 55.0, 75.5, 36.6, 46.2
_map_cache = {}


def _proj(lon, lat, s=2.0):
    k = math.cos(math.radians(41.3))
    sx = (W * s) / ((LON1 - LON0) * k)
    x = (lon - LON0) * k * sx
    y = (LAT1 - lat) * sx
    oy = (H * s - (LAT1 - LAT0) * sx) / 2
    return x, y + oy


def _polys(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    return geom["coordinates"]


def _static_map():
    if "m" in _map_cache:
        return _map_cache["m"]
    s = 2.0
    img = BG.resize((int(W * s), int(H * s)))
    d = ImageDraw.Draw(img, "RGBA")
    ca = json.load(open(os.path.join(GEO, "ca.geojson")))
    for f in ca["features"]:
        uz = f["properties"]["ADM0_A3"] == "UZB"
        for poly in _polys(f["geometry"]):
            pts = [_proj(x, y, s) for x, y in poly[0]]
            d.polygon(pts, fill=(52, 72, 110, 255) if uz else (30, 42, 66, 255),
                      outline=(120, 150, 200, 255) if uz else (60, 76, 104, 255))
            if uz:
                d.line(pts + [pts[0]], fill=(150, 180, 230, 255), width=4)
    adm = json.load(open(os.path.join(GEO, "uzb_adm1.geojson")))
    for f in adm["features"]:
        name = f["properties"]["name"]
        fill = None
        if name == "Ferghana":
            fill = GOLD + (210,)
        elif name == "Navoi":
            fill = (90, 140, 230, 150)
        for poly in _polys(f["geometry"]):
            pts = [_proj(x, y, s) for x, y in poly[0]]
            if fill:
                d.polygon(pts, fill=fill)
            d.line(pts + [pts[0]], fill=(150, 170, 210, 90), width=2)
    fl = font("Bold", 44)
    for name, lon, lat in (("QOZOG'ISTON", 64.5, 45.3), ("TURKMANISTON", 58.6, 39.0),
                           ("TOJIKISTON", 70.2, 38.4), ("QIRG'IZISTON", 73.6, 42.0),
                           ("O'ZBEKISTON", 62.2, 42.6)):
        x, y = _proj(lon, lat, s)
        d.text((x - text_w(d, name, fl) / 2, y), name, font=fl,
               fill=(255, 255, 255, 150 if name == "O'ZBEKISTON" else 70))
    _map_cache["m"] = img
    return img


PINS = [("FARG'ONA", "«Istiqlol» stadioni", "NEFTCHI — DINAMO", 71.786, 40.386, GOLD),
        ("ZARAFSHON", "Qizilqum jamoasi uyi", "QIZILQUM — PAXTAKOR", 64.199, 41.574, (110, 160, 255))]


def uz_map(lt, dur):
    big = _static_map()
    z = lerp(1.0, 1.12, ease_in_out(lt / dur))
    cw, ch = big.width / z, big.height / z
    cx = clamp(big.width * 0.53, cw / 2, big.width - cw / 2)
    cy = clamp(big.height * 0.52, ch / 2, big.height - ch / 2)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    img = big.resize((W, H), Image.BILINEAR, box=box)
    d = ImageDraw.Draw(img, "RGBA")

    def to_screen(lon, lat):
        x, y = _proj(lon, lat, 2.0)
        return (x - box[0]) / cw * W, (y - box[1]) / ch * H

    for i, (city, sub, match, lon, lat, col) in enumerate(PINS):
        t0 = 0.4 + i * 1.3
        p = ease_out((lt - t0) / 0.5)
        if p <= 0:
            continue
        x, y = to_screen(lon, lat)
        pulse = (lt * 1.2) % 1
        r = 14 + 40 * pulse
        d.ellipse((x - r, y - r, x + r, y + r), outline=col + (int(200 * (1 - pulse) * p),), width=4)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=col + (int(255 * p),), outline=WHITE + (255,), width=4)
        # yorliq kartochka
        bx = x + 40 if i == 0 else x - 520
        by = y - 150 if i == 0 else y - 170
        bx = min(bx, W - 540)
        al = int(255 * p)
        d.line((x, y, bx + (0 if i == 0 else 480), by + 130), fill=WHITE + (al,), width=3)
        d.rounded_rectangle((bx, by, bx + 480, by + 130), 10, fill=(10, 16, 30, int(230 * p)))
        d.rectangle((bx, by, bx + 10, by + 130), fill=col + (al,))
        d.text((bx + 30, by + 14), city, font=font("Black", 40, True), fill=WHITE + (al,))
        d.text((bx + 30, by + 62), match, font=font("Bold", 26), fill=col + (al,))
        d.text((bx + 30, by + 94), sub, font=font("Medium", 22), fill=GREY + (al,))
    p = ease_out((lt - 3.0) / 0.5)
    if p > 0:
        f = font("ExtraBold", 42)
        txt = "28-NOYABR · 16:15 · BIR VAQTDA"
        tw = text_w(d, txt, f)
        d.rounded_rectangle(((W - tw) / 2 - 30, 950, (W + tw) / 2 + 30, 1020), 8, fill=RED + (int(240 * p),))
        center(d, 960, txt, f, WHITE + (int(255 * p),))
    d.text((60, 60), "XARITA: Natural Earth (public domain)", font=font("SemiBold", 20), fill=(255, 255, 255, 140))
    return img


# ---------- 3. Soat: 90:00 -> +7 ----------
def clock(lt, dur):
    img, d = bg(lt)
    f = font("Black", 260, True)
    if lt < 1.6:
        sec = int(min(lt / 1.4, 1) * 59)
        txt = f"89:{sec:02d}" if lt < 1.4 else "90:00"
    else:
        txt = "90:00"
    center(d, 300, txt, f, WHITE + (255,))
    p = ease_out((lt - 1.8) / 0.4)
    if p > 0:
        # to'rtinchi hakam taxtasi uslubi
        bw, bh = 520, 300
        x, y = (W - bw) / 2, 640 + (1 - p) * 60
        d.rounded_rectangle((x, y, x + bw, y + bh - 40), 16, fill=(20, 20, 20, int(255 * p)),
                            outline=(80, 80, 80, 255), width=6)
        fd = font("Black", 190, True)
        tw = text_w(d, "+7", fd)
        d.text(((W - tw) / 2, y + 10), "+7", font=fd, fill=(255, 60, 40, int(255 * p)))
    center(d, 180, "ASOSIY VAQT TUGAYDI", font("ExtraBold", 48), GOLD + (255,))
    return img


# ---------- 4. 90+7  2:2 ----------
def equalizer(lt, dur):
    img, d = bg(lt)
    t_hit = 1.5
    if lt < t_hit:
        p = ease_out(lt / 0.4)
        f = font("Black", 300, True)
        center(d, 330 + (1 - p) * 40, "90+7'", f, WHITE + (int(255 * p),))
    else:
        p = ease_out((lt - t_hit) / 0.35)
        sc = lerp(1.35, 1.0, p)
        f = font("Black", int(330 * sc), True)
        txt = "2 : 2"
        tw = text_w(d, txt, f)
        d.text(((W - tw) / 2, 380 - 165 * sc + 40), txt, font=f, fill=GOLD + (255,))
        fs = font("ExtraBold", 56)
        center(d, 760, "NEFTCHI              DINAMO", fs, WHITE + (255,))
        center(d, 860, "JAMSHID ISKANDEROV · 90+7' (PENALTI)", font("Bold", 40), (230, 230, 230, int(255 * p)))
    return img


# ---------- 5. Ochkolar: 65 va 62 ----------
def points(lt, dur):
    img, d = bg(lt)
    center(d, 90, "29-TURDAN KEYIN", font("Black", 64, True), WHITE + (255,))
    rows = [("NEFTCHI", 65, GOLD, "2:2 Dinamo bilan"), ("PAXTAKOR", 62, (110, 160, 255), "2:1 Qizilqum ustidan")]
    for i, (name, pts, col, sub) in enumerate(rows):
        p = ease_out((lt - 0.3 - i * 0.6) / 1.0)
        y = 300 + i * 260
        d.text((200, y), name, font=font("Black", 70, True), fill=WHITE + (255,))
        d.text((200, y + 86), sub, font=font("Medium", 32), fill=GREY + (255,))
        bw = 980 * (pts / 70) * p
        d.rounded_rectangle((720, y + 10, 720 + max(bw, 8), y + 110), 10, fill=col + (255,))
        d.text((740 + bw, y + 18), str(int(round(pts * p))), font=font("Black", 80, True), fill=WHITE + (255,))
    p = ease_out((lt - 2.2) / 0.5)
    if p > 0:
        f = font("ExtraBold", 44)
        txt = "1 TUR QOLDI · FARQ 3 OCHKO"
        tw = text_w(d, txt, f)
        d.rounded_rectangle(((W - tw) / 2 - 30, 880, (W + tw) / 2 + 30, 954), 8, fill=RED + (int(240 * p),))
        center(d, 890, txt, f, WHITE + (int(255 * p),))
    d.text((60, H - 50), "MANBA: UZPFL", font=font("SemiBold", 21), fill=(255, 255, 255, 170))
    return img


# ---------- 6. Tarix timeline ----------
TL = [(1992, 2.3), (1993, 5.1), (1994, 5.35), (1995, 5.6), (2001, 8.8), (2025, 13.5)]


def history(lt, dur):
    img, d = bg(lt)
    center(d, 80, "NEFTCHI: CHEMPIONLIKLAR TARIXI", font("Black", 62, True), WHITE + (255,))
    y = 560
    x0, x1 = 160, 1760

    def X(year):
        return x0 + (year - 1990) / (2027 - 1990) * (x1 - x0)

    prog = ease_in_out(lt / (dur - 0.5))
    d.line((x0, y, x0 + (x1 - x0) * prog, y), fill=(255, 255, 255, 160), width=6)
    # 24 yillik tanaffus
    p = ease_out((lt - 10.6) / 1.2)
    if p > 0:
        xa, xb = X(2001) + 30, X(2001) + 30 + (X(2025) - 30 - X(2001) - 30) * p
        d.rounded_rectangle((xa, y - 120, xb, y - 60), 8, fill=(90, 100, 120, 200))
        if p > 0.7:
            center_x = (X(2001) + X(2025)) / 2
            f = font("ExtraBold", 40)
            txt = "24 YILLIK KUTISH"
            d.text((center_x - text_w(d, txt, f) / 2, y - 112), txt, font=f, fill=WHITE + (255,))
    years = TL + [(2026, 17.2)]
    for i, (yr, t0) in enumerate(years):
        p = ease_out((lt - t0) / 0.45)
        if p <= 0:
            continue
        x = X(yr)
        r = 22 * p
        col = RED if yr == 2026 else GOLD
        d.ellipse((x - r, y - r, x + r, y + r), fill=col + (255,), outline=WHITE + (255,), width=4)
        f = font("Black", 44 if yr >= 2025 else 36, True)
        txt = str(yr)
        ty = y + 40 + (i % 2) * 0 if yr < 1993 or yr > 1995 else y + 40 + (yr - 1993) * 48 + 48
        if yr == 1992:
            ty = y + 40
        d.text((x - text_w(d, txt, f) / 2, ty + (1 - p) * 20), txt, font=f, fill=WHITE + (int(255 * p),))
    p = ease_out((lt - 0.3) / 0.6)
    n = 7 if lt > 2.0 else 0
    if lt > 0.3:
        f = font("Black", 150, True)
        txt = "7×" if lt > 1.0 else ""
        d.text((W - 360, 760), txt, font=f, fill=GOLD + (int(255 * p),))
        d.text((W - 360, 930), "CHEMPION", font=font("ExtraBold", 40), fill=WHITE + (int(255 * p),))
    p = ease_out((lt - 5.0) / 0.5)
    if p > 0:
        d.text((X(1992) - 20, 300), "90-YILLAR: KETMA-KET 4 MARTA", font=font("ExtraBold", 38),
               fill=GOLD + (int(255 * p),))
    return img


# ---------- 7. 2025 va 2026 taqqoslash ----------
def compare(lt, dur):
    img, d = bg(lt)
    center(d, 110, "TARIX TAKRORLANDI", font("Black", 70, True), WHITE + (255,))
    cards = [("2025", "29-TUR", "NEFTCHI 4:1 QIZILQUM", "22-noyabr, Farg'ona"),
             ("2026", "29-TUR", "NEFTCHI 2:2 DINAMO", "28-noyabr, Farg'ona")]
    for i, (yr, rnd, res, sub) in enumerate(cards):
        p = ease_out((lt - 0.3 - i * 0.5) / 0.6)
        if p <= 0:
            continue
        x = 180 + i * 820 + (1 - p) * (-80 if i == 0 else 80)
        y = 300
        d.rounded_rectangle((x, y, x + 740, y + 520), 18, fill=(255, 255, 255, int(235 * p)))
        d.rectangle((x, y, x + 740, y + 16), fill=(GOLD if i == 0 else RED) + (int(255 * p),))
        d.text((x + 50, y + 60), yr, font=font("Black", 150, True), fill=NAVY + (int(255 * p),))
        d.text((x + 50, y + 250), rnd, font=font("ExtraBold", 54), fill=RED + (int(255 * p),))
        d.text((x + 50, y + 330), res, font=font("ExtraBold", 46), fill=NAVY + (int(255 * p),))
        d.text((x + 50, y + 400), sub, font=font("Medium", 34), fill=(80, 86, 100, int(255 * p)))
        d.text((x + 50, y + 450), "MUDDATIDAN OLDIN CHEMPION", font=font("Bold", 28), fill=(80, 86, 100, int(255 * p)))
    return img


# ---------- 8. Hisoblagich: yarim million ----------
def counter(lt, dur):
    img, d = bg(lt)
    p = ease_in_out(lt / 2.2)
    n = int(500000 * p)
    txt = f"{n:,}".replace(",", " ") + ("+" if p >= 1 else "")
    center(d, 330, txt, font("Black", 230, True), WHITE + (255,))
    center(d, 610, "KO'RISH — BIR KECHADA", font("ExtraBold", 60), GOLD + (255,))
    center(d, 700, "o'yinning rasmiy jonli efiri", font("Medium", 40), GREY + (255,))
    # play belgisi
    cx, cy = W / 2, 200
    d.rounded_rectangle((cx - 70, cy - 48, cx + 70, cy + 48), 24, fill=RED + (255,))
    d.polygon([(cx - 20, cy - 26), (cx - 20, cy + 26), (cx + 28, cy)], fill=WHITE + (255,))
    return img


# ---------- 9. Iqtibos kartochkasi ----------
def quote_card(lines, who, where):
    def fn(lt, dur):
        img, d = bg(lt)
        p = ease_out(lt / 0.6)
        d.text((180, 170), "“", font=font("Black", 260, True), fill=RED + (int(255 * p),))
        f = font("Bold", 62)
        for i, ln in enumerate(lines):
            pp = ease_out((lt - 0.3 - i * 0.25) / 0.5)
            d.text((260 + (1 - pp) * 40, 360 + i * 84), ln, font=f, fill=WHITE + (int(255 * pp),))
        pp = ease_out((lt - 1.2) / 0.5)
        y = 360 + len(lines) * 84 + 50
        d.rectangle((260, y, 330, y + 6), fill=GOLD + (int(255 * pp),))
        d.text((260, y + 30), who, font=font("ExtraBold", 40), fill=GOLD + (int(255 * pp),))
        d.text((260, y + 84), where, font=font("Medium", 32), fill=GREY + (int(255 * pp),))
        return img
    return fn
