# Full-screen motion graphics drawn over BgSource (or dimmed footage).
from ov import *

# ---------- map ----------
_geo = {}
def _country(name):
    if not _geo:
        d = json.load(open(ROOT + "/src/geo/ne50.geojson"))
        for ft in d["features"]: _geo[ft["properties"]["NAME"]] = ft["geometry"]
    g = _geo[name]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return [p[0] for p in polys]

def map_tashkent(layer, t, dur):
    # view box lon 52..82, lat 35..47 animated zoom toward Tashkent
    z = 1 + 0.6 * ease_in_out(t / dur)
    cx, cy = 64.5 + (69.24 - 64.5) * ease_in_out(t / dur), 41.4 + (41.31 - 41.4) * ease_in_out(t / dur)
    sc = 70 * z
    def P(lon, lat): return (W / 2 + (lon - cx) * sc, H / 2 - (lat - cy) * sc * 1.25)
    d = ImageDraw.Draw(layer)
    for nm in ["Kazakhstan", "Turkmenistan", "Kyrgyzstan", "Tajikistan", "Afghanistan", "Iran", "China", "Russia"]:
        for ring in _country(nm):
            d.polygon([P(*c) for c in ring], fill=(30, 48, 82, 255), outline=(70, 95, 140, 255))
    a = appear(t, 0.1, None, 0.5)
    for ring in _country("Uzbekistan"):
        d.polygon([P(*c) for c in ring], fill=(36, 110, 230, int(255 * a)), outline=(160, 210, 255, 255))
    draw_text(layer, P(63.0, 42.1), "O‘ZBEKISTON", font(FB, 52), alpha=a * (1 - clamp((t - 1.2) / 0.6)), anchor="mm")
    # Tashkent pin
    p = P(69.24, 41.31); s = appear(t, 0.6, None, 0.3)
    if s > 0:
        pulse = (t * 1.5) % 1
        r = 12 + 60 * pulse
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), outline=(255, 70, 80, int(255 * (1 - pulse) * s)), width=5)
        d.ellipse((p[0] - 14, p[1] - 14, p[0] + 14, p[1] + 14), fill=RED + (255,), outline=WHITE + (255,), width=4)
        rect(layer, (p[0] + 30, p[1] - 40, p[0] + 330, p[1] + 36), (255, 255, 255), s)
        draw_text(layer, (p[0] + 50, p[1] - 2), "TOSHKENT", font(FB, 46), fill=NAVY, alpha=s, anchor="lm", shadow=False)

# ---------- split 2016 | 2026 ----------
def split(layer, t, dur, left, right):
    d = ImageDraw.Draw(layer)
    for i, (path, crop, yr, cap) in enumerate((left, right)):
        a = appear(t, 0.1 + i * 0.35, dur - 0.2, 0.4)
        if a <= 0: continue
        im = photo_thumb(path, (800, 560), crop)
        x = 120 + i * 880; y = 230 - int((1 - ease_out((t - 0.1 - i * 0.35) / 0.5)) * 60)
        im.putalpha(int(255 * a)); layer.alpha_composite(im, (x, y))
        rect(layer, (x, y + 560, x + 800, y + 640), RED if i else (10, 20, 40), a)
        draw_text(layer, (x + 30, y + 600), yr, font(FB, 54), alpha=a, anchor="lm", shadow=False)
        draw_text(layer, (x + 210, y + 600), cap, font(FSB, 32), alpha=a, anchor="lm", shadow=False)
    q = appear(t, 1.4, dur - 0.2)
    draw_text(layer, (W // 2, 120), "Ramziy tasodifmi yoki yangi bosqichmi?", font(FB, 64), alpha=q, anchor="mm")

# ---------- title card ----------
def title_card(layer, t, dur):
    a = appear(t, 0.0, dur - 0.2)
    s = ease_out(t / 0.6)
    rect(layer, (W // 2 - int(520 * s), 420, W // 2 + int(520 * s), 428), RED, a)
    draw_text(layer, (W // 2, 330), "YANGI NOM. YANGI RAIS.", font(FB, 96), alpha=appear(t, 0.15, dur - 0.2), anchor="mm")
    draw_text(layer, (W // 2, 520), "«Yangi O‘zbekiston» partiyasi va Saida Mirziyoyeva", font(FXB, 54), fill=GOLD, alpha=appear(t, 0.45, dur - 0.2), anchor="mm")
    draw_text(layer, (W // 2, 620), "FAKTLAR · KONTEKST · TAHLIL", font(FSB, 36), fill=GREY, alpha=appear(t, 0.8, dur - 0.2), anchor="mm", shadow=False)

def year_counter(layer, t, dur):
    p = ease_in_out(t / (dur * 0.85)); yr = int(round(2016 + 10 * p))
    a = appear(t, 0, dur - 0.05, 0.1)
    draw_text(layer, (W // 2, H // 2 - 60), str(yr), font(FB, 260), alpha=a, anchor="mm")
    draw_text(layer, (W // 2, H // 2 + 120), "10 YIL O‘TIB — AYNAN SHU SANADA", font(FXB, 48), fill=GOLD, alpha=a, anchor="mm")

def two_facts(layer, t, dur):
    draw_text(layer, (W // 2, 330), "PARTIYANING OG‘IRLIGI", font(FB, 80), alpha=appear(t, 0.1, dur - 0.2), anchor="mm")
    for i, (n, txt) in enumerate((("1", "Prezidentlikka nomzod ko‘rsatgan partiya"), ("2", "Parlamentdagi eng katta fraksiya"))):
        a = appear(t, 0.6 + i * 0.5, dur - 0.2); x = W // 2 - 760 + i * 800; y = 470
        yo = (1 - ease_out((t - 0.6 - i * 0.5) / 0.4)) * 40
        rect(layer, (x, y + yo, x + 720, y + 240 + yo), (255, 255, 255), a * 0.95, radius=14)
        draw_text(layer, (x + 60, y + 120 + yo), n, font(FB, 150), fill=RED, alpha=a, anchor="mm", shadow=False)
        f = font(FXB, 40); dd = ImageDraw.Draw(layer)
        for k, ln in enumerate(wrap(dd, txt, f, 540)):
            draw_text(layer, (x + 140, y + 80 + k * 52 + yo), ln, f, fill=NAVY, alpha=a, shadow=False)

# ---------- parliament hemicycle ----------
def _seats(n=150, rows=7):
    pts = []; radii = [300 + i * 62 for i in range(rows)]; tot = sum(radii)
    counts = [round(n * r / tot) for r in radii]; counts[-1] += n - sum(counts)
    for r, c in zip(radii, counts):
        for k in range(c):
            ang = math.pi * (1 - (k + 0.5) / c); pts.append((ang, r))
    pts.sort(key=lambda p: -p[0])   # left to right
    return pts
_S = _seats()
def parliament(layer, t, dur, highlight=64, t_fill=0.8, small=False):
    cx, cy = (W // 2, 860) if not small else (W - 430, 760)
    sc = 1.0 if not small else 0.48
    d = ImageDraw.Draw(layer)
    a0 = appear(t, 0, dur - 0.2)
    for i, (ang, r) in enumerate(_S):
        x = cx + math.cos(ang) * r * sc; y = cy - math.sin(ang) * r * sc
        on = i < highlight and t > t_fill + i * 0.025
        col = (GOLD if on else (70, 85, 115)) + (int(255 * a0),)
        rr = 17 * sc
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
    if small: return
    k = min(highlight, max(0, int((t - t_fill) / 0.025)))
    draw_text(layer, (cx, cy - 150), f"{k}", font(FB, 200), alpha=a0, anchor="mb")
    draw_text(layer, (cx, cy - 40), "/ 150 O‘RIN", font(FXB, 56), fill=GREY, alpha=a0, anchor="mb")
    draw_text(layer, (W // 2, 130), "QONUNCHILIK PALATASI · 2024-YIL SAYLOVI", font(FB, 58), alpha=a0, anchor="mm")
    a2 = appear(t, t_fill + 64 * 0.025 + 0.3, dur - 0.2)
    rect(layer, (W // 2 - 380, 200, W // 2 + 380, 266), RED, a2)
    draw_text(layer, (W // 2, 233), "ENG KATTA FRAKSIYA — O‘zLiDeP", font(FXB, 38), alpha=a2, anchor="mm", shadow=False)

# ---------- telegram-style post ----------
def tg_post(layer, t, dur):
    a = appear(t, 0.1, dur - 0.25); yo = (1 - ease_out((t - 0.1) / 0.5)) * 80
    x, y, w = 360, 150 + yo, 1200
    rect(layer, (x, y, x + w, y + 720), (24, 33, 48), a, radius=26)
    av = photo_thumb(TG + "uzlidep_40449_0.jpg", (96, 96), (0.38, 0.02, 0.73, 0.55), circle=True)
    av.putalpha(Image.fromarray((np.asarray(av.getchannel("A")) * a).astype(np.uint8))); layer.alpha_composite(av, (x + 40, int(y + 40)))
    draw_text(layer, (x + 160, y + 62), "Saida Mirziyoyeva", font(FXB, 38), fill=CYAN, alpha=a, shadow=False)
    draw_text(layer, (x + 160, y + 112), "Telegram · 4-dekabr, 2026", font(FSB, 28), fill=GREY, alpha=a, shadow=False)
    lines = ["«Bugun zimmamga ulkan", "mas’uliyat yuklandi.", "Safdoshlarim meni «Yangi O‘zbekiston»", "partiyasi yetakchisi etib saylashdi.»"]
    full = " \n".join(lines); n = int(clamp((t - 0.6) / 3.2) * len(full)); shown = full[:n]
    for k, ln in enumerate(shown.split("\n")):
        draw_text(layer, (x + 60, y + 210 + k * 74), ln.strip(), font(FXB if k < 2 else FSB, 54 if k < 2 else 42), alpha=a, shadow=False)
    pi = photo_thumb(TG + "uzlidep_40467_1.jpg", (1120, 170), (0, 0.25, 1, 0.65))
    pi.putalpha(int(255 * a * appear(t, 3.6))); layer.alpha_composite(pi, (x + 40, int(y + 520)))

# ---------- president quote ----------
def pres_quote(layer, t, dur):
    a = appear(t, 0.1, dur - 0.25)
    im = photo_thumb(TG + "uzlidep_40465_0.jpg", (620, 780), (0.0, 0.08, 0.42, 1.0))
    im.putalpha(int(255 * a)); layer.alpha_composite(im, (90, 150))
    rect(layer, (90, 930, 710, 940), RED, a)
    draw_text(layer, (90, 955), "Prezident Shavkat Mirziyoyev", font(FXB, 34), alpha=a, shadow=False)
    draw_text(layer, (800, 200), "“", font(FB, 200), fill=RED, alpha=a, shadow=False)
    f = font(FXB, 62); dd = ImageDraw.Draw(layer)
    txt = "Men davlat rahbari, Prezident sifatida ushbu partiya bilan hamkorlikda ishlashga tayyorman."
    for k, ln in enumerate(wrap(dd, txt, f, 1000)):
        draw_text(layer, (820, 360 + k * 82), ln, f, alpha=a * appear(t, 0.4 + k * 0.35))
    draw_text(layer, (820, 800), "Kongress ishtirokchilariga tabrikdan · Manba: Kun.uz, President.uz", font(FSB, 30), fill=GOLD, alpha=a * appear(t, 1.6), shadow=False)

# ---------- career timeline ----------
CAREER = [("2019 · APREL", "Axborot va ommaviy kommunikatsiyalar", "agentligi direktori o‘rinbosari"),
          ("2022 · NOYABR", "Prezident Administratsiyasi:", "kommunikatsiyalar bo‘limi rahbari"),
          ("2023 · AVGUST", "Prezidentning", "birinchi yordamchisi"),
          ("2025 · IYUN", "Prezident Administratsiyasi", "rahbari (lavozim qayta tiklandi)")]
def career(layer, t, dur, active, t0_active=0.0):
    """active: index currently highlighted (earlier ones shown as done)."""
    d = ImageDraw.Draw(layer)
    draw_text(layer, (110, 120), "SAIDA MIRZIYOYEVA: DAVLAT XIZMATIDAGI YO‘L", font(FB, 50), alpha=1, shadow=True)
    x = 150; y0 = 260; step = 170
    d.line([(x, y0), (x, y0 + step * 3)], fill=(255, 255, 255, 90), width=4)
    prog = ease_out((t - t0_active) / 0.6)
    d.line([(x, y0), (x, y0 + step * (active - 1 + prog) if active > 0 else y0)], fill=RED + (255,), width=6)
    for i, (yr, l1, l2) in enumerate(CAREER):
        if i > active: a = 0.0
        elif i < active: a = 0.55
        else: a = appear(t, t0_active, None, 0.4)
        y = y0 + i * step
        on = i == active
        r = 18 if on else 12
        d.ellipse((x - r, y - r, x + r, y + r), fill=(RED if i <= active else (90, 100, 120)) + (255,))
        if a <= 0: continue
        xo = (1 - ease_out((t - t0_active) / 0.45)) * 40 if on else 0
        draw_text(layer, (x + 50 + xo, y - 34), yr, font(FB, 40 if on else 32), fill=GOLD, alpha=a)
        draw_text(layer, (x + 50 + xo, y + 14), l1, font(FSB, 28), alpha=a, shadow=False)
        draw_text(layer, (x + 50 + xo, y + 50), l2, font(FSB, 28), alpha=a, shadow=False)

# ---------- law ----------
def law_doc(layer, t, dur):
    a = appear(t, 0.1, dur - 0.25); yo = (1 - ease_out((t - 0.1) / 0.6)) * 100
    x, y = 560, 180 + yo
    rect(layer, (x, y, x + 800, y + 760), (244, 242, 236), a, radius=8)
    draw_text(layer, (x + 400, y + 90), "O‘ZBEKISTON RESPUBLIKASINING", font(FSB, 30), fill=NAVY, alpha=a, anchor="mm", shadow=False)
    draw_text(layer, (x + 400, y + 150), "KONSTITUTSIYAVIY QONUNI", font(FB, 52), fill=NAVY, alpha=a, anchor="mm", shadow=False)
    draw_text(layer, (x + 400, y + 240), "«Prezident Administratsiyasi", font(FXB, 40), fill=NAVY, alpha=a, anchor="mm", shadow=False)
    draw_text(layer, (x + 400, y + 292), "to‘g‘risida»", font(FXB, 40), fill=NAVY, alpha=a, anchor="mm", shadow=False)
    dd = ImageDraw.Draw(layer)
    for k in range(7):
        ww = 560 if k % 3 else 460
        dd.rectangle((x + 120, y + 380 + k * 42, x + 120 + ww, y + 392 + k * 42), fill=(190, 190, 185, int(255 * a)))
    s = appear(t, 1.0); sc = back_out((t - 1.0) / 0.4)
    if s > 0:
        rect(layer, (x + 470, y + 640, x + 470 + int(300 * sc), y + 720), RED, s)
        draw_text(layer, (x + 620, y + 680), "14.08.2026", font(FB, 44), alpha=s * clamp(sc), anchor="mm", shadow=False)
    draw_text(layer, (W // 2, 110), "Vakolatlar rasman mustahkamlandi", font(FB, 52), alpha=appear(t, 0.5, dur - 0.25), anchor="mm")

def bullets(layer, t, dur, title, items, times, y=280, size=46):
    draw_text(layer, (130, y - 120), title, font(FB, 58), alpha=appear(t, 0.1, dur - 0.25))
    rect(layer, (130, y - 40, 130 + int(300 * ease_out(t / 0.6)), y - 32), RED, appear(t, 0.1, dur - 0.25))
    dd = ImageDraw.Draw(layer)
    for i, it in enumerate(items):
        a = appear(t, times[i], dur - 0.25); xo = (1 - ease_out((t - times[i]) / 0.4)) * -60
        yy = y + i * 150
        rect(layer, (130 + xo, yy, 130 + 1500 + xo, yy + 120), (8, 16, 34), a * 0.85, radius=10)
        rect(layer, (130 + xo, yy, 142 + xo, yy + 120), GOLD, a)
        lines = wrap(dd, it, font(FXB, size), 1400)
        for k, ln in enumerate(lines[:2]):
            draw_text(layer, (180 + xo, yy + 60 + (k - (len(lines[:2]) - 1) / 2) * (size + 8)), ln, font(FXB, size), alpha=a, anchor="lm", shadow=False)

def big_question(layer, t, dur, l1, l2=""):
    s = back_out(t / 0.5); a = appear(t, 0, dur - 0.2, 0.2)
    f = font(FB, int(150 * max(0.2, s)))
    draw_text(layer, (W // 2, H // 2 - (40 if l2 else 0)), l1, f, alpha=a, anchor="mm")
    if l2: draw_text(layer, (W // 2, H // 2 + 110), l2, font(FXB, 54), fill=GOLD, alpha=appear(t, 0.5, dur - 0.2), anchor="mm")

def circles(layer, t, dur):
    d = ImageDraw.Draw(layer); cx, cy = W // 2, 600
    rings = [("Tadbirkorlar va mulkdorlar", 0.2, (36, 110, 230)), ("O‘rta sinf", 1.9, (60, 150, 240)),
             ("Kam ta’minlanganlar", 3.3, (90, 175, 245)), ("Ziyolilar", 4.4, (130, 200, 250))]
    for i in range(len(rings) - 1, -1, -1):
        nm, ti, col = rings[i]; a = appear(t, ti, dur - 0.2); s = back_out((t - ti) / 0.5)
        r = (150 + i * 105) * max(0, s)
        if a > 0: d.ellipse((cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), fill=col + (int(235 * a),), outline=WHITE + (int(200 * a),), width=3)
    for i, (nm, ti, col) in enumerate(rings):
        a = appear(t, ti + 0.2, dur - 0.2)
        yy = cy if i == 0 else cy - (150 + i * 105) * 0.62 + 36
        draw_text(layer, (cx, yy), nm, font(FXB, 40 if i else 44), alpha=a, anchor="mm")
    draw_text(layer, (W // 2, 120), "SAYLOVCHILAR DOIRASI KENGAYMOQDA", font(FB, 60), alpha=appear(t, 0.1, dur - 0.2), anchor="mm")

def spectrum(layer, t, dur):
    a = appear(t, 0.1, dur - 0.2); d = ImageDraw.Draw(layer)
    x0, x1, y = 260, W - 260, 560
    for i in range(x1 - x0):
        u = i / (x1 - x0); col = (int(214 * (1 - u) + 36 * u), int(50 + 60 * (1 - abs(u - 0.5) * 2)), int(60 * (1 - u) + 230 * u))
        d.line([(x0 + i, y - 18), (x0 + i, y + 18)], fill=col + (int(255 * a),))
    draw_text(layer, (x0, y + 50), "CHAP", font(FXB, 36), fill=GREY, alpha=a, anchor="mt")
    draw_text(layer, (W // 2, y + 50), "MARKAZ", font(FXB, 44), alpha=a, anchor="mt")
    draw_text(layer, (x1, y + 50), "O‘NG", font(FXB, 36), fill=GREY, alpha=a, anchor="mt")
    p = ease_in_out((t - 0.8) / 1.6); x = x0 + (x1 - x0) * (0.78 - 0.28 * p)
    d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=WHITE + (int(255 * a),), outline=RED + (255,), width=8)
    draw_text(layer, (x, y - 110), "PARTIYA", font(FB, 44), alpha=a, anchor="mm")
    draw_text(layer, (W // 2, 200), "Gazeta.uz: partiya markazchi pozitsiyaga o‘tmoqda", font(FB, 56), alpha=a, anchor="mm")

def power_diagram(layer, t, dur):
    d = ImageDraw.Draw(layer)
    av = photo_thumb(TG + "uzlidep_40449_0.jpg", (300, 300), (0.38, 0.02, 0.73, 0.55), circle=True)
    a0 = appear(t, 0.3, dur - 0.2); av.putalpha(Image.fromarray((np.asarray(av.getchannel("A")) * a0).astype(np.uint8)))
    layer.alpha_composite(av, (W // 2 - 150, 330))
    d.ellipse((W // 2 - 156, 324, W // 2 + 156, 636), outline=GOLD + (int(255 * a0),), width=6)
    draw_text(layer, (W // 2, 680), "Saida Mirziyoyeva", font(FXB, 40), alpha=a0, anchor="mm")
    boxes = [(140, "IJRO HOKIMIYATI", "Prezident Administratsiyasi rahbari", 3.4, "2025-yildan"),
             (W - 140 - 600, "QONUN CHIQARUVCHI HOKIMIYAT", "Parlamentdagi eng katta partiya raisi", 8.6, "2026-yildan")]
    for bx, h1, h2, ti, since in boxes:
        a = appear(t, ti, dur - 0.2)
        if a <= 0: continue
        rect(layer, (bx, 390, bx + 600, 600), (255, 255, 255), a * 0.95, radius=12)
        rect(layer, (bx, 390, bx + 600, 450), RED if ti > 5 else BLUE, a, radius=12)
        draw_text(layer, (bx + 300, 420), h1, font(FXB, 30), alpha=a, anchor="mm", shadow=False)
        for k, ln in enumerate(wrap(d, h2, font(FXB, 38), 540)):
            draw_text(layer, (bx + 300, 500 + k * 46), ln, font(FXB, 38), fill=NAVY, alpha=a, anchor="mm", shadow=False)
        draw_text(layer, (bx + 300, 640), since, font(FSB, 30), fill=GOLD, alpha=a, anchor="mm", shadow=False)
        p = ease_out((t - ti) / 0.6); x_a = bx + 600 if bx < W // 2 else bx; x_b = W // 2 - 160 if bx < W // 2 else W // 2 + 160
        d.line([(x_a, 495), (x_a + (x_b - x_a) * p, 495)], fill=GOLD + (int(255 * a),), width=6)

HEADLINES = [("Interfax", "Председателем партии «Новый Узбекистан» стала Саида Мирзиёева"),
             ("Trend (Ozarbayjon)", "Saida Mirziyoyeva elected chair of Uzbekistan's Yangi Uzbekistan party"),
             ("APA (Ozarbayjon)", "Saida Mirziyoyeva elected chairperson of New Uzbekistan Party"),
             ("Fergana", "УзЛиДеП сменила название на «Новый Узбекистан» и избрала своим лидером Саиду Мирзиёеву")]
_wm = {}
def world(layer, t, dur):
    d = ImageDraw.Draw(layer); sc = 6.0
    def P(lon, lat): return (W / 2 + (lon - 40) * sc, H / 2 + 60 - (lat - 30) * sc * 1.2)
    a0 = appear(t, 0, dur - 0.2)
    if "m" not in _wm:
        _country("Uzbekistan"); m = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dm = ImageDraw.Draw(m)
        for nm, g in _geo.items():
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for p in polys:
                ring = p[0]
                if len(ring) < 4: continue
                col = (36, 110, 230) if nm == "Uzbekistan" else (28, 44, 74)
                dm.polygon([P(*c) for c in ring], fill=col + (255,), outline=(50, 70, 110, 255))
        _wm["m"] = m
    m = _wm["m"]
    if a0 < 1:
        m = m.copy(); m.putalpha(m.getchannel("A").point(lambda v: int(v * a0)))
    layer.alpha_composite(m)
    tk = P(69.24, 41.31)
    cities = [(37.6, 55.75), (28.9, 41.0), (49.86, 40.4), (71.4, 51.16), (116.4, 39.9), (-0.12, 51.5), (2.35, 48.85), (-77.0, 38.9)]
    for i, c in enumerate(cities):
        ti = 0.4 + i * 0.25; p = ease_out((t - ti) / 0.8)
        if p <= 0: continue
        q = P(*c); mx, my = (tk[0] + q[0]) / 2, min(tk[1], q[1]) - 120
        pts = []
        for k in range(31):
            u = k / 30 * p
            pts.append(((1 - u) ** 2 * tk[0] + 2 * (1 - u) * u * mx + u * u * q[0], (1 - u) ** 2 * tk[1] + 2 * (1 - u) * u * my + u * u * q[1]))
        d.line(pts, fill=GOLD + (int(220 * a0),), width=3)
        if p >= 1: d.ellipse((q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7), fill=WHITE + (int(255 * a0),))
    d.ellipse((tk[0] - 12, tk[1] - 12, tk[0] + 12, tk[1] + 12), fill=RED + (255,), outline=WHITE + (255,), width=3)
    for i, (src, hl) in enumerate(HEADLINES):
        ti = 2.6 + i * 1.6; a = appear(t, ti, dur - 0.2)
        if a <= 0: continue
        x = 140 + (i % 2) * 840; y = 610 + (i // 2) * 170; yo = (1 - ease_out((t - ti) / 0.4)) * 40
        rect(layer, (x, y + yo, x + 800, y + 150 + yo), (255, 255, 255), a * 0.96, radius=8)
        draw_text(layer, (x + 24, y + 16 + yo), src.upper(), font(FXB, 24), fill=RED, alpha=a, shadow=False)
        for k, ln in enumerate(wrap(d, hl, font(FSB, 28), 750)[:3]):
            draw_text(layer, (x + 24, y + 52 + k * 32 + yo), ln, font(FSB, 28), fill=NAVY, alpha=a, shadow=False)

def term_line(layer, t, dur):
    d = ImageDraw.Draw(layer); a = appear(t, 0.1, dur - 0.2)
    x0, x1, y = 220, W - 220, 560
    draw_text(layer, (W // 2, 200), "PREZIDENTLIK MUDDATI", font(FB, 64), alpha=a, anchor="mm")
    def X(yr): return x0 + (x1 - x0) * (yr - 2023) / 14
    p = ease_out((t - 0.3) / 1.2)
    rect(layer, (x0, y - 22, x0 + (X(2030) - x0) * p, y + 22), BLUE, a)
    p2 = ease_out((t - 2.6) / 1.4)
    if p2 > 0:
        for xx in range(int(X(2030)), int(X(2030) + (X(2037) - X(2030)) * p2), 26):
            d.rectangle((xx, y - 22, xx + 14, y + 22), fill=GOLD + (int(255 * a),))
    for yr, lab, ti in ((2023, "Saylov", 0.3), (2030, "Amaldagi muddat tugaydi", 1.4), (2037, "Yana 7 yil — nomzod bo‘lishi mumkin*", 3.6)):
        aa = appear(t, ti, dur - 0.2)
        d.ellipse((X(yr) - 16, y - 16, X(yr) + 16, y + 16), fill=WHITE + (int(255 * aa),))
        draw_text(layer, (X(yr), y - 60), str(yr), font(FB, 56), alpha=aa, anchor="mb")
        draw_text(layer, (X(yr) + (40 if yr == 2037 else 0), y + (100 if yr == 2037 else 50)), lab, font(FSB, 32), fill=GOLD if yr == 2037 else WHITE, alpha=aa, anchor="rt" if yr == 2037 else ("lt" if yr == 2023 else "mt"))
    draw_text(layer, (W // 2, 860), "* Amaldagi Konstitutsiyaga ko‘ra · Manba: The Times of Central Asia", font(FSB, 28), fill=GREY, alpha=appear(t, 3.8, dur - 0.2), anchor="mm", shadow=False)

def constitution(layer, t, dur):
    d = ImageDraw.Draw(layer)
    draw_text(layer, (W // 2, 105), "KONSTITUTSIYA · 112-MODDA", font(FB, 62), alpha=appear(t, 0.1, dur - 0.2), anchor="mm")
    steps = [("Prezident vazifasini bajara olmasa", 0.6, (255, 255, 255)), ("Vakolatlar vaqtincha → Senat raisiga", 4.6, GOLD),
             ("3 oy ichida prezident saylovi", 7.0, (255, 255, 255))]
    for i, (txt, ti, col) in enumerate(steps):
        a = appear(t, ti, dur - 0.2)
        if a <= 0: continue
        x = 160 + i * 560; y = 300; yo = (1 - ease_out((t - ti) / 0.4)) * 40
        rect(layer, (x, y + yo, x + 480, y + 200 + yo), col, a * 0.95, radius=14)
        for k, ln in enumerate(wrap(d, txt, font(FXB, 38), 420)):
            draw_text(layer, (x + 240, y + 70 + k * 48 + yo), ln, font(FXB, 38), fill=NAVY, alpha=a, anchor="mm", shadow=False)
        if i < 2:
            pa = appear(t, steps[i + 1][1] - 0.2, dur - 0.2)
            d.polygon([(x + 500, y + 80), (x + 540, y + 100), (x + 500, y + 120)], fill=RED + (int(255 * pa),))
    a2 = appear(t, 9.3, dur - 0.2)
    if a2 > 0:
        draw_text(layer, (W // 2, 620), "Vorislik zanjiriga KIRMAYDI:", font(FB, 52), alpha=a2, anchor="mm")
        for i, txt in enumerate(("Prezident Administratsiyasi rahbari", "Partiya raisi")):
            ai = appear(t, 9.6 + i * 1.1, dur - 0.2); x = 260 + i * 740; y = 700
            rect(layer, (x, y, x + 660, y + 120), (8, 16, 34), ai * 0.9, radius=12)
            draw_text(layer, (x + 330, y + 60), txt, font(FXB, 38), alpha=ai, anchor="mm", shadow=False)
            s = ease_out((t - 9.9 - i * 1.1) / 0.3)
            if s > 0:
                d.line([(x + 10, y + 10), (x + 10 + 640 * s, y + 10 + 100 * s)], fill=RED + (255,), width=10)
    draw_text(layer, (W // 2, 900), "Manba: constitution.uz", font(FSB, 26), fill=GREY, alpha=appear(t, 1, dur - 0.2), anchor="mm", shadow=False)

def stamp(layer, t, dur, text, t_in, y=880):
    a = appear(t, t_in, dur - 0.2); s = back_out((t - t_in) / 0.35)
    if a <= 0: return
    f = font(FB, int(48 * max(0.3, 2 - s))); d = ImageDraw.Draw(layer); tw, th, _ = text_size(d, text, f)
    rect(layer, (W // 2 - tw // 2 - 30, y - th // 2 - 20, W // 2 + tw // 2 + 30, y + th // 2 + 30), RED, a)
    draw_text(layer, (W // 2, y + 4), text, f, alpha=a, anchor="mm", shadow=False)

def endcard(layer, t, dur):
    a = appear(t, 0.2, dur + 1)
    draw_text(layer, (W // 2, 330), "Sizningcha, yangi nom va yangi rahbar", font(FB, 70), alpha=a, anchor="mm")
    draw_text(layer, (W // 2, 425), "oddiy odamlar hayotini o‘zgartiradimi?", font(FB, 70), fill=GOLD, alpha=appear(t, 0.5, dur + 1), anchor="mm")
    b = appear(t, 1.2, dur + 1); s = back_out((t - 1.2) / 0.4)
    rect(layer, (W // 2 - int(420 * s), 560, W // 2 + int(420 * s), 660), RED, b, radius=50)
    draw_text(layer, (W // 2, 610), "FIKRINGIZNI IZOHLARDA YOZING", font(FXB, 42), alpha=b * clamp(s), anchor="mm", shadow=False)
    draw_text(layer, (W // 2, 760), "Eng asosli fikrlar — keyingi videolarimizda", font(FSB, 36), fill=GREY, alpha=appear(t, 2.0, dur + 1), anchor="mm", shadow=False)
