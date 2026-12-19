# Test qog'ozi teksturalari (PIL): bosma varaq + qalamda belgilangan javoblar + qo'lda yozilgan "Jamol" (alohida alfa qatlam).
# paper_tex.py <chiqish_papka> <qo'lyozma_shrift.ttf>
# Chiqish: test_jamol.png (Jamol varag'i: ism yozilgan, hamma javob belgilangan), test_lewis.png (ism bo'sh, javoblar ko'chirilgan),
#          test_blank.png (boshqa partalar), name_jamol.png (faqat "Jamol" qo'lyozmasi, RGBA), name_box.json (UV dagi o'rni)
import sys, os, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT, HAND = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1240, 1754
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
fB = ImageFont.truetype(BOLD, 64); fM = ImageFont.truetype(BOLD, 40); fR = ImageFont.truetype(REG, 36); fS = ImageFont.truetype(REG, 30)
fH = ImageFont.truetype(HAND, 120)
INK = (25, 25, 30); PEN = (70, 70, 80)
NAME_X0, NAME_Y = 250, 260            # "Ism:" chizig'i
Q = [("2x + 5 = 15,  x = ?", ["4", "5", "10", "20"], 1),
     ("12 × 4 = ?", ["36", "44", "48", "52"], 2),
     ("√81 = ?", ["7", "8", "9", "11"], 2),
     ("3/4 + 1/4 = ?", ["1", "1/2", "4/8", "2"], 0),
     ("Uchburchak burchaklari yig'indisi?", ["90°", "180°", "270°", "360°"], 1),
     ("0.5 × 0.2 = ?", ["1", "0.01", "0.1", "0.7"], 2),
     ("200 ning 15% i = ?", ["15", "20", "30", "45"], 2),
     ("7² − 9 = ?", ["40", "49", "31", "58"], 0)]
def base():
    im = Image.new("RGB", (W, H), (246, 245, 240)); d = ImageDraw.Draw(im)
    # qog'oz tolasi
    rnd = random.Random(3)
    for _ in range(9000):
        x, y = rnd.randrange(W), rnd.randrange(H); c = rnd.randint(232, 246); d.point((x, y), (c, c, c - 3))
    d.text((W // 2, 110), "NAZORAT ISHI", font=fB, fill=INK, anchor="mm")
    d.text((W // 2, 180), "Matematika  ·  7-\"B\" sinf", font=fR, fill=(60, 60, 70), anchor="mm")
    d.text((90, NAME_Y), "Ism:", font=fM, fill=INK, anchor="ls")
    d.line((NAME_X0 - 60 + 40, NAME_Y + 8, 760, NAME_Y + 8), fill=INK, width=3)
    d.text((820, NAME_Y), "Sana: 19.12", font=fR, fill=INK, anchor="ls")
    d.line((80, 320, W - 80, 320), fill=INK, width=4)
    pos = []
    for i, (q, opts, ans) in enumerate(Q):
        y = 400 + i * 165
        d.text((90, y), f"{i + 1}.  {q}", font=fR, fill=INK, anchor="ls")
        row = []
        for k, o in enumerate(opts):
            x = 150 + k * 250
            d.ellipse((x - 26, y + 34, x + 26, y + 86), outline=INK, width=3)
            d.text((x, y + 60), "ABCD"[k], font=fS, fill=INK, anchor="mm")
            d.text((x + 45, y + 60), o, font=fR, fill=INK, anchor="lm")
            row.append((x, y + 60))
        pos.append((row, ans))
    d.text((W // 2, H - 70), "Omad!  :)", font=fS, fill=(90, 90, 100), anchor="mm")
    return im, pos
def mark(im, pos, n, seed):
    d = ImageDraw.Draw(im); rnd = random.Random(seed)
    for i, (row, ans) in enumerate(pos[:n]):
        x, y = row[ans]
        for k in range(3):                # qalam bilan bo'yalgan doira (qo'lda, notekis)
            r = 22 - k * 6
            d.ellipse((x - r + rnd.uniform(-2, 2), y - r + rnd.uniform(-2, 2), x + r, y + r), fill=PEN)
    return im
def hand_name(im_size):
    lay = Image.new("RGBA", im_size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((NAME_X0, NAME_Y + 2), "Jamol", font=fH, fill=(55, 55, 70, 255), anchor="ls")
    bb = lay.getbbox()
    lay = lay.filter(ImageFilter.GaussianBlur(0.8))
    return lay, bb
im, pos = base()
lay, bb = hand_name((W, H))
j = mark(im.copy(), pos, 8, 1); j.paste(lay, (0, 0), lay); j.save(os.path.join(OUT, "test_jamol.png"))
mark(im.copy(), pos, 8, 1).save(os.path.join(OUT, "test_lewis.png"))     # javoblar to'liq ko'chirilgan, ism bo'sh
mark(im.copy(), pos, 3, 7).save(os.path.join(OUT, "test_blank.png"))
lay.save(os.path.join(OUT, "name_jamol.png"))
json.dump({"u0": bb[0] / W, "u1": bb[2] / W, "v0": 1 - bb[3] / H, "v1": 1 - bb[1] / H}, open(os.path.join(OUT, "name_box.json"), "w"))
print("ok", bb)
