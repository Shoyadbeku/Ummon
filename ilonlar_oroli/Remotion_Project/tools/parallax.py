"""2.5D depth-parallax camera moves on authentic photographs (Depth Anything V2 small, ONNX, CPU).
The picture content is never altered - only a small virtual camera move is applied.
usage: parallax.py <jobs.json> <worker> <workers>"""
import sys, json, os, subprocess, numpy as np, cv2, onnxruntime as ort
W, H, FPS = 1920, 1080, 30
jobs = json.load(open(sys.argv[1])); cv2.setNumThreads(1); me, n = int(sys.argv[2]), int(sys.argv[3])
so = ort.SessionOptions(); so.intra_op_num_threads = 1; sess = None
def depth(img, key):
    global sess
    p = f"depth/{key}.npy"
    if os.path.exists(p): return np.load(p)
    if sess is None: sess = ort.InferenceSession("model/da2s.onnx", so)
    h, w = img.shape[:2]; s = 518/min(h, w); hh, ww = round(h*s/14)*14, round(w*s/14)*14
    x = cv2.cvtColor(cv2.resize(img, (ww, hh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32)/255
    x = ((x-[0.485, 0.456, 0.406])/[0.229, 0.224, 0.225]).astype(np.float32).transpose(2, 0, 1)[None]
    d = sess.run(None, {sess.get_inputs()[0].name: x})[0].squeeze(); d = (d-d.min())/(d.max()-d.min()+1e-6)
    os.makedirs("depth", exist_ok=True); q=f"depth/.{os.getpid()}.npy"; np.save(q, d.astype(np.float32)); os.replace(q, p); return d
def render(j):
    out = f"proj/public/clips/{j['file']}"
    if os.path.exists(out) and os.path.getsize(out) > 5000: return
    img = cv2.imread(j["src"]); h, w = img.shape[:2]
    if j.get("crop"): x0, y0, x1, y1 = j["crop"]; img = img[int(y0*h):int(y1*h), int(x0*w):int(x1*w)]; h, w = img.shape[:2]
    d = depth(img, j["key"])
    fx, fy = j.get("focus", [0.5, 0.5])
    ow, oh = int(W*1.16), int(H*1.16); s = max(ow/w, oh/h); rw, rh = int(w*s+1), int(h*s+1)
    im = cv2.resize(img, (rw, rh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    if s > 1.3: im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 2.0), -0.35, 0)
    x0 = int(np.clip(fx*rw-ow/2, 0, rw-ow)); y0 = int(np.clip(fy*rh-oh/2, 0, rh-oh)); im = im[y0:y0+oh, x0:x0+ow]
    d = cv2.resize(d, (rw, rh), interpolation=cv2.INTER_CUBIC)[y0:y0+oh, x0:x0+ow]
    d = cv2.dilate(d, np.ones((9, 9), np.uint8)); d = cv2.GaussianBlur(d, (0, 0), 9); d -= np.median(d)
    N = round(j["dur"]*FPS); m = j.get("move", "in"); amp = j.get("amp", 30)
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); cx, cy = W/2, H/2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "15", "-threads", "1", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    dv = cv2.resize(d[(oh-H)//2:(oh-H)//2+H, (ow-W)//2:(ow-W)//2+W], (W, H))
    for i in range(N):
        t = i/max(1, N-1); e = t; k = 2*e-1
        z = {"in": 1.0+0.09*e, "out": 1.10-0.09*e}.get(m, 1.05); px = {"l": k, "r": -k}.get(m, 0.35*k); py = {"u": k, "d": -k}.get(m, 0)
        zd = (z-1.05)*1.5
        sx = (gx-cx)/(z*(1+zd*dv))+ow/2+px*amp*(0.35+dv); sy = (gy-cy)/(z*(1+zd*dv))+oh/2+py*amp*(0.35+dv)
        p.stdin.write(cv2.remap(im, sx.astype(np.float32), sy.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).tobytes())
    p.stdin.close(); p.wait(); print(j["file"], flush=True)
os.makedirs("proj/public/clips", exist_ok=True)
for i, j in enumerate(jobs):
    if i % n == me: render(j)
