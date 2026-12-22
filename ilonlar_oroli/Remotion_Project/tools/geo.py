"""Renders the satellite zoom, satellite map stills and the sea-level scene from real open data."""
import math, os, sys, json, subprocess, numpy as np, cv2
from fetch_geo_util import xy, LAT, LON
OUT = "proj/public/geo"; os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080
cache = {}
def mosaic(z):
    if z not in cache:
        cx, cy = map(int, xy(LAT, LON, z)); m = np.zeros((7*256, 11*256, 3), np.uint8)
        for i, x in enumerate(range(cx-5, cx+6)):
            for j, y in enumerate(range(cy-3, cy+4)):
                p = f"tiles/s_{z}_{x}_{y}.jpg"
                if os.path.exists(p):
                    t = cv2.imread(p)
                    if t is not None: m[j*256:j*256+256, i*256:i*256+256] = t
        f = m.astype(np.float32); B_, G_, R_ = f[..., 0], f[..., 1], f[..., 2]
        e = np.zeros(m.shape[:2], np.float32)
        for i, x in enumerate(range(cx-5, cx+6)):
            for j, y in enumerate(range(cy-3, cy+4)):
                p = f"tiles/t_{z}_{x}_{y}.png"
                if os.path.exists(p):
                    t = cv2.imread(p).astype(np.float32); e[j*256:j*256+256, i*256:i*256+256] = t[..., 2]*256+t[..., 1]+t[..., 0]/256-32768
        land = cv2.dilate((e > 0.5).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=1 if z < 12 else z-10)
        if z >= 11:                      # close levels: drop SRTM noise islets, keep the island itself (component nearest the centre) + mainland
            nl, lab, st, ce = cv2.connectedComponentsWithStats(cv2.dilate((e > 0.5).astype(np.uint8), np.ones((3, 3), np.uint8))); X, Y = xy(LAT, LON, z); q = (X*256-(cx-5)*256, Y*256-(cy-3)*256)
            big = max(range(1, nl), key=lambda i: st[i, 4]/(1+np.hypot(*(ce[i]-q))))
            keep = [i for i in range(1, nl) if i == big or np.hypot(*(ce[i]-q)) > 600*2**(z-12)]
            land = np.isin(lab, keep).astype(np.uint8)
            if z >= 12:                  # inside that footprint follow the picture: vegetation/rock is brighter than the sea in green/red
                br = (cv2.GaussianBlur(R_+G_-B_*0.9, (0, 0), 1.2)); isl = (lab == big)
                s_ = br[cv2.dilate(isl.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=12) > 0]; th, _ = cv2.threshold(np.clip(s_, 0, 255).astype(np.uint8), 0, 255, cv2.THRESH_OTSU)
                near = cv2.dilate(isl.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=z-11)
                fg = ((br > th*0.85) & (near > 0)).astype(np.uint8); fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8), iterations=z-11)
                n2, l2, s2, _ = cv2.connectedComponentsWithStats(fg)
                if n2 > 1: land[isl] = 0; land[l2 == 1+int(np.argmax(s2[1:, 4]))] = 1
        k = 1-land
        k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1.6)
        sg = 34; w_ = cv2.GaussianBlur(k, (0, 0), sg)+1e-3; sm = cv2.GaussianBlur(f*k[..., None], (0, 0), sg)/w_[..., None]
        deep = np.float32([92, 52, 18]); sm = sm*0.45+deep*0.55
        m = np.clip(f*(1-k[..., None])*1.12+sm*k[..., None], 0, 255).astype(np.uint8)
        cache[z] = (m, (cx-5)*256, (cy-3)*256)
    return cache[z]
def sat(lat, lon, zf, w=W, h=H, zmax=14):
    def lay(z):
        m, ox, oy = mosaic(z); s = 2**(zf-z); X, Y = xy(lat, lon, z)
        px, py = X*256-ox, Y*256-oy
        return cv2.warpAffine(m, np.float32([[s, 0, w/2-px*s], [0, s, h/2-py*s]]), (w, h), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)
    z = max(3, min(zmax, math.floor(zf)+1)); a = lay(z)
    if z > 3:                            # the sharp level may not reach the frame edge: feather it into the next wider level
        _, ox, oy = mosaic(z); q = 2**(zf-z); X, Y = xy(lat, lon, z); x0, y0 = w/2-(X*256-ox)*q, h/2-(Y*256-oy)*q; x1, y1 = x0+11*256*q, y0+7*256*q
        if x0 > -40 or y0 > -40 or x1 < w+40 or y1 < h+40:
            gx = np.clip(np.minimum(np.arange(w)-x0-4, x1-4-np.arange(w))/60, 0, 1); gy = np.clip(np.minimum(np.arange(h)-y0-4, y1-4-np.arange(h))/60, 0, 1)
            c = (gy[:, None]*gx[None, :])[..., None]; a = (a*c+lay(z-1)*(1-c)).astype(np.uint8)
    f = zf-math.floor(zf)
    if z > 3 and z == math.floor(zf)+1 and f < 0.35:
        a = cv2.addWeighted(a, f/0.35, lay(z-1), 1-f/0.35, 0)
    a = a.astype(np.float32)/255; a = np.clip((a-0.5)*1.12+0.53, 0, 1); g = a.mean(2, keepdims=True); a = np.clip(g+(a-g)*1.15, 0, 1)
    return (a*255).astype(np.uint8)
def enc(name, gen, n, fps=30):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-g", "15", "-pix_fmt", "yuv420p", f"{OUT}/{name}.mp4"], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(gen(i, n).tobytes())
    p.stdin.close(); p.wait()
def dark(img, k=0.35):
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx-W/2)/(W/2), (yy-H/2)/(H/2)); return (img*(1-k*np.clip(r-0.5, 0, 1)[..., None])).astype(np.uint8)
def zoom(i, n):
    t = i/(n-1); e = 1-(1-t)**2.6; return dark(sat(LAT+0.0008, LON, 3.6+(15.25-3.6)*e))
def project(lat, lon, clat, clon, zf, w, h):
    s = 2**zf*256; a = xy(lat, lon, 0); b = xy(clat, clon, 0); return [(a[0]-b[0])*s+w/2, (a[1]-b[1])*s+h/2]
what = sys.argv[1]
if what == "zoom": enc("satzoom", zoom, 90)
if what == "stills":
    w, h = 2304, 1296; info = {}
    c = (-24.30, -46.62, 10.35)
    cv2.imwrite(f"{OUT}/coast.jpg", sat(*c, w, h, 10), [1, 93])
    pts = dict(island=(LAT, LON), itanhaem=(-24.187, -46.789), santos=(-23.96, -46.333), peruibe=(-24.32, -46.998), saopaulo=(-23.55, -46.633))
    info["coast"] = {k: project(*v, *c, w, h) for k, v in pts.items()}
    c = (LAT+0.0006, LON+0.0002, 15.6)
    cv2.imwrite(f"{OUT}/island.jpg", sat(*c, w, h), [1, 93])
    json.dump(info, open("proj/src/data/geo.json", "w"), indent=1)
    c = (-12, -50, 4.1)
    cv2.imwrite(f"{OUT}/brazil.jpg", sat(-20, -48, 5.0, w, h), [1, 93])
if what == "sea":
    z = 10; cx, cy = map(int, xy(LAT+0.15, LON-0.05, z)); E = np.zeros((5*256, 7*256), np.float32)
    for i, x in enumerate(range(cx-3, cx+4)):
        for j, y in enumerate(range(cy-2, cy+3)):
            t = cv2.imread(f"tiles/t_{z}_{x}_{y}.png").astype(np.float32); E[j*256:j*256+256, i*256:i*256+256] = t[..., 2]*256+t[..., 1]+t[..., 0]/256-32768
    ox, oy = (cx-3)*256, (cy-2)*256
    def P(lat, lon): X, Y = xy(lat, lon, z); return X*256-ox, Y*256-oy
    a, b = P(LAT, LON), P(-24.187, -46.789)
    line = [float(E[int(a[1]+(b[1]-a[1])*k/20), int(a[0]+(b[0]-a[0])*k/20)]) for k in range(21)]
    print("profile island->Itanhaem (m):", [round(v) for v in line]); print("max near island", E[int(a[1])-6:int(a[1])+7, int(a[0])-6:int(a[0])+7].max())
    # camera: window of 760x427 px around the strait, upscaled
    ww = 620; hh = ww*H/W; mx, my = (a[0]+b[0])/2+20, (a[1]+b[1])/2+8
    M = np.float32([[W/ww, 0, -(mx-ww/2)*W/ww], [0, W/ww, -(my-hh/2)*W/ww]])
    D = cv2.warpAffine(cv2.GaussianBlur(E, (0, 0), 1.1), M, (W, H), flags=cv2.INTER_CUBIC)
    soft = cv2.GaussianBlur(D, (0, 0), 24); q = np.clip((4-D)/3, 0, 1); q = cv2.GaussianBlur(q, (0, 0), 3); D = D*(1-q)+soft*q
    gx = cv2.Sobel(D, cv2.CV_32F, 1, 0, ksize=5)/60; gy = cv2.Sobel(D, cv2.CV_32F, 0, 1, ksize=5)/60
    shade = np.clip(1+(-gx-gy)*0.10, 0.45, 1.6)[..., None]
    rng = np.random.default_rng(3); tex = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 2.2)*0.5+cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 9)*2.2
    tex = (1+0.10*np.clip(tex/0.25, -2, 2)/2)[..., None]
    def ramp(v, stops):
        xs = [s[0] for s in stops]; return np.stack([np.interp(v, xs, [s[1][k] for s in stops]) for k in range(3)], -1).astype(np.float32)
    landc = ramp(D, [(-70, (70, 120, 130)), (-10, (70, 125, 118)), (0, (62, 118, 92)), (150, (48, 92, 58)), (900, (38, 66, 44))])*shade*tex
    A = (M@np.array([a[0], a[1], 1])).tolist(); B = (M@np.array([b[0], b[1], 1])).tolist()
    # the island is smaller than the elevation grid resolves at sea level: keep its real footprint from the satellite image (land mask) as a marker
    isl = np.zeros((H, W), np.uint8); cv2.ellipse(isl, (int(A[0]), int(A[1])), (11, 5), -60, 0, 360, 255, -1); isl = cv2.GaussianBlur(isl, (0, 0), 1.2)[..., None]/255.
    json.dump(dict(island=A, coast=B), open("proj/src/data/sea.json", "w"))
    lo = min(line)-6; print("lowest sea level used", lo)
    def f(i, n):
        t = i/(n-1); hold = 0.42; k = 0 if t < hold else min(1, (t-hold)/(0.93-hold)); k = k*k*(3-2*k); s = lo*(1-k)
        dep = np.clip(s-D, 0, 90); wat = ramp(dep, [(0, (175, 160, 88)), (6, (140, 112, 48)), (30, (98, 70, 26)), (90, (62, 40, 14))])*(0.9+0.1*shade)
        m = np.clip((s-D)/1.6+0.5, 0, 1)[..., None]*(1-isl); foam = np.exp(-((D-s)/1.4)**2)[..., None]*0.35
        img = landc*(1-m)+wat*m; img = img*(1-foam)+235*foam
        img = np.clip(img*1.05, 0, 255).astype(np.uint8); c = 1+0.05*t
        img = cv2.warpAffine(img, np.float32([[c, 0, (1-c)*A[0]], [0, c, (1-c)*A[1]]]), (W, H), flags=cv2.INTER_LINEAR); return img
    cv2.imwrite("sea0.jpg", f(0, 100)); cv2.imwrite("sea1.jpg", f(99, 100))
    json.dump(dict(island=A, coast=B, lo=lo), open("proj/src/data/sea.json", "w"))
    enc("sea", f, 270)
