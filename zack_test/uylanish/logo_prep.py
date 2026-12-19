# Logo (qora fonli PNG) -> shaffof RGBA (alfa = yorqinlik), kesilgan. logo_prep.py <kirish.png> <chiqish.png>
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32) / 255.0
al = a.max(axis=2)
al = np.clip((al - 0.03) / 0.97, 0, 1)                 # qora fon -> 0
rgb = np.where(al[..., None] > 1e-3, a / np.maximum(al[..., None], 1e-3), 0)
rgb = np.clip(rgb, 0, 1)
out = np.dstack([rgb, al])
ys, xs = np.where(al > 0.04)
pad = 20
out = out[max(0, ys.min() - pad): ys.max() + pad, max(0, xs.min() - pad): xs.max() + pad]
Image.fromarray((out * 255).astype(np.uint8), "RGBA").save(sys.argv[2])
print(out.shape)
