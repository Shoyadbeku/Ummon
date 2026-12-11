"""Grafika generatori: lower third, manba yozuvlari, hisob kartalari, match trekeri.
Barcha PNG fayllar 1920x1080 RGBA, ffmpeg orqali videoga qo'yiladi."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FD = "/usr/share/fonts/opentype/inter/"
NAVY = (9, 18, 38)
RED = (225, 6, 0)
GOLD = (242, 193, 78)
WHITE = (255, 255, 255)
GREY = (190, 198, 212)
UZ_BLUE, UZ_GREEN = (0, 153, 181), (30, 181, 58)


def font(size, w="Bold"):
    name = {"Black": "InterDisplay-Black.otf", "XBold": "InterDisplay-ExtraBold.otf",
            "Bold": "Inter-Bold.otf", "Semi": "Inter-SemiBold.otf",
            "Med": "Inter-Medium.otf", "Reg": "Inter-Regular.otf"}[w]
    return ImageFont.truetype(FD + name, size)


def canvas():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def tw(d, text, f):
    b = d.textbbox((0, 0), text, font=f)
    return b[2] - b[0], b[3] - b[1]


def shadow(img, radius=12, alpha=140):
    a = img.split()[3].filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: min(alpha, v)))
    out = canvas()
    out.alpha_composite(sh, (0, 6))
    out.alpha_composite(img)
    return out


# ---------- bayroqlar (soddalashtirilgan) ----------
def flag_uz(w, h):
    im = Image.new("RGBA", (w, h), WHITE)
    d = ImageDraw.Draw(im)
    s = h / 3
    d.rectangle([0, 0, w, s], fill=UZ_BLUE)
    d.rectangle([0, 2 * s, w, h], fill=UZ_GREEN)
    d.rectangle([0, s - h * 0.02, w, s + h * 0.02], fill=(206, 17, 38))
    d.rectangle([0, 2 * s - h * 0.02, w, 2 * s + h * 0.02], fill=(206, 17, 38))
    r = s * 0.36
    cx, cy = w * 0.13, s / 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)
    d.ellipse([cx - r + r * 0.32, cy - r, cx + r + r * 0.32, cy + r], fill=UZ_BLUE)
    sr = s * 0.045
    for row, n in ((0, 3), (1, 4), (2, 5)):
        for i in range(n):
            x = w * 0.37 - i * w * 0.055
            y = s * 0.2 + row * s * 0.28
            d.ellipse([x - sr, y - sr, x + sr, y + sr], fill=WHITE)
    return im


def flag_in(w, h):
    im = Image.new("RGBA", (w, h), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, h / 3], fill=(255, 153, 51))
    d.rectangle([0, 2 * h / 3, w, h], fill=(19, 136, 8))
    r = h / 6 * 0.85
    cx, cy = w / 2, h / 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 0, 128), width=max(2, int(h / 60)))
    for k in range(24):
        a = 2 * math.pi * k / 24
        d.line([cx, cy, cx + r * math.cos(a), cy + r * math.sin(a)], fill=(0, 0, 128), width=1)
    return im


# ---------- doimiy elementlar ----------
def credit(text):
    """Pastki o'ng burchakda manba yozuvi."""
    im = canvas()
    d = ImageDraw.Draw(im)
    f = font(22, "Semi")
    w, h = tw(d, text, f)
    x1, y1 = W - 40, H - 34
    d.rounded_rectangle([x1 - w - 28, y1 - h - 18, x1, y1], radius=6, fill=(0, 0, 0, 150))
    d.text((x1 - w - 14, y1 - h - 13), text, font=f, fill=(235, 235, 235))
    return im


def bug():
    """Yuqori chap burchakdagi rukn belgisi."""
    im = canvas()
    d = ImageDraw.Draw(im)
    f1, f2 = font(24, "XBold"), font(24, "Semi")
    t1, t2 = "SHAXMAT", "JAHON CHEMPIONATI · JENEVA 2026"
    w1, h1 = tw(d, t1, f1)
    w2, _ = tw(d, t2, f2)
    x, y = 48, 44
    d.rectangle([x, y, x + w1 + 28, y + 42], fill=RED)
    d.text((x + 14, y + 6), t1, font=f1, fill=WHITE)
    d.rectangle([x + w1 + 28, y, x + w1 + 56 + w2, y + 42], fill=(9, 18, 38, 215))
    d.text((x + w1 + 42, y + 6), t2, font=f2, fill=WHITE)
    return im


def lower_third(name, sub, accent=RED):
    im = canvas()
    d = ImageDraw.Draw(im)
    fn, fs = font(58, "Black"), font(30, "Semi")
    wn, _ = tw(d, name, fn)
    ws, _ = tw(d, sub, fs)
    x, y = 96, 812
    bw = max(wn, ws) + 80
    d.rectangle([x, y, x + 14, y + 150], fill=accent)
    d.rectangle([x + 14, y, x + 14 + bw, y + 92], fill=(9, 18, 38, 235))
    d.rectangle([x + 14, y + 92, x + 14 + bw, y + 150], fill=(255, 255, 255, 240))
    d.text((x + 46, y + 10), name, font=fn, fill=WHITE)
    d.text((x + 46, y + 100), sub, font=fs, fill=NAVY)
    return shadow(im)


def tag(text, sub=None, color=RED):
    """Yuqori chapdagi bo'lim belgisi: masalan '6-PARTIYA'."""
    im = canvas()
    d = ImageDraw.Draw(im)
    f = font(46, "Black")
    w, h = tw(d, text, f)
    x, y = 48, 110
    d.rectangle([x, y, x + w + 40, y + 70], fill=color)
    d.text((x + 20, y + 6), text, font=f, fill=WHITE)
    if sub:
        fs = font(28, "Semi")
        ws, _ = tw(d, sub, fs)
        d.rectangle([x, y + 70, x + ws + 40, y + 116], fill=(9, 18, 38, 230))
        d.text((x + 20, y + 76), sub, font=fs, fill=WHITE)
    return shadow(im)


def archive(text):
    """'ARXIV' belgisi: eski kadr ekanini ko'rsatadi."""
    im = canvas()
    d = ImageDraw.Draw(im)
    f1, f2 = font(26, "XBold"), font(26, "Semi")
    w2, _ = tw(d, text, f2)
    x, y = 48, 110
    d.rectangle([x, y, x + 120, y + 44], fill=(255, 255, 255, 240))
    d.text((x + 16, y + 7), "ARXIV", font=f1, fill=NAVY)
    d.rectangle([x + 120, y, x + 150 + w2, y + 44], fill=(9, 18, 38, 220))
    d.text((x + 136, y + 7), text, font=f2, fill=WHITE)
    return shadow(im)


def headline(lines, sub=None, y=None, size=110, color=WHITE, box=True):
    """Ekran markazidagi katta sarlavha (kinetik tipografiya uchun)."""
    im = canvas()
    d = ImageDraw.Draw(im)
    f = font(size, "Black")
    hs = [tw(d, ln, f) for ln in lines]
    total = sum(h for _, h in hs) + (len(lines) - 1) * size * 0.25
    fs = font(40, "Semi")
    if sub:
        total += 80
    yy = (H - total) / 2 if y is None else y
    maxw = max(w for w, _ in hs)
    if box:
        d.rectangle([(W - maxw) / 2 - 60, yy - 50, (W + maxw) / 2 + 60, yy + total + 50], fill=(9, 18, 38, 200))
        d.rectangle([(W - maxw) / 2 - 60, yy - 50, (W - maxw) / 2 - 46, yy + total + 50], fill=RED)
    for ln, (w, h) in zip(lines, hs):
        d.text(((W - w) / 2, yy - size * 0.18), ln, font=f, fill=color)
        yy += h + size * 0.25
    if sub:
        w, _ = tw(d, sub, fs)
        d.text(((W - w) / 2, yy + 10), sub, font=fs, fill=GOLD)
    return shadow(im, 20, 160)


def vs_card():
    im = canvas()
    d = ImageDraw.Draw(im)
    f = font(170, "Black")
    w, h = tw(d, "VS", f)
    d.ellipse([W / 2 - 150, H / 2 - 150, W / 2 + 150, H / 2 + 150], fill=RED)
    d.text(((W - w) / 2, H / 2 - h / 2 - 40), "VS", font=f, fill=WHITE)
    fn, fs = font(56, "Black"), font(30, "Semi")
    for x, name, sub, fl in ((W * 0.25, "GUKESH D.", "Amaldagi jahon chempioni", flag_in),
                             (W * 0.75, "JAVOHIR SINDAROV", "Daʼvogar", flag_uz)):
        wn, _ = tw(d, name, fn)
        ws, _ = tw(d, sub, fs)
        bw = max(wn, ws) + 80
        d.rectangle([x - bw / 2, 860, x + bw / 2, 1010], fill=(9, 18, 38, 230))
        im.alpha_composite(fl(84, 56), (int(x - 42), 790))
        d.text((x - wn / 2, 872), name, font=fn, fill=WHITE)
        d.text((x - ws / 2, 950), sub, font=fs, fill=GOLD)
    return shadow(im)


def scoreboard(a, b, title, final=False):
    """Sindarov (chap) — Gukesh (o'ng) hisobi."""
    im = canvas()
    d = ImageDraw.Draw(im)
    bw, bh = 1180, 360
    x0, y0 = (W - bw) / 2, (H - bh) / 2 + 20
    d.rectangle([x0, y0 - 86, x0 + bw, y0], fill=GOLD if final else RED)
    ft = font(48, "Black")
    w, _ = tw(d, title, ft)
    d.text(((W - w) / 2, y0 - 78), title, font=ft, fill=NAVY if final else WHITE)
    d.rectangle([x0, y0, x0 + bw, y0 + bh], fill=(9, 18, 38, 238))
    fs, fn = font(190, "Black"), font(40, "XBold")
    im.alpha_composite(flag_uz(150, 100), (int(x0 + 60), int(y0 + 150)))
    im.alpha_composite(flag_in(150, 100), (int(x0 + bw - 210), int(y0 + 150)))
    d.text((x0 + 60, y0 + 270), "SINDAROV", font=fn, fill=WHITE)
    wn, _ = tw(d, "GUKESH", fn)
    d.text((x0 + bw - 60 - wn, y0 + 270), "GUKESH", font=fn, fill=WHITE)
    sa, sb = str(a), str(b)
    wa, ha = tw(d, sa, fs)
    wb, _ = tw(d, sb, fs)
    d.text((W / 2 - 70 - wa, y0 + 40), sa, font=fs, fill=GOLD if final else WHITE)
    d.text((W / 2 + 70, y0 + 40), sb, font=fs, fill=GREY)
    d.text((W / 2 - 22, y0 + 60), ":", font=fs, fill=GREY)
    return shadow(im, 24, 170)


RESULTS = ["D", "D", "D", "D", "W", "W", "D", "D", "D", "D", "L", "W", "D", None]


def tracker(upto, title="MATCH: 14 PARTIYA", highlight=None):
    """14 ta katak: Sindarov nuqtai nazaridan natijalar."""
    im = canvas()
    d = ImageDraw.Draw(im)
    n, cw, gap = 14, 104, 12
    tot = n * cw + (n - 1) * gap
    x0, y0 = (W - tot) / 2, 470
    ft = font(46, "Black")
    w, _ = tw(d, title, ft)
    d.rectangle([x0 - 30, y0 - 150, x0 + tot + 30, y0 + 250], fill=(9, 18, 38, 225))
    d.text(((W - w) / 2, y0 - 120), title, font=ft, fill=WHITE)
    fnum, fres = font(26, "Semi"), font(44, "Black")
    col = {"W": (30, 160, 70), "D": (90, 100, 120), "L": (200, 30, 30)}
    txt = {"W": "1", "D": "½", "L": "0"}
    for i in range(n):
        x = x0 + i * (cw + gap)
        r = RESULTS[i] if i < upto else None
        fill = col[r] if r else (40, 48, 66)
        outline = GOLD if highlight == i + 1 else None
        d.rectangle([x, y0, x + cw, y0 + cw], fill=fill, outline=outline, width=6 if outline else 0)
        lab = str(i + 1)
        wl, _ = tw(d, lab, fnum)
        d.text((x + (cw - wl) / 2, y0 + cw + 14), lab, font=fnum, fill=GREY)
        if r:
            t = txt[r]
            wt, ht = tw(d, t, fres)
            d.text((x + (cw - wt) / 2, y0 + (cw - ht) / 2 - 10), t, font=fres, fill=WHITE)
    fl = font(26, "Med")
    leg = "Sindarov natijalari:  1 — g‘alaba   ½ — durang   0 — mag‘lubiyat"
    wl, _ = tw(d, leg, fl)
    d.text(((W - wl) / 2, y0 + cw + 70), leg, font=fl, fill=GREY)
    return shadow(im)


def timeline_card(year, text, idx, total=4):
    """Biografiya uchun vaqt chizig'i: yil + izoh, pastda progress."""
    im = canvas()
    d = ImageDraw.Draw(im)
    fy, ft = font(150, "Black"), font(46, "Bold")
    x, y = 120, 640
    d.rectangle([x, y - 10, x + 12, y + 290], fill=GOLD)
    d.text((x + 50, y - 20), year, font=fy, fill=GOLD)
    d.text((x + 54, y + 180), text, font=ft, fill=WHITE)
    # progress
    px, py = x + 54, y + 266
    for i in range(total):
        d.rectangle([px + i * 70, py, px + i * 70 + 56, py + 8], fill=GOLD if i <= idx else (255, 255, 255, 90))
    bg = canvas()
    bd = ImageDraw.Draw(bg)
    for k in range(380):
        a = int(200 * (k / 380))
        bd.line([(0, H - 380 + k), (W, H - 380 + k)], fill=(0, 0, 0, a))
    bg.alpha_composite(im)
    return bg


def stat_card(items):
    """Bir nechta raqamli ko'rsatkich: [(raqam, izoh, rang)]."""
    im = canvas()
    d = ImageDraw.Draw(im)
    n = len(items)
    cw, gap = 460, 40
    tot = n * cw + (n - 1) * gap
    x0, y0 = (W - tot) / 2, 340
    fn, fl = font(200, "Black"), font(44, "Bold")
    for i, (num, lab, colr) in enumerate(items):
        x = x0 + i * (cw + gap)
        d.rectangle([x, y0, x + cw, y0 + 400], fill=(9, 18, 38, 230))
        d.rectangle([x, y0, x + cw, y0 + 14], fill=colr)
        w, _ = tw(d, num, fn)
        d.text((x + (cw - w) / 2, y0 + 50), num, font=fn, fill=WHITE)
        w, _ = tw(d, lab, fl)
        d.text((x + (cw - w) / 2, y0 + 300), lab, font=fl, fill=colr)
    return shadow(im)


def poll_option(num, text, sub):
    im = canvas()
    d = ImageDraw.Draw(im)
    fn, ft, fs = font(150, "Black"), font(62, "Black"), font(36, "Semi")
    x, y = 120, 700
    d.rectangle([x, y, x + 190, y + 190], fill=RED)
    w, h = tw(d, num, fn)
    d.text((x + (190 - w) / 2, y + 2), num, font=fn, fill=WHITE)
    wt, _ = tw(d, text, ft)
    ws, _ = tw(d, sub, fs)
    d.rectangle([x + 190, y, x + 250 + max(wt, ws), y + 190], fill=(9, 18, 38, 235))
    d.text((x + 220, y + 26), text, font=ft, fill=WHITE)
    d.text((x + 222, y + 118), sub, font=fs, fill=GOLD)
    return shadow(im)


def question_card():
    im = canvas()
    d = ImageDraw.Draw(im)
    f1, f2 = font(54, "Bold"), font(120, "Black")
    t1, t2 = "SIZNINGCHA, MATCHNING", "HAL QILUVCHI LAHZASI?"
    w1, _ = tw(d, t1, f1)
    w2, _ = tw(d, t2, f2)
    d.rectangle([(W - w2) / 2 - 60, 380, (W + w2) / 2 + 60, 700], fill=(9, 18, 38, 225))
    d.rectangle([(W - w2) / 2 - 60, 380, (W + w2) / 2 + 60, 394], fill=GOLD)
    d.text(((W - w1) / 2, 430), t1, font=f1, fill=GOLD)
    d.text(((W - w2) / 2, 520), t2, font=f2, fill=WHITE)
    return shadow(im)


def comment_card():
    im = canvas()
    d = ImageDraw.Draw(im)
    f = font(84, "Black")
    t = "FIKRINGIZNI IZOHLARDA YOZING"
    w, h = tw(d, t, f)
    d.rectangle([(W - w) / 2 - 50, 760, (W + w) / 2 + 50, 900], fill=RED)
    d.text(((W - w) / 2, 776), t, font=f, fill=WHITE)
    return shadow(im)


def end_card():
    im = canvas()
    d = ImageDraw.Draw(im)
    f1, f2, f3 = font(96, "Black"), font(46, "Semi"), font(44, "Bold")
    t1 = "KANALGA OBUNA BOʻLING"
    w1, _ = tw(d, t1, f1)
    d.rectangle([(W - w1) / 2 - 60, 300, (W + w1) / 2 + 60, 440], fill=RED)
    d.text(((W - w1) / 2, 314), t1, font=f1, fill=WHITE)
    t2 = "Oʻzbek gʻalabalarini birinchilardan boʻlib yoritamiz"
    w2, _ = tw(d, t2, f2)
    d.rectangle([(W - w2) / 2 - 40, 440, (W + w2) / 2 + 40, 520], fill=(9, 18, 38, 235))
    d.text(((W - w2) / 2, 452), t2, font=f2, fill=WHITE)
    t3 = "Javohirni tabriklab, izohda bayroqcha qoldiring"
    w3, _ = tw(d, t3, f3)
    fx = (W - w3 - 110) / 2
    d.rectangle([fx - 30, 600, fx + w3 + 140, 690], fill=(255, 255, 255, 240))
    im.alpha_composite(flag_uz(78, 52), (int(fx), 619))
    d.text((fx + 100, 616), t3, font=f3, fill=NAVY)
    return shadow(im)


def think_clock():
    """13-partiya: ~40 daqiqa o'ylanish."""
    im = canvas()
    d = ImageDraw.Draw(im)
    cx, cy, r = 1560, 470, 200
    d.ellipse([cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20], fill=(9, 18, 38, 220))
    d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 240, fill=(225, 6, 0, 230))
    d.ellipse([cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72], fill=(9, 18, 38, 255))
    f, fs = font(110, "Black"), font(34, "Bold")
    w, h = tw(d, "≈40", f)
    d.text((cx - w / 2, cy - 90), "≈40", font=f, fill=WHITE)
    w, _ = tw(d, "DAQIQA", fs)
    d.text((cx - w / 2, cy + 40), "DAQIQA", font=fs, fill=GOLD)
    t = "Matchdagi eng uzoq oʻylanish"
    fl = font(38, "Bold")
    w, _ = tw(d, t, fl)
    d.rectangle([cx - w / 2 - 30, cy + r + 50, cx + w / 2 + 30, cy + r + 120], fill=RED)
    d.text((cx - w / 2, cy + r + 62), t, font=fl, fill=WHITE)
    return shadow(im)


def info_strip(text, sub=None):
    """Pastki qismda qisqa faktlar qatori (kinetik matn)."""
    im = canvas()
    d = ImageDraw.Draw(im)
    f = font(64, "Black")
    w, h = tw(d, text, f)
    x, y = 96, 830
    d.rectangle([x, y, x + w + 70, y + 110], fill=(9, 18, 38, 235))
    d.rectangle([x, y, x + 14, y + 110], fill=GOLD)
    d.text((x + 44, y + 14), text, font=f, fill=WHITE)
    if sub:
        fs = font(32, "Semi")
        ws, _ = tw(d, sub, fs)
        d.rectangle([x, y + 110, x + ws + 70, y + 166], fill=(255, 255, 255, 240))
        d.text((x + 44, y + 118), sub, font=fs, fill=NAVY)
    return shadow(im)
