# Oxirgi logo kartasi (2.5 s, 60 kadr, 1080x1920): oxirgi kadr xiralashib qorayadi, ZUCK FILMS logosi zarb bilan
# kattadan kichrayib chiqadi, qizil nur (glow) va diagonal yaltirash o'tadi, oxirida qorong'ilashadi.
# endcard.py <oxirgi_kadr.png> <logo_rgba.png> <chiqish_papka> [kadrlar=60]
import sys, os, math
import numpy as np
from PIL import Image, ImageFilter, ImageChops, ImageEnhance
last, logo_p, outd = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 60
os.makedirs(outd, exist_ok=True)
W, H = 1080, 1920
bg0 = Image.open(last).convert("RGB").resize((W, H), Image.LANCZOS)
logo = Image.open(logo_p).convert("RGBA")
LW = 900; logo = logo.resize((LW, int(logo.height * LW / logo.width)), Image.LANCZOS)
la = logo.split()[3]
# qizil nur: logoning xiralashgan qizil nusxasi
glow = Image.new("RGBA", logo.size, (255, 30, 20, 0)); glow.putalpha(la.filter(ImageFilter.GaussianBlur(28)))
pad = 120
glow_big = Image.new("RGBA", (logo.width + 2 * pad, logo.height + 2 * pad), (0, 0, 0, 0)); glow_big.paste(glow, (pad, pad), glow)
glow_big = glow_big.filter(ImageFilter.GaussianBlur(30))
def ease_out(t): return 1 - (1 - t) ** 3
blurs = {}
for i in range(N):
    t = i / 24.0
    # fon: xiralashadi va qorayadi
    k = min(1.0, i / 8)
    r = int(2 + 26 * k)
    if r not in blurs: blurs[r] = bg0.filter(ImageFilter.GaussianBlur(r))
    bg = ImageEnhance.Brightness(blurs[r]).enhance(1.0 - 0.72 * k)
    frame = bg.convert("RGBA")
    # logo masshtabi: 1.35 -> 1.0 (0..7 kadr), keyin sekin 1.0 -> 1.05
    if i < 8:
        s = 1.35 - 0.35 * ease_out(i / 7); a = ease_out(i / 7)
    else:
        s = 1.0 + 0.05 * (i - 8) / (N - 8); a = 1.0
    lw, lh = int(logo.width * s), int(logo.height * s)
    L_ = logo.resize((lw, lh), Image.LANCZOS)
    # diagonal yaltirash (12..34 kadr)
    if 12 <= i <= 34:
        p = (i - 12) / 22.0
        x = np.arange(lw)[None, :]; y = np.arange(lh)[:, None]
        c = -0.3 * lw + p * 1.6 * lw
        band = np.clip(1 - np.abs((x + 0.45 * y) - c) / (0.08 * lw), 0, 1) ** 2
        arr = np.asarray(L_).astype(np.float32)
        add = band[..., None] * 180 * (arr[..., 3:4] / 255.0)
        arr[..., :3] = np.clip(arr[..., :3] + add, 0, 255)
        L_ = Image.fromarray(arr.astype(np.uint8), "RGBA")
    if a < 1: L_.putalpha(L_.split()[3].point(lambda v: int(v * a)))
    cx, cy = W // 2, int(H * 0.47)
    # nur: zarbdan keyin kuchli, keyin pulsatsiya
    gp = (0.5 + 0.5 * math.sin(i / 5.0)) * 0.35 + 0.65 if i >= 8 else a
    gs = s * 1.05
    G = glow_big.resize((int(glow_big.width * gs), int(glow_big.height * gs)), Image.LANCZOS)
    G.putalpha(G.split()[3].point(lambda v: int(min(255, v * gp * 1.6))))
    frame.alpha_composite(G, (cx - G.width // 2, cy - G.height // 2))
    frame.alpha_composite(L_, (cx - lw // 2, cy - lh // 2))
    out = frame.convert("RGB")
    # zarb paytida oq chaqnash
    if 2 <= i <= 6:
        fl = (1 - (i - 2) / 5) * 0.55
        out = Image.blend(out, Image.new("RGB", (W, H), (255, 255, 255)), fl)
    # oxirida qorayish
    if i >= N - 10:
        out = ImageEnhance.Brightness(out).enhance(1 - (i - (N - 10)) / 10)
    out.save(os.path.join(outd, f"ec_{i + 1:04d}.png"))
print("ok", N)
