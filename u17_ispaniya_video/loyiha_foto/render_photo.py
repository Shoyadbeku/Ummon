import subprocess, os, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edl import SCENES, FPS

OUT = "build/psegs"; os.makedirs(OUT, exist_ok=True); os.makedirs("build/pstill", exist_ok=True)
LOOK = {
    "n": "eq=contrast=1.06:saturation=1.08,vignette=angle=PI/5",
    "d": "eq=contrast=1.14:saturation=0.80:brightness=-0.035,colorbalance=bs=0.06:bm=0.02:bh=-0.03,vignette=angle=PI/4",
    "a": "hue=s=0.22,eq=contrast=1.12:brightness=-0.02,colorchannelmixer=rr=0.95:rg=0.08:gg=0.92:gb=0.05:bb=0.82,noise=alls=14:allf=t,vignette=angle=PI/3.5",
    "b": "eq=brightness=-0.16:saturation=0.65,vignette=angle=PI/4",
    "n2": "",
}
BW, BH = 2880, 1620  # working canvas (1.5x of 1080p) for smooth sub-pixel motion

def still(pid, fx=0.5, fy=0.45, blur=False):
    im = Image.open(f"photos/img/{pid}.jpg").convert("RGB")
    w, h = im.size
    tw, th = (w, round(w * 9 / 16)) if w / h < 16 / 9 else (round(h * 16 / 9), h)
    x = int(max(0, min(w - tw, fx * w - tw / 2))); y = int(max(0, min(h - th, fy * h - th / 2)))
    im = im.crop((x, y, x + tw, y + th)).resize((BW, BH), Image.LANCZOS)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(28))
    fn = f"build/pstill/{pid}_{fx:.2f}_{fy:.2f}{'_b' if blur else ''}.png"
    im.save(fn)
    return fn

def job(i):
    t0, t1, pid, motion, look, note = SCENES[i]
    n = round(t1 * FPS) - round(t0 * FPS)
    out = f"{OUT}/s{i:03d}.mp4"
    if pid is None:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0x05070c:s=1920x1080:r={FPS}", "-frames:v", str(n)]
    else:
        mv, _, foc = motion.partition("@")
        fx, fy = (float(v) for v in foc.split(",")) if foc else (0.5, 0.45)
        src = still(pid, fx, fy, blur=(look == "b"))
        N = max(n - 1, 1)
        Z = 0.14
        if mv == "in":
            z = f"1+{Z}*on/{N}"; px = "0.5"; py = "0.5"
        elif mv == "out":
            z = f"{1+Z}-{Z}*on/{N}"; px = "0.5"; py = "0.5"
        elif mv == "l":
            z = f"{1+Z}"; px = f"1-on/{N}"; py = "0.5"
        else:
            z = f"{1+Z}"; px = f"on/{N}"; py = "0.5"
        zp = (f"zoompan=z='{z}':x='(iw-iw/zoom)*({px})':y='(ih-ih/zoom)*({py})':d={n}:s=1920x1080:fps={FPS}")
        vf = f"{zp},{LOOK[look]},setsar=1,format=yuv420p".replace(",,", ",")
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS), "-i", src, "-vf", vf, "-frames:v", str(n)]
    cmd += ["-r", str(FPS), "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", out]
    subprocess.run(cmd, check=True)
    return i, n

if __name__ == "__main__":
    idx = range(len(SCENES)) if len(sys.argv) < 2 else [int(a) for a in sys.argv[1:]]
    with ThreadPoolExecutor(4) as ex:
        for i, n in ex.map(job, idx):
            pass
    with open("build/pconcat.txt", "w") as f:
        for i in range(len(SCENES)):
            f.write(f"file 'psegs/s{i:03d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "build/pconcat.txt", "-c", "copy", "build/base.mp4"], check=True)
    print("base done")
