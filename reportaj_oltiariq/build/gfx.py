"""Motion graphics: xarita, rekonstruksiya, g'ildirak sxemasi, kartalar, titrlar."""
import math, json, os, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from engine import (W, H, FPS, ASSETS, RED, NAVY, WHITE, YEL, GREY, DARK, font, text_img, paste, wrap,
                    clamp, ease, ease_out, ease_in, lerp, back_out)

BRAND = os.environ.get('BRAND', 'SADO STUDIO')

# ================================================================ chrome / small elements
def label_box(s, size=26, bg=(0, 0, 0, 170), fg=WHITE, weight='SemiBold', padx=14, pady=6, accent=None):
    t = text_img(s, size, weight, fg, display=False, shadow=False)
    im = Image.new('RGBA', (t.width - 24 + 2*padx + (8 if accent else 0), t.height - 24 + 2*pady), bg)
    if accent: ImageDraw.Draw(im).rectangle((0, 0, 5, im.height), fill=accent + (255,))
    im.alpha_composite(t, (padx - 12 + (8 if accent else 0), pady - 12))
    return im

@functools.lru_cache(maxsize=256)
def credit_img(s): return label_box(s, 22, bg=(0, 0, 0, 150), fg=(235, 235, 235), weight='Medium', padx=12, pady=5)

@functools.lru_cache(maxsize=16)
def tag_img(s, col):
    return label_box(s, 22, bg=col + (230,), fg=WHITE, weight='Bold', padx=12, pady=5)

def bug(canvas, t):
    # kanal belgisi (yuqori chap)
    a = clamp((t - 0.3)/0.5)
    im = tag_img(BRAND, RED)
    paste(canvas, im, 48, 40, alpha=0.92*a)

# ================================================================ backgrounds
@functools.lru_cache(maxsize=4)
def grid_bg(seed=0, hue=(9, 16, 30)):
    im = Image.new('RGB', (W, H), hue); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line((x, 0, x, H), fill=(18, 28, 48), width=1)
    for y in range(0, H, 60): d.line((0, y, W, y), fill=(18, 28, 48), width=1)
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx-W/2)/W)**2 + ((yy-H/2)/H)**2)
    a *= (1.15 - 0.9*r)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def dark_bg(lt, dur): return grid_bg().copy()

# ================================================================ MAP
def ll2px(lon, lat, z):
    n = 256*2**z; x = (lon+180)/360*n
    y = (1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
    return x, y

@functools.lru_cache(maxsize=8)
def mosaic(name):
    im = Image.open(os.path.join(ASSETS, 'maps', name + '.jpg')).convert('RGB')
    x0, y0, z = open(os.path.join(ASSETS, 'maps', name + '.jpg.meta')).read().split()
    # gentle grade for satellite imagery
    a = np.asarray(im).astype(np.float32); g = a.mean(2, keepdims=True)
    a = (a*0.8 + g*0.2)*0.78
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), float(x0), float(y0), int(z)

MOSAICS = ['oltiariq_z12', 'fergana_z10', 'asia_z7', 'world_z6']

@functools.lru_cache(maxsize=16)
def geo(name, field=None, value=None):
    d = json.load(open(os.path.join(ASSETS, 'geo', name + '.geojson')))
    polys = []
    for f in d['features']:
        if field and f['properties'].get(field) != value: continue
        g = f['geometry']; cs = g['coordinates']
        for poly in (cs if g['type'] == 'MultiPolygon' else [cs]):
            polys.append(np.array(poly[0]))
    return polys

def map_view(lon, lat, zv):
    """Return RGB image of satellite view centred at lon,lat at fractional zoom zv."""
    for nm in MOSAICS:
        im, x0, y0, z = mosaic(nm)
        s = 2**(z - zv)
        cx, cy = ll2px(lon, lat, z); cx -= x0; cy -= y0
        bw, bh = W*s, H*s
        box = (cx-bw/2, cy-bh/2, cx+bw/2, cy+bh/2)
        if box[0] >= 0 and box[1] >= 0 and box[2] <= im.width and box[3] <= im.height and s <= 2.2:
            return im.resize((W, H), Image.BILINEAR, box=box)
    im, x0, y0, z = mosaic('world_z6'); s = 2**(z - zv); cx, cy = ll2px(lon, lat, z); cx -= x0; cy -= y0
    return im.resize((W, H), Image.BILINEAR, box=(cx-W*s/2, cy-H*s/2, cx+W*s/2, cy+H*s/2))

def proj(lon, lat, clon, clat, zv):
    x, y = ll2px(lon, lat, zv); cx, cy = ll2px(clon, clat, zv)
    return x - cx + W/2, y - cy + H/2

def proj_arr(arr, clon, clat, zv):
    n = 256*2**zv
    x = (arr[:, 0]+180)/360*n
    la = np.radians(arr[:, 1]); y = (1-np.log(np.tan(la)+1/np.cos(la))/np.pi)/2*n
    cx, cy = ll2px(clon, clat, zv)
    return np.stack([x - cx + W/2, y - cy + H/2], 1)

def draw_polys(layer, polys, clon, clat, zv, outline, width=3, fill=None):
    d = ImageDraw.Draw(layer)
    for p in polys:
        q = proj_arr(p, clon, clat, zv)
        pts = [tuple(v) for v in q[::max(1, len(q)//1500)]]
        if len(pts) > 2:
            if fill: d.polygon(pts, fill=fill)
            d.line(pts + [pts[0]], fill=outline, width=width, joint='curve')

PLACES = {  # lon, lat
    'QOZOG‘ISTON': (66.5, 45.2), 'TURKMANISTON': (59.5, 39.0), 'AFG‘ONISTON': (66.0, 35.2),
    'TOJIKISTON': (70.0, 38.6), 'QIRG‘IZISTON': (74.5, 41.6), 'O‘ZBEKISTON': (63.6, 41.7),
}
CITIES = {'Toshkent': (69.24, 41.31), 'Farg‘ona': (71.786, 40.384), 'Qo‘qon': (70.94, 40.53), 'Marg‘ilon': (71.72, 40.47)}

def map_frame(clon, clat, zv, t_abs, show=('uzb',), labels=True, pulse_t=None):
    base = map_view(clon, clat, zv).convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_polys(layer, geo('uzb_ADM0'), clon, clat, zv, (255, 255, 255, 200), 3)
    if 'fergana' in show:
        draw_polys(layer, geo('uzb_ADM1', 'shapeName', 'Fergana Region'), clon, clat, zv, YEL + (255,), 4, fill=YEL + (40,))
    if 'olti' in show:
        k = 0.5 + 0.5*math.sin(t_abs*6) if pulse_t is None else 1
        draw_polys(layer, geo('uzb_ADM2', 'shapeName', 'Altiarik'), clon, clat, zv, RED + (255,), 5, fill=RED + (int(60+50*k),))
    glow = layer.filter(ImageFilter.GaussianBlur(6))
    base.alpha_composite(glow); base.alpha_composite(layer)
    if labels:
        for nm, (lo, la) in PLACES.items():
            x, y = proj(lo, la, clon, clat, zv)
            if -200 < x < W+200 and -50 < y < H+50 and zv < 8.5:
                sz = 40 if nm == 'O‘ZBEKISTON' else 26
                paste(base, text_img(nm, sz, 'Bold' if nm == 'O‘ZBEKISTON' else 'SemiBold', WHITE if nm == 'O‘ZBEKISTON' else (210, 215, 225), tracking=4), x, y, anchor='mm', alpha=0.95 if nm == 'O‘ZBEKISTON' else 0.75)
        for nm, (lo, la) in CITIES.items():
            if nm != 'Toshkent' and zv < 8.0: continue
            if nm == 'Toshkent' and zv > 9.5: continue
            x, y = proj(lo, la, clon, clat, zv)
            if 0 < x < W and 0 < y < H:
                d = ImageDraw.Draw(base); d.ellipse((x-7, y-7, x+7, y+7), fill=WHITE, outline=(0, 0, 0))
                paste(base, text_img(nm, 28, 'SemiBold', WHITE, display=False), x + 14, y, anchor='lm')
    return base

# ================================================================ RECONSTRUCTION (top-down schematic)
def tractor_icon(scale=1.0):
    w, h = int(420*scale), int(150*scale)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    s = scale
    # trailer(s) behind (to the right, tractor moves left)
    d.rounded_rectangle((int(200*s), int(28*s), int(415*s), int(122*s)), radius=int(8*s), fill=(52, 120, 190), outline=(150, 200, 255), width=2)
    d.line((int(305*s), int(28*s), int(305*s), int(122*s)), fill=(150, 200, 255), width=2)
    d.rectangle((int(170*s), int(70*s), int(200*s), int(80*s)), fill=(120, 120, 120))
    # tractor body
    d.rounded_rectangle((int(20*s), int(45*s), int(170*s), int(105*s)), radius=int(10*s), fill=(40, 140, 70), outline=(160, 230, 170), width=2)
    d.rectangle((int(100*s), int(40*s), int(160*s), int(110*s)), outline=(200, 255, 210), width=2)  # cabin
    # front small wheels
    d.rectangle((int(30*s), int(30*s), int(65*s), int(44*s)), fill=(20, 20, 20)); d.rectangle((int(30*s), int(106*s), int(65*s), int(120*s)), fill=(20, 20, 20))
    # rear big wheel (top side only; bottom one detaches & drawn separately)
    d.rectangle((int(110*s), int(8*s), int(170*s), int(42*s)), fill=(15, 15, 15), outline=(90, 90, 90))
    return im

def wheel_icon(r, ang):
    im = Image.new('RGBA', (2*r+8, 2*r+8), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = r+4
    d.ellipse((c-r, c-r, c+r, c+r), fill=(18, 18, 18), outline=(120, 120, 120), width=3)
    for k in range(16):
        a = ang + k*2*math.pi/16
        d.line((c+math.cos(a)*r*0.78, c+math.sin(a)*r*0.78, c+math.cos(a)*r*0.98, c+math.sin(a)*r*0.98), fill=(90, 90, 90), width=4)
    d.ellipse((c-r*0.5, c-r*0.5, c+r*0.5, c+r*0.5), fill=(200, 170, 40), outline=(255, 220, 90), width=2)
    for k in range(6):
        a = ang + k*math.pi/3; d.ellipse((c+math.cos(a)*r*0.32-4, c+math.sin(a)*r*0.32-4, c+math.cos(a)*r*0.32+4, c+math.sin(a)*r*0.32+4), fill=(60, 60, 60))
    return im

def person_icon(col=WHITE, size=46):
    im = Image.new('RGBA', (size*2, size*3), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size
    d.ellipse((c-size*0.32, 4, c+size*0.32, 4+size*0.64), fill=col)
    d.rounded_rectangle((c-size*0.45, size*0.75, c+size*0.45, size*2.2), radius=int(size*0.3), fill=col)
    d.line((c+size*0.4, size*1.0, c+size*1.0, size*2.6), fill=(200, 160, 90), width=5)   # broom
    d.polygon([(c+size*0.85, size*2.5), (c+size*1.2, size*2.9), (c+size*0.7, size*2.95)], fill=(200, 160, 90))
    return im

ROAD_Y0, ROAD_Y1 = 360, 640
def recon_base():
    im = grid_bg().copy(); d = ImageDraw.Draw(im)
    d.rectangle((0, 200, W, ROAD_Y0-30), fill=(22, 30, 44))                   # far side
    for x in range(40, W, 260): d.rectangle((x, 120, x+200, 300), fill=(30, 40, 58), outline=(55, 70, 95), width=2)
    d.rectangle((0, ROAD_Y0-30, W, ROAD_Y0), fill=(55, 62, 72))               # kerb
    d.rectangle((0, ROAD_Y0, W, ROAD_Y1), fill=(38, 44, 54))                  # road
    for x in range(0, W, 120): d.rectangle((x, (ROAD_Y0+ROAD_Y1)//2-4, x+60, (ROAD_Y0+ROAD_Y1)//2+4), fill=(200, 200, 200))
    d.rectangle((0, ROAD_Y1, W, ROAD_Y1+110), fill=(70, 74, 80))              # roadside / yard front
    for x in range(60, W, 300):
        d.rectangle((x, ROAD_Y1+150, x+230, 1000), fill=(30, 40, 58), outline=(55, 70, 95), width=2)
    paste(im.convert('RGBA'), text_img('', 10), 0, 0)
    return im

@functools.lru_cache(maxsize=1)
def recon_static():
    im = recon_base().convert('RGBA')
    for x in range(60, W, 300): paste(im, text_img('HOVLI', 22, 'SemiBold', (120, 140, 170), display=False, shadow=False), x+115, 860, anchor='mm')
    paste(im, text_img('YO‘L (D-094 B)', 22, 'SemiBold', (150, 160, 175), display=False, shadow=False), 1880, ROAD_Y1-36, anchor='rm')
    return im

def recon(lt, dur, speed=1.0, t_detach=1.0, t_hit=3.0, notes=()):
    """speed: animatsiya tezligi (1 = tezkor, 0.5 = sekin)."""
    im = recon_static().copy()
    T = lt
    # tractor: moves leftwards
    tx = 1450 - 260*T*speed*1.0 / max(speed, 0.001) * speed  # px
    tx = 1450 - 240*T
    ty = ROAD_Y0 + 25
    trac = tractor_icon(1.0)
    paste(im, trac, tx, ty)
    # rear wheel (bottom side)
    wr = 34
    wx0, wy0 = tx + 140, ty + 125
    hx, hy = 760, ROAD_Y1 + 70          # woman / impact point
    if T < t_detach:
        wx, wy = wx0, wy0; ang = -T*7
    else:
        u = clamp((T - t_detach)/(t_hit - t_detach))
        dx0, dy0 = 1450 - 240*t_detach + 140, ty + 125
        # curved path
        wx = lerp(dx0, hx + 40, u) ; wy = lerp(dy0, hy, ease_in(u)**0.8)
        ang = -T*9
        # trail
        d = ImageDraw.Draw(im)
        pts = []
        for k in range(0, 41):
            uu = u*k/40; pts.append((lerp(dx0, hx+40, uu), lerp(dy0, hy, ease_in(uu)**0.8)))
        for k in range(0, len(pts)-1, 2): d.line(pts[k] + pts[k+1], fill=RED + (255,), width=5)
    paste(im, wheel_icon(wr, ang), wx, wy, anchor='mm')
    # person
    hit = T >= t_hit
    pcol = (255, 90, 90) if hit else WHITE
    paste(im, person_icon(pcol, 30), hx - 40, hy - 60)
    paste(im, label_box('AYOL', 22, bg=(0, 0, 0, 170)), hx - 70, hy + 40)
    if hit:
        d = ImageDraw.Draw(im); k = (T - t_hit)
        for j in range(3):
            r = 30 + ((k*120 + j*45) % 140); a = int(255*(1 - r/170))
            d.ellipse((hx-r, hy-r+10, hx+r, hy+r+10), outline=RED + (max(a, 0),), width=5)
    # arrow direction
    paste(im, text_img('◄  TRAKTOR HARAKATI', 26, 'Bold', (200, 230, 210), display=False), tx - 30, ty - 40, alpha=clamp(1.5 - T))
    if T >= t_detach:
        a = clamp((T - t_detach)/0.3)
        paste(im, label_box('ORQA G‘ILDIRAK AJRALIB CHIQDI', 26, bg=RED + (230,)), min(W-560, 1450 - 240*t_detach + 120), ROAD_Y1 + 10 if False else ROAD_Y0 - 110, alpha=a)
    for (tn, txt) in notes:
        if T >= tn:
            a = clamp((T - tn)/0.25); i = notes.index((tn, txt))
            paste(im, label_box(txt, 30, bg=(0, 0, 0, 190), accent=YEL), 1120, 700 + i*70, alpha=a)
    paste(im, tag_img('GRAFIK REKONSTRUKSIYA · TAXMINIY SXEMA', (40, 60, 90)), W - 48, 40, anchor='rt')
    return im.convert('RGB')

# ================================================================ WHEEL HUB diagram
def hub(lt, dur, T0, cues):
    """cues: dict of absolute times -> events. T0 = shot start absolute time."""
    t = T0 + lt
    im = grid_bg().copy().convert('RGBA'); d = ImageDraw.Draw(im)
    cx, cy, R = 600, 560, 330
    s = back_out(clamp(lt/0.6))
    r = max(R*s, 2.0)
    # tyre
    d.ellipse((cx-r, cy-r, cx+r, cy+r), fill=(20, 20, 22), outline=(80, 80, 85), width=4)
    for k in range(36):
        a = k*2*math.pi/36 + t*0.15
        d.line((cx+math.cos(a)*r*0.88, cy+math.sin(a)*r*0.88, cx+math.cos(a)*r*0.99, cy+math.sin(a)*r*0.99), fill=(60, 60, 64), width=10)
    # rim
    rr = r*0.62
    d.ellipse((cx-rr, cy-rr, cx+rr, cy+rr), fill=(150, 120, 30), outline=(230, 190, 70), width=4)
    rh = r*0.30
    d.ellipse((cx-rh, cy-rh, cx+rh, cy+rh), fill=(70, 70, 75), outline=(160, 160, 165), width=4)
    # axle centre
    ra = r*0.10
    ax_hl = t >= cues['oq']
    d.ellipse((cx-ra, cy-ra, cx+ra, cy+ra), fill=(YEL if ax_hl else (110, 110, 115)))
    # studs + nuts
    nn = 8; loosen = t >= cues['gayka_q']
    for k in range(nn):
        a = k*2*math.pi/nn - math.pi/2
        appear = clamp((t - cues['gayka'] - k*0.08)/0.15)
        if t < cues['bolt']: continue
        wob = (math.sin(t*14 + k)*0.06*r*0.05) if loosen else 0
        px, py = cx + math.cos(a)*r*0.21 + wob, cy + math.sin(a)*r*0.21
        d.ellipse((px-7, py-7, px+7, py+7), fill=(200, 200, 205))
        if appear > 0:
            nr = 15*appear
            col = (255, 70, 70) if (loosen and k % 3 == 0) else (210, 210, 215)
            hexp = [(px + nr*math.cos(j*math.pi/3 + (t*3 if loosen and k % 3 == 0 else 0)), py + nr*math.sin(j*math.pi/3 + (t*3 if loosen and k % 3 == 0 else 0))) for j in range(6)]
            d.polygon(hexp, fill=col, outline=(60, 60, 60))
    # callouts
    def callout(tt, text, tx, ty, ax, ay):
        if t < tt: return
        a = clamp((t - tt)/0.3)
        d.line((ax, ay, lerp(ax, tx, a), lerp(ay, ty, a)), fill=YEL + (255,), width=3)
        d.ellipse((ax-6, ay-6, ax+6, ay+6), fill=YEL)
        paste(im, label_box(text, 30, bg=(0, 0, 0, 200), accent=YEL), tx, ty, anchor='lm', alpha=a)
    callout(cues['gildirak'], 'G‘ildirak', 130, 170, cx - r*0.7, cy - r*0.7)
    callout(cues['oq'], 'O‘q', 980, 380, cx + 4, cy - 4)
    callout(cues['bolt'], 'Bolt', 980, 470, cx + r*0.21, cy)
    callout(cues['gayka'], 'Gaykalar', 980, 560, cx + r*0.15, cy + r*0.15)
    # checklist (right)
    items = cues['checks']
    if t >= items[0][0]:
        paste(im, text_img('ODATDA NIMA TEKSHIRILADI?', 34, 'Black', YEL, tracking=2), 1060, 640)
    for i, (tt, txt) in enumerate(items):
        if t < tt: continue
        a = clamp((t - tt)/0.3); y = 720 + i*86
        box = label_box(txt, 32, bg=(0, 0, 0, 210), accent=RED)
        paste(im, box, 1060 + 40*(1-ease_out(a)), y, alpha=a)
    paste(im, tag_img('UMUMIY SXEMA · ANIQ NOSOZLIK HALI E’LON QILINMAGAN', (40, 60, 90)), W - 48, 40, anchor='rt')
    return im.convert('RGB')

# ================================================================ wheel size comparison
def wheel_compare(lt, dur, T0, t_big):
    t = T0 + lt
    im = grid_bg().copy().convert('RGBA'); d = ImageDraw.Draw(im)
    ground = 880; ppm = 380  # pixels per metre
    d.line((150, ground, W-150, ground), fill=(120, 130, 150), width=3)
    # scale ticks
    for m in range(0, 3):
        y = ground - m*ppm*0.5*2
    # car wheel ~0.6 m
    a1 = ease_out(clamp(lt/0.5)); r1 = 0.6*ppm/2
    paste(im, wheel_icon(int(r1*a1)+1, -t*1.5), 520, ground - r1, anchor='mm')
    paste(im, text_img('Yengil avtomobil g‘ildiragi', 32, 'SemiBold', WHITE, display=False), 520, ground + 50, anchor='mt', alpha=a1)
    paste(im, text_img('≈ 0,6 m', 44, 'Black', WHITE), 520, ground - 2*r1 - 70, anchor='mm', alpha=a1)
    # person 1.65 m
    a3 = ease_out(clamp((lt - 0.3)/0.5)); ph = int(1.65*ppm)
    pim = person_icon((150, 160, 180), int(ph/3)).resize((int(ph/3*2), ph))
    paste(im, pim, 900, ground - ph, anchor='mt', alpha=0.6*a3)
    paste(im, text_img('Inson ≈ 1,65 m', 26, 'Medium', GREY, display=False), 900, ground + 50, anchor='mt', alpha=a3)
    # tractor rear wheel ~1.5 m
    a2 = back_out(clamp((t - t_big)/0.6)); r2 = 1.5*ppm/2
    if t >= t_big:
        paste(im, wheel_icon(max(2, int(r2*a2)), -t*0.8), 1480, ground - r2*max(a2, 0.01), anchor='mm')
        aa = clamp((t - t_big)/0.4)
        paste(im, text_img('Traktorning orqa g‘ildiragi', 32, 'SemiBold', WHITE, display=False), 1480, ground + 50, anchor='mt', alpha=aa)
        paste(im, text_img('≈ 1,5 m', 64, 'Black', YEL), 1480, ground - 2*r2 - 70, anchor='mm', alpha=aa)
    paste(im, tag_img('TAXMINIY MASSHTAB · 15.5R38 SHINA (MTZ-80 ORQA G‘ILDIRAGI)', (40, 60, 90)), W - 48, 40, anchor='rt')
    return im.convert('RGB')

# ================================================================ cards / typography overlays
def lower_third(canvas, lt, dur, title, sub=None, kicker=None, y=860):
    a = ease_out(clamp(lt/0.4)); out = ease_in(clamp((lt - (dur - 0.3))/0.3))
    x = 96 - 60*(1 - a) - 80*out; al = a*(1 - out)
    if kicker:
        k = tag_img(kicker, RED); paste(canvas, k, x, y - k.height - 6, alpha=al)
    tim = text_img(title, 46, 'Bold', WHITE)
    bw = tim.width + 30
    bar = Image.new('RGBA', (bw, tim.height - 6), (8, 14, 28, 225)); ImageDraw.Draw(bar).rectangle((0, 0, 7, bar.height), fill=RED + (255,))
    paste(canvas, bar, x, y, alpha=al); paste(canvas, tim, x + 16, y - 9, alpha=al)
    if sub:
        sim = text_img(sub, 30, 'Medium', (230, 230, 235), display=False)
        sb = Image.new('RGBA', (sim.width, sim.height - 10), (255, 255, 255, 235))
        sim2 = text_img(sub, 30, 'Medium', (10, 18, 34), display=False, shadow=False)
        paste(canvas, sb, x, y + bar.height, alpha=al); paste(canvas, sim2, x + 4, y + bar.height - 7, alpha=al)

def big_text(canvas, lt, dur, lines, size=110, color=WHITE, y=None, hl=None, stagger=0.18, weight='Black', shade=True):
    if shade:
        sh = Image.new('RGBA', (W, H), (0, 0, 0, int(120*clamp(lt/0.3)))); canvas.alpha_composite(sh)
    n = len(lines); lh = int(size*1.12); y0 = (H - n*lh)//2 if y is None else y
    for i, ln in enumerate(lines):
        a = clamp((lt - i*stagger)/0.35)
        col = (hl[i] if hl and hl[i] else color)
        im = text_img(ln, size, weight, col, tracking=1)
        sc = lerp(1.08, 1.0, ease_out(a))
        paste(canvas, im, W//2, y0 + i*lh + lh//2, alpha=ease(a), anchor='mm', scale=sc)

def kicker_title(canvas, lt, dur, kicker, title, sub=None):
    # section bumper: red bar wipe + title
    a = ease_out(clamp(lt/0.35))
    bar = Image.new('RGBA', (int(W*a), 10), RED + (255,)); paste(canvas, bar, 0, H//2 - 120)
    paste(canvas, text_img(kicker, 34, 'Bold', RED, tracking=6), 120, H//2 - 180, alpha=clamp((lt - 0.1)/0.3))
    paste(canvas, text_img(title, 110, 'Black', WHITE), 110 - 40*(1 - ease_out(clamp((lt - 0.15)/0.4))), H//2 - 95, alpha=clamp((lt - 0.15)/0.3))
    if sub: paste(canvas, text_img(sub, 44, 'SemiBold', (220, 225, 235), display=False), 120, H//2 + 50, alpha=clamp((lt - 0.4)/0.3))

def quote_card(canvas, lt, dur, header, body, source, hl_times=(), T0=0, maxw=1300):
    a = ease_out(clamp(lt/0.4))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, int(110*a))); canvas.alpha_composite(sh)
    lines = wrap(body, 40, maxw, 'Medium', False)
    lh = 58; ch = 150 + len(lines)*lh + 70; cw = maxw + 120
    x0 = (W - cw)//2; y0 = (H - ch)//2 + int(30*(1 - a))
    card = Image.new('RGBA', (cw, ch), (250, 250, 248, int(245*a)))
    dc = ImageDraw.Draw(card); dc.rectangle((0, 0, cw, 10), fill=RED + (int(255*a),))
    canvas.alpha_composite(card, (x0, y0))
    paste(canvas, text_img(header, 30, 'Bold', RED, shadow=False, tracking=2), x0 + 50, y0 + 40, alpha=a)
    t = T0 + lt
    for i, ln in enumerate(lines):
        la = clamp((lt - 0.3 - i*0.12)/0.3)
        col = (20, 24, 32)
        y = y0 + 110 + i*lh
        for (t_on, phrase_line) in hl_times:
            if i == phrase_line and t >= t_on:
                k = ease_out(clamp((t - t_on)/0.4))
                im = text_img(ln, 40, 'Medium', col, display=False, shadow=False)
                hb = Image.new('RGBA', (int((im.width - 20)*k), 48), YEL + (200,))
                paste(canvas, hb, x0 + 60, y + 12, alpha=la)
        paste(canvas, text_img(ln, 40, 'Medium', (20, 24, 32), display=False, shadow=False), x0 + 50, y, alpha=la)
    paste(canvas, text_img(source, 24, 'SemiBold', (110, 115, 125), display=False, shadow=False), x0 + 50, y0 + ch - 60, alpha=a)

def checklist(canvas, lt, dur, T0, items, x=180, y=300, size=48, mark='✓', col=(60, 200, 110), title=None):
    t = T0 + lt
    sh = Image.new('RGBA', (W, H), (0, 0, 0, int(120*clamp(lt/0.3)))); canvas.alpha_composite(sh)
    if title: paste(canvas, text_img(title, 40, 'Black', YEL, tracking=3), x, y - 90, alpha=clamp(lt/0.3))
    for i, it in enumerate(items):
        tt, txt = it[0], it[1]; m = it[2] if len(it) > 2 else mark; c = it[3] if len(it) > 3 else col
        if t < tt: continue
        a = clamp((t - tt)/0.3); yy = y + i*int(size*1.9)
        badge = Image.new('RGBA', (int(size*1.3), int(size*1.3)), (0, 0, 0, 0))
        ImageDraw.Draw(badge).ellipse((0, 0, badge.width-1, badge.height-1), fill=c + (255,))
        mk = text_img(m, int(size*0.8), 'Black', WHITE, display=False, shadow=False)
        badge.alpha_composite(mk, ((badge.width - mk.width)//2, (badge.height - mk.height)//2))
        paste(canvas, badge, x, yy, alpha=a, scale=lerp(1.4, 1, back_out(a)) if a < 1 else 1)
        paste(canvas, text_img(txt, size, 'Bold', WHITE), x + int(size*1.6) + 30*(1 - ease_out(a)), yy + int(size*0.65), anchor='lm', alpha=a)

def counter(canvas, lt, dur, T0, t_start, t_end, value, label, sub):
    t = T0 + lt
    sh = Image.new('RGBA', (W, H), (0, 0, 0, int(140*clamp(lt/0.3)))); canvas.alpha_composite(sh)
    u = ease_out(clamp((t - t_start)/(t_end - t_start)))
    v = int(value*u)
    s = f"{v:,}".replace(',', ' ') + ('+' if u >= 1 else '')
    paste(canvas, text_img(s, 190, 'Black', WHITE), 1260, 470, anchor='mm')
    paste(canvas, text_img(label, 46, 'Bold', YEL, tracking=4), 1260, 610, anchor='mm', alpha=clamp(lt/0.4))
    paste(canvas, text_img(sub, 34, 'Medium', (220, 225, 235), display=False), 1260, 680, anchor='mm', alpha=clamp((lt - 0.3)/0.4))

def phone_frame(canvas, lt, dur, inner, x=180, y=110):
    # inner: PIL image to show inside a generic phone (no platform branding)
    pw, ph = 470, 860
    a = ease_out(clamp(lt/0.5))
    body = Image.new('RGBA', (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(body)
    d.rounded_rectangle((0, 0, pw-1, ph-1), radius=60, fill=(15, 15, 18, 255), outline=(90, 90, 100, 255), width=4)
    scr = inner.resize((pw - 40, int((pw - 40)*inner.height/inner.width)))
    sw, sh = pw - 40, ph - 120
    screen = Image.new('RGBA', (sw, sh), (25, 25, 30, 255)); screen.paste(scr, (0, (sh - scr.height)//2 - 60))
    dd = ImageDraw.Draw(screen)
    for i in range(3): dd.rounded_rectangle((20, sh - 230 + i*60, sw - 20 - i*60, sh - 200 + i*60), radius=10, fill=(60, 60, 70))
    body.alpha_composite(screen, (20, 60))
    paste(canvas, body, x, y + int(80*(1 - a)), alpha=a)

def poll(canvas, lt, dur, T0, opts):
    t = T0 + lt
    sh = Image.new('RGBA', (W, H), (0, 0, 0, int(150*clamp(lt/0.3)))); canvas.alpha_composite(sh)
    paste(canvas, text_img('KIM KO‘PROQ JAVOB BERISHI KERAK?', 64, 'Black', WHITE), W//2, 220, anchor='mm', alpha=clamp(lt/0.4))
    for i, (tt, letter, txt) in enumerate(opts):
        if t < tt: continue
        a = clamp((t - tt)/0.35); y = 360 + i*190
        box = Image.new('RGBA', (1300, 150), (10, 18, 34, 230)); db = ImageDraw.Draw(box)
        db.rectangle((0, 0, 150, 150), fill=RED + (255,))
        lt_im = text_img(letter, 90, 'Black', WHITE, shadow=False); box.alpha_composite(lt_im, ((150 - lt_im.width)//2, (150 - lt_im.height)//2))
        tx = text_img(txt, 50, 'Bold', WHITE, shadow=False); box.alpha_composite(tx, (190, (150 - tx.height)//2))
        paste(canvas, box, (W - 1300)//2 + int(80*(1 - ease_out(a))), y, alpha=a)

def stamp(canvas, lt, dur, text, col=RED, x=W//2, y=H//2, rot=-6, size=64):
    a = clamp(lt/0.2)
    t = text_img(text, size, 'Black', col, shadow=False, tracking=3)
    box = Image.new('RGBA', (t.width + 40, t.height + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rectangle((4, 4, box.width - 5, box.height - 5), outline=col + (255,), width=8); box.alpha_composite(t, (20, 10))
    box = box.rotate(rot, expand=True, resample=Image.BICUBIC)
    paste(canvas, box, x, y, anchor='mm', alpha=a, scale=lerp(1.6, 1.0, ease_out(a)))

def red_circle(canvas, lt, dur, x, y, r, label=None, lx=None, ly=None):
    a = ease_out(clamp(lt/0.4)); d = ImageDraw.Draw(canvas)
    rr = r*(1.4 - 0.4*a)
    # partial arc draw-on
    d.arc((x - rr, y - rr, x + rr, y + rr), -90, -90 + 360*a, fill=RED + (255,), width=8)
    if label and lt > 0.3:
        paste(canvas, label_box(label, 30, bg=RED + (235,)), lx if lx is not None else x + r + 20, ly if ly is not None else y - r, alpha=clamp((lt - 0.3)/0.3))

def arrow(canvas, lt, dur, x0, y0, x1, y1, col=RED):
    a = ease_out(clamp(lt/0.6)); d = ImageDraw.Draw(canvas)
    xe, ye = lerp(x0, x1, a), lerp(y0, y1, a)
    d.line((x0, y0, xe, ye), fill=col + (255,), width=10)
    ang = math.atan2(ye - y0, xe - x0); L = 34
    d.polygon([(xe, ye), (xe - L*math.cos(ang - 0.45), ye - L*math.sin(ang - 0.45)), (xe - L*math.cos(ang + 0.45), ye - L*math.sin(ang + 0.45))], fill=col + (255,))

def cctv_hud(canvas, lt, dur, label='KUZATUV KAMERASI · VOQEA KADRI'):
    d = ImageDraw.Draw(canvas)
    if int(lt*2) % 2 == 0: d.ellipse((W - 200, 52, W - 178, 74), fill=(230, 30, 30))
    paste(canvas, text_img('REC', 28, 'Bold', WHITE, display=False), W - 168, 63, anchor='lm')
    paste(canvas, label_box(label, 24, bg=(0, 0, 0, 160)), W - 48, 100, anchor='rt')
    L = 60; c = (255, 255, 255, 200)
    for (x, y, sx, sy) in [(40, 30, 1, 1), (W - 40, 30, -1, 1), (40, H - 30, 1, -1), (W - 40, H - 30, -1, -1)]:
        d.line((x, y, x + sx*L, y), fill=c, width=4); d.line((x, y, x, y + sy*L), fill=c, width=4)

def nut_macro(lt, dur, T0, t_text):
    t = T0 + lt
    im = grid_bg().copy().convert('RGBA'); d = ImageDraw.Draw(im)
    cx, cy = 560, 540
    # bolt thread
    d.rectangle((cx - 60, cy - 330, cx + 60, cy + 330), fill=(120, 124, 130))
    for y in range(cy - 330, cy + 330, 24): d.line((cx - 60, y, cx + 60, y + 12), fill=(80, 84, 90), width=6)
    # nut rotating & moving (tightening)
    ang = t*1.2; R = 200
    ny = cy + 80 - 80*ease(clamp(lt/dur))
    pts = [(cx + R*math.cos(ang + k*math.pi/3), ny + R*0.35*math.sin(ang + k*math.pi/3)) for k in range(6)]
    top = [(x, y - 90) for (x, y) in pts]
    for k in range(6):
        p1, p2 = pts[k], pts[(k+1) % 6]; q1, q2 = top[k], top[(k+1) % 6]
        shade = int(120 + 80*math.cos(ang + k*math.pi/3))
        d.polygon([p1, p2, q2, q1], fill=(shade, shade, shade + 5))
    d.polygon(top, fill=(205, 205, 210), outline=(90, 90, 95))
    d.ellipse((cx - 70, ny - 90 - 25, cx + 70, ny - 90 + 25), fill=(110, 114, 120))
    if t >= t_text:
        a = ease_out(clamp((t - t_text)/0.4))
        paste(im, text_img('HAR BIR GAYKA —', 76, 'Black', WHITE), 980, 440, alpha=a)
        paste(im, text_img('BUTUN MAHALLA', 96, 'Black', YEL), 980 + 30*(1 - a), 530, alpha=clamp((t - t_text - 0.3)/0.4))
        paste(im, text_img('XAVFSIZLIGI', 96, 'Black', YEL), 980 + 30*(1 - a), 640, alpha=clamp((t - t_text - 0.5)/0.4))
    return im.convert('RGB')

def end_card(lt, dur, lines):
    im = grid_bg().copy().convert('RGBA')
    paste(im, text_img('MANBALAR VA MATERIALLAR', 46, 'Black', WHITE, tracking=3), 120, 110, alpha=clamp(lt/0.4))
    ImageDraw.Draw(im).rectangle((120, 190, 420, 198), fill=RED)
    for i, ln in enumerate(lines):
        a = clamp((lt - 0.2 - i*0.08)/0.3)
        paste(im, text_img(ln, 28, 'Medium', (225, 228, 235), display=False), 120, 230 + i*50, alpha=a)
    paste(im, tag_img(BRAND, RED), W - 120, H - 100, anchor='rm', alpha=clamp(lt/0.5))
    return im.convert('RGB')
