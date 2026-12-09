"""Monocular depth maps (Depth-Anything-V2-Small) for 2.5D parallax.
Writes a soft foreground matte per image: white = near subject, black = far.
Usage: python depth_maps.py <graded_dir> <out_dir>"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from transformers import pipeline

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
for f in sorted(os.listdir(src)):
    if not f.endswith(".jpg"):
        continue
    im = Image.open(os.path.join(src, f)).convert("RGB")
    d = np.asarray(pipe(im.resize((960, 540)))["depth"].resize((1920, 1080), Image.BICUBIC)).astype(np.float32)
    d = (d - d.min()) / (np.ptp(d) + 1e-6)          # 1 = near
    # foreground matte: nearest ~30% of the depth range, feathered
    thr = np.percentile(d, 72)
    m = np.clip((d - thr) / 0.12 + 0.5, 0, 1)
    mi = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    # store as PNG alpha on the graded image -> foreground layer
    rgba = im.copy(); rgba.putalpha(mi)
    rgba.resize((1920, 1080)).save(os.path.join(dst, f.replace(".jpg", ".png")), optimize=True)
    print(f, round(float(m.mean()), 3), flush=True)
