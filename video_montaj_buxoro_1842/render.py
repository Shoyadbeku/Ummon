# Cinematic documentary renderer: Ken Burns + 2.5D depth parallax + grading + particles + transitions.
# Usage: python3 render.py timeline.json start_frame end_frame out.mp4
import json, sys, math, os, glob
import numpy as np, cv2

W, H, FPS = 1920, 1080, 30
IMG_DIR = "../imgs"
DEP_DIR = "depthmaps"
cv2.setNumThreads(1)

TL = json.load(open(sys.argv[1]))
F0, F1 = int(sys.argv[2]), int(sys.argv[3])
OUT = sys.argv[4]

files = sorted(glob.glob(IMG_DIR + "/*.jpg"))
def imgpath(n): return files[n - 1]

def ease(u, kind="io"):
    u = min(max(u, 0.0), 1.0)
    if kind == "lin": return u
    if kind == "out": return 1 - (1 - u) ** 2.2
    return 0.5 - 0.5 * math.cos(math.pi * u)

# ---------------- grading ----------------
def grade(img, style):
    x = img.astype(np.float32) / 255.0
    lum = (0.2126 * x[..., 2] + 0.7152 * x[..., 1] + 0.0722 * x[..., 0])[..., None]
    sat = {"warm": 0.90, "cold": 0.78, "dark": 0.82, "modern": 0.97, "sepia": 0.55}[style]
    x = lum + (x - lum) * sat
    # filmic S-curve
    c = {"warm": 0.20, "cold": 0.18, "dark": 0.24, "modern": 0.12, "sepia": 0.18}[style]
    x = np.clip(x, 0, 1)
    x = x + c * (x - 0.5) * (1 - np.abs(2 * x - 1))
    # split tone (BGR): shadows teal, highlights amber
    sh = np.clip(1 - lum * 2.2, 0, 1)
    hi = np.clip(lum * 1.8 - 0.8, 0, 1)
    tones = {
        "warm":  ((0.035, 0.018, -0.005), (-0.030, 0.008, 0.035)),
        "cold":  ((0.050, 0.020, -0.010), (0.010, 0.010, 0.000)),
        "dark":  ((0.040, 0.020, 0.000), (-0.030, 0.010, 0.040)),
        "modern":((0.020, 0.010, 0.000), (-0.015, 0.005, 0.020)),
        "sepia": ((0.000, 0.010, 0.020), (-0.060, 0.000, 0.050)),
    }[style]
    x = x + sh * np.array(tones[0], np.float32) + hi * np.array(tones[1], np.float32)
    # lifted blacks / soft highlight roll-off
    x = 0.022 + x * 0.965
    return np.clip(x * 255, 0, 255).astype(np.uint8)

# ---------------- textures ----------------
rng_global = np.random.default_rng(7)
def fractal_noise(w, h, seed, octaves=5):
    r = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        sx = 2 ** (o + 2); sy = max(2, sx * h // w)
        n = r.random((sy, sx)).astype(np.float32)
        n3 = np.tile(n, (3, 3))
        big = cv2.resize(n3, (3 * w, 3 * h), interpolation=cv2.INTER_CUBIC)
        acc += amp * big[h:2 * h, w:2 * w]
        tot += amp; amp *= 0.55
    acc /= tot
    acc = (acc - acc.min()) / (acc.max() - acc.min())
    return acc

FOG = None
def fog_tex():
    global FOG
    if FOG is None:
        FOG = cv2.resize(fractal_noise(1024, 576, 11), (W, H), interpolation=cv2.INTER_LINEAR)
    return FOG

GRAIN = [cv2.GaussianBlur(np.random.default_rng(100 + i).normal(0, 1, (H, W)).astype(np.float32), (3, 3), 0.7) for i in range(6)]

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r2 = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
VIGNETTE = (1 - 0.38 * np.clip(r2 - 0.25, 0, None) ** 1.1)[..., None].astype(np.float32)

# ---------------- scene cache ----------------
CACHE = {}
SCALE_UP = 2.0
def load_scene(sc):
    key = (sc["img"], sc.get("grade", "warm"))
    if key in CACHE: return CACHE[key]
    if len(CACHE) > 6: CACHE.clear()
    p = imgpath(sc["img"])
    im = cv2.imread(p)
    im = grade(im, sc.get("grade", "warm"))
    h0, w0 = im.shape[:2]
    big = cv2.resize(im, (int(w0 * SCALE_UP), int(h0 * SCALE_UP)), interpolation=cv2.INTER_LANCZOS4)
    big = cv2.addWeighted(big, 1.35, cv2.GaussianBlur(big, (0, 0), 2.0), -0.35, 0)
    dp = os.path.join(DEP_DIR, os.path.basename(p).replace(".jpg", ".png"))
    d = cv2.imread(dp, -1).astype(np.float32) / 65535.0
    d = cv2.dilate(d, np.ones((9, 9), np.uint8))
    d = cv2.GaussianBlur(d, (0, 0), 6)
    d = cv2.resize(d, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_LINEAR)
    d -= np.median(d)
    d = d.astype(np.float32)
    CACHE[key] = (big, d)
    return CACHE[key]

def scene_frame(sc, t):
    big, dep = load_scene(sc)
    bh, bw = big.shape[:2]
    a, b = sc["t0"], sc["t1"]
    u = ease((t - a) / max(b - a, 1e-3), sc.get("ease", "io"))
    z = sc["z0"] + (sc["z1"] - sc["z0"]) * u
    cx = sc["x0"] + (sc["x1"] - sc["x0"]) * u
    cy = sc["y0"] + (sc["y1"] - sc["y0"]) * u
    # base scale: fit image to cover frame
    cover = max(W / bw, H / bh)
    s = cover * z
    vw, vh = W / s, H / s  # visible window in source pixels
    # clamp center so we never show borders (with parallax margin)
    marg = abs(sc.get("par", 0)) * SCALE_UP * 1.2
    cxp = np.clip(cx * bw, vw / 2 + marg, bw - vw / 2 - marg) if vw / 2 + marg < bw / 2 else bw / 2
    cyp = np.clip(cy * bh, vh / 2 + marg * 0.6, bh - vh / 2 - marg * 0.6) if vh / 2 + marg * 0.6 < bh / 2 else bh / 2
    # micro handheld drift
    sh = sc.get("shake", 0.0)
    if sh:
        cxp += sh * (math.sin(t * 1.3 + 1) + 0.5 * math.sin(t * 2.9)) * 2
        cyp += sh * (math.sin(t * 1.7) + 0.5 * math.sin(t * 3.7 + 2)) * 2
    par = sc.get("par", 0)
    if par == 0:
        M = np.array([[s, 0, W / 2 - s * cxp], [0, s, H / 2 - s * cyp]], np.float32)
        return cv2.warpAffine(big, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    s = np.float32(s); cxp = np.float32(cxp); cyp = np.float32(cyp)
    mx = (xx - np.float32(W / 2)) / s + cxp
    my = (yy - np.float32(H / 2)) / s + cyp
    D = cv2.remap(dep, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    pu = (u - 0.5) * 2  # -1..1
    pdx, pdy = sc.get("pdir", (1.0, 0.0))
    amt = par * SCALE_UP * pu
    mx = mx - D * np.float32(amt * pdx)
    my = my - D * np.float32(amt * pdy)
    return cv2.remap(big, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------- effects ----------------
def particles(frame, sc, t, kind):
    seed = sc["img"] * 31 + {"dust": 1, "snow": 2, "embers": 3, "sand": 4}[kind]
    r = np.random.default_rng(seed)
    if kind == "dust":
        N = 140; layer_scale = 2
        x0 = r.random(N) * W; y0 = r.random(N) * H
        vx = r.normal(8, 6, N); vy = r.normal(-4, 4, N)
        sz = r.random(N) ** 3 * 3.0 + 0.6
        br = r.random(N) * 0.55 + 0.25
        col = (190, 220, 255)
    elif kind == "sand":
        N = 260; layer_scale = 2
        x0 = r.random(N) * W; y0 = r.random(N) * H
        vx = r.normal(120, 40, N); vy = r.normal(6, 8, N)
        sz = r.random(N) ** 2 * 1.8 + 0.5
        br = r.random(N) * 0.4 + 0.15
        col = (150, 200, 235)
    elif kind == "snow":
        N = 420; layer_scale = 2
        x0 = r.random(N) * W; y0 = r.random(N) * H
        vx = r.normal(-40, 25, N); vy = r.normal(70, 25, N) * (0.5 + r.random(N))
        sz = r.random(N) ** 2.5 * 4.0 + 0.8
        br = r.random(N) * 0.5 + 0.45
        col = (255, 250, 245)
    else:  # embers
        N = 60; layer_scale = 2
        x0 = r.random(N) * W; y0 = r.random(N) * H
        vx = r.normal(5, 10, N); vy = r.normal(-45, 15, N)
        sz = r.random(N) * 1.8 + 0.8
        br = r.random(N) * 0.6 + 0.4
        col = (60, 150, 255)
    ph = r.random(N) * 6.28
    tt = t - sc["t0"]
    x = (x0 + vx * tt + 14 * np.sin(tt * 0.7 + ph)) % (W + 40) - 20
    y = (y0 + vy * tt + 10 * np.sin(tt * 0.5 + ph * 1.7)) % (H + 40) - 20
    tw = br * (0.75 + 0.25 * np.sin(tt * 2.0 + ph * 3))
    lw, lh = W // layer_scale, H // layer_scale
    layer = np.zeros((lh, lw), np.float32)
    for i in range(N):
        cv2.circle(layer, (int(x[i] / layer_scale), int(y[i] / layer_scale)), max(1, int(sz[i] / layer_scale + 0.5)), float(tw[i]), -1, cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (0, 0), 1.0 if kind != "dust" else 1.4)
    layer = cv2.resize(layer, (W, H), interpolation=cv2.INTER_LINEAR)
    a = sc.get(kind + "_amt", 1.0) * (0.55 if kind == "dust" else 0.8)
    add = layer[..., None] * np.array(col, np.float32)[None, None] * a
    return frame + add

def fog(frame, sc, t):
    tex = fog_tex()
    amt = sc.get("fog_amt", 0.18)
    tt = t - sc["t0"]
    off = int((tt * 18 + sc["img"] * 137) % W)
    n = np.roll(tex, off, axis=1)
    # stronger near the bottom (ground haze)
    grad = np.linspace(0.6, 1.0, H, dtype=np.float32)[:, None]
    alpha = (n * grad * amt)[..., None]
    col = np.array(sc.get("fog_col", (170, 190, 205)), np.float32)
    return frame * (1 - alpha) + col * alpha

def leak(frame, sc, t):
    tt = (t - sc["t0"]) / max(sc["t1"] - sc["t0"], 1e-3)
    px = W * (-0.1 + 1.2 * tt) if sc.get("leak_dir", 1) > 0 else W * (1.1 - 1.2 * tt)
    py = H * 0.15
    d2 = ((xx - px) / (W * 0.55)) ** 2 + ((yy - py) / (H * 0.7)) ** 2
    g = np.exp(-d2)[..., None]
    amt = sc.get("leak_amt", 0.16) * (0.6 + 0.4 * math.sin(t * 0.8))
    return frame + g * np.array((40, 120, 255), np.float32) * amt

RAYS = {}
def rays(frame, sc, t):
    key = sc["img"]
    if key not in RAYS:
        r = np.random.default_rng(key)
        lay = np.zeros((H // 2, W // 2), np.float32)
        ox, oy = sc.get("ray_src", (0.5, 0.0))
        ox *= W / 2; oy *= H / 2
        for i in range(26):
            ang = math.radians(90 + r.normal(0, 18))
            L = 1400
            w = r.uniform(0.01, 0.035)
            p1 = (ox + L * math.cos(ang - w), oy + L * math.sin(ang - w))
            p2 = (ox + L * math.cos(ang + w), oy + L * math.sin(ang + w))
            pts = np.array([[ox, oy], p1, p2], np.int32)
            cv2.fillConvexPoly(lay, pts, float(r.uniform(0.2, 1.0)))
        lay = cv2.GaussianBlur(lay, (0, 0), 9)
        fall = np.exp(-(((np.mgrid[0:H // 2, 0:W // 2][0] - oy) / (H * 0.45)) ** 2)).astype(np.float32)
        RAYS[key] = cv2.resize(lay * fall, (W, H))
    amt = sc.get("ray_amt", 0.22) * (0.8 + 0.2 * math.sin(t * 0.9) + 0.06 * math.sin(t * 5.1))
    return frame + RAYS[key][..., None] * np.array((200, 225, 255), np.float32) * amt

def flicker(frame, sc, t):
    v = 1 + sc.get("flick_amt", 0.05) * (0.6 * math.sin(t * 9.1) + 0.3 * math.sin(t * 23.7 + 1) + 0.4 * math.sin(t * 3.3))
    return frame * np.array((v * 0.985, v, v * 1.02), np.float32)

def render_scene(sc, t):
    f = scene_frame(sc, t).astype(np.float32)
    fx = sc.get("fx", [])
    if "fog" in fx: f = fog(f, sc, t)
    if "rays" in fx: f = rays(f, sc, t)
    if "flicker" in fx: f = flicker(f, sc, t)
    if "leak" in fx: f = leak(f, sc, t)
    for k in ("dust", "sand", "snow", "embers"):
        if k in fx: f = particles(f, sc, t, k)
    return f

def hblur(f, k):
    k = int(k) | 1
    if k < 3: return f
    return cv2.blur(f, (k, 1))

# ---------------- timeline ----------------
scenes = TL["scenes"]
trans = TL["transitions"]   # list for boundary between scenes i and i+1: {"type","dur","at"}
TOTAL = TL["total"]

def frame_at(t):
    # find active scenes
    act = [i for i, sc in enumerate(scenes) if sc["t0"] <= t < sc["t1"]]
    if not act:
        act = [len(scenes) - 1]
    if len(act) == 1:
        i = act[0]
        f = render_scene(scenes[i], t)
        # flash/whip/black transitions that touch only one scene are handled in two-scene branch
        for j, tr in enumerate(trans):
            a = tr["at"] - tr["dur"] / 2; b = tr["at"] + tr["dur"] / 2
            if a <= t < b and tr["type"] in ("black", "flash"):
                pass
    else:
        i, k = act[0], act[-1]
        tr = trans[i]
        a = tr["at"] - tr["dur"] / 2; d = tr["dur"]
        u = min(max((t - a) / d, 0), 1)
        A = render_scene(scenes[i], t); B = render_scene(scenes[k], t)
        typ = tr["type"]
        if typ == "x":
            e = ease(u)
            f = A * (1 - e) + B * e
        elif typ == "black":
            if u < 0.5: f = A * (1 - ease(u * 2)) ** 1.5
            else: f = B * ease((u - 0.5) * 2) ** 1.2
        elif typ == "flash":
            e = ease(u)
            f = A * (1 - e) + B * e
            fl = math.exp(-((u - 0.5) / 0.16) ** 2)
            f = f + fl * np.array((235, 245, 255), np.float32) * 0.9
        elif typ == "whip":
            e = ease(u)
            sh = int(W * 0.35 * math.sin(math.pi * u))
            blur = 2 + 160 * math.sin(math.pi * u)
            if u < 0.5:
                f = np.roll(A, -sh, axis=1)
            else:
                f = np.roll(B, sh, axis=1)
            f = hblur(f, blur)
        elif typ == "burn":  # warm light-leak dissolve
            e = ease(u)
            f = A * (1 - e) + B * e
            fl = math.sin(math.pi * u)
            d2 = ((xx - W * (0.2 + 0.6 * u)) / (W * 0.6)) ** 2 + ((yy - H * 0.4) / (H * 0.8)) ** 2
            f = f + np.exp(-d2)[..., None] * np.array((60, 150, 255), np.float32) * fl * 0.55
        else:
            f = B if u >= 0.5 else A
    # global
    f = f * VIGNETTE
    # global fades / hits
    for h in TL.get("hits", []):  # brief flashes on impacts
        dt = t - h["t"]
        if 0 <= dt < 0.5:
            f = f + math.exp(-dt / 0.09) * h.get("amt", 0.6) * np.array((235, 245, 255), np.float32)
    if t < TL.get("fadein", 0):
        f = f * (t / TL["fadein"])
    fo = TL.get("fadeout_start", 1e9)
    if t > fo:
        f = f * max(0.0, 1 - (t - fo) / (TOTAL - fo))
    gi = int(t * FPS) % len(GRAIN)
    f = f + GRAIN[gi][..., None] * TL.get("grain", 3.2)
    # letterbox
    lb = 0.0
    for seg in TL.get("letterbox", []):
        if seg[0] <= t < seg[1]:
            lb = seg[2] if t < seg[1] - seg[3] else seg[2] * ease((seg[1] - t) / seg[3])
    out = np.clip(f, 0, 255).astype(np.uint8)
    if lb > 0:
        bh = int(lb)
        out[:bh] = 0; out[H - bh:] = 0
    return out

if __name__ == "__main__":
    import subprocess
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", OUT]
    if OUT.endswith(".png"):
        t = F0 / FPS
        cv2.imwrite(OUT, frame_at(t)); sys.exit()
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(F0, F1):
        p.stdin.write(frame_at(fi / FPS).tobytes())
        if fi % 300 == 0: print(OUT, fi, flush=True)
    p.stdin.close(); p.wait()
