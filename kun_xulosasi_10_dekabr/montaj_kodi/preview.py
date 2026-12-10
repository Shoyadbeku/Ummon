import sys, subprocess
from PIL import Image
import gfx
from edl import S, END
R = gfx.R
gfx.setup()
ts = [float(a) for a in sys.argv[1:]]
ims = []
for t in ts:
    i = max(k for k, s in enumerate(S) if s[0] <= t + 1e-6)
    lt = t - S[i][0]
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{max(lt,0):.3f}", "-i", f"{R}/seg/{i:03d}.mp4", "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    if len(raw) < 1920*1080*3: raw = bytes(1920*1080*3)
    ims.append(gfx.compose(round(t * 25), raw).convert("RGB"))
cols = 2; rows = (len(ims) + 1) // 2
sheet = Image.new("RGB", (960 * cols, 540 * rows))
for k, im in enumerate(ims): sheet.paste(im.resize((960, 540)), ((k % cols) * 960, (k // cols) * 540))
sheet.save(f"{R}/fr/preview.jpg", quality=85)
print("ok")
