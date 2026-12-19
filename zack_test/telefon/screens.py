# Telefon ekranlari (PIL): lenta (uzun, aylantiriladi), qidiruv tarixi, surat ko'rish oynasi (baby/trash/bed rasmlari ramkada).
# screens.py <chiqish_papka>   (baby.png, trash.png, bed.png shu papkada bo'lsa, ular ham "galereya" ekraniga joylanadi)
import sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/telefon/"
W, H = 540, 1170
FD = "/usr/share/fonts/opentype/inter/"
def F(sz, w="Bold"): return ImageFont.truetype(FD + f"Inter-{w}.otf", sz)
rnd = random.Random(4)

def status(d, dark=True):
    c = (255, 255, 255) if dark else (20, 20, 20)
    d.text((40, 22), "03:00" if False else "9:41", font=F(24, "SemiBold"), fill=c)
    d.rounded_rectangle((210, 16, 330, 50), 17, fill=(0, 0, 0))
    for i in range(4): d.rectangle((420 + i * 9, 40 - i * 5, 426 + i * 9, 44), fill=c)
    d.rounded_rectangle((462, 26, 500, 42), 4, outline=c, width=2); d.rectangle((465, 29, 490, 39), fill=c)

def grad(w, h, c1, c2):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1); d.line((0, y, w, y), fill=tuple(int(a + (b - a) * t) for a, b in zip(c1, c2)))
    return im

# ---------------- lenta (3 ekran balandligi) ----------------
FH = H * 3
feed = Image.new("RGB", (W, FH), (16, 16, 20)); d = ImageDraw.Draw(feed)
y = 70
pal = [((255, 120, 80), (120, 40, 160)), ((40, 200, 255), (20, 60, 160)), ((255, 210, 60), (240, 90, 40)),
       ((90, 230, 140), (20, 110, 90)), ((255, 90, 160), (90, 40, 200)), ((120, 160, 255), (40, 40, 90))]
k = 0
while y < FH - 200:
    c1, c2 = pal[k % len(pal)]
    d.ellipse((24, y, 76, y + 52), fill=c1)
    d.rounded_rectangle((90, y + 8, 90 + rnd.randint(120, 220), y + 24), 8, fill=(235, 235, 240))
    d.rounded_rectangle((90, y + 32, 90 + rnd.randint(70, 140), y + 44), 6, fill=(120, 120, 130))
    y += 68
    ph = rnd.choice([360, 420, 480])
    im = grad(W - 32, ph, c1, c2)
    di = ImageDraw.Draw(im)
    for _ in range(3):                                   # mavhum "surat" shakllari
        r = rnd.randint(40, 120); cx = rnd.randint(40, W - 72); cy = rnd.randint(40, ph - 40)
        di.ellipse((cx - r, cy - r, cx + r, cy + r), fill=tuple(min(255, v + 60) for v in c1))
    di.polygon([(0, ph), (W * 0.35, ph * 0.55), (W * 0.6, ph * 0.8), (W, ph * 0.45), (W, ph)], fill=tuple(v // 2 for v in c2))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.size[0], im.size[1]), 24, fill=255)
    feed.paste(im, (16, y), m)
    y += ph + 16
    for i, x in enumerate((30, 90, 150)):                # yurak / izoh / ulashish belgilari
        d.ellipse((x, y, x + 34, y + 34), outline=(235, 235, 240), width=4)
    d.rounded_rectangle((30, y + 52, 30 + rnd.randint(200, 420), y + 66), 7, fill=(200, 200, 210))
    d.rounded_rectangle((30, y + 76, 30 + rnd.randint(120, 300), y + 90), 7, fill=(110, 110, 120))
    y += 130; k += 1
status(d)
feed.save(OUT + "feed.png")

# ---------------- qidiruv tarixi ----------------
s = Image.new("RGB", (W, H), (250, 250, 252)); d = ImageDraw.Draw(s)
status(d, dark=False)
d.rounded_rectangle((24, 90, W - 24, 160), 35, fill=(236, 237, 242))
d.ellipse((50, 108, 80, 138), outline=(110, 110, 120), width=4); d.line((76, 134, 90, 148), fill=(110, 110, 120), width=5)
d.text((104, 106), "Qidirish", font=F(30, "Medium"), fill=(140, 140, 150))
d.text((30, 200), "Qidiruv tarixi", font=F(36, "Bold"), fill=(20, 20, 25))
Q = ["qo'shnim nega telefonimga qaraydi",
     "axlatni chiroyli suratga olish",
     "odamni uyigacha sezdirmay kuzatish",
     "tunda qanday jim yurish mumkin",
     "burun bilan ekran ishlaydimi",
     "axlat qopi qancha turadi",
     "soat 3 da uyg'otilgan odam nima deydi",
     "chaqaloqlik suratlarim nega g'alati",
     "axlat qopi bilan selfi"]
y = 280
for q in Q:
    d.ellipse((34, y + 6, 70, y + 42), outline=(150, 150, 160), width=3)
    d.line((52, y + 14, 52, y + 26), fill=(150, 150, 160), width=3); d.line((52, y + 26, 60, y + 32), fill=(150, 150, 160), width=3)
    lines = [q] if len(q) < 28 else [q[:q.rfind(" ", 0, 28)], q[q.rfind(" ", 0, 28) + 1:]]
    for i, l in enumerate(lines): d.text((90, y + 4 + i * 34), l, font=F(28, "Medium"), fill=(30, 30, 40))
    d.line((90, y + 22 + len(lines) * 34, W - 24, y + 22 + len(lines) * 34), fill=(225, 225, 230), width=2)
    y += 36 + len(lines) * 34
s.save(OUT + "search.png")

# ---------------- surat ko'rish (galereya) ----------------
for nm in ("baby", "trash", "bed"):
    p = OUT + nm + ".png"
    if not os.path.exists(p): continue
    g = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(g)
    im = Image.open(p).convert("RGB")
    sc_ = W / im.width; im = im.resize((W, int(im.height * sc_)), Image.LANCZOS)
    if im.height > H - 260: im = im.crop((0, (im.height - (H - 260)) // 2, W, (im.height - (H - 260)) // 2 + H - 260))
    g.paste(im, (0, 130 + (H - 260 - im.height) // 2))
    status(d)
    d.text((24, 76), "<", font=F(34, "SemiBold"), fill=(80, 150, 255))
    for i, x in enumerate((60, 190, 320, 450)):
        d.rounded_rectangle((x, H - 92, x + 30, H - 62), 6, outline=(80, 150, 255), width=3)
    g.save(OUT + "g_" + nm + ".png")
print("screens ok")
