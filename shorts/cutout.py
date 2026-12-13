"""Turn white-background character images (assets/src/*.jpg) into transparent PNGs.

- background = near-white region connected to the border (head interior stays white)
- edge pixels become black with alpha = darkness (outlines are black, so no white fringe)
- all expressions of one character are cropped to one shared box so they stay aligned
- writes a blink variant for characters listed in BLINK (eyes painted over with a line)
"""
import glob, json, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, OUT = os.path.join(HERE, "assets", "src"), os.path.join(HERE, "assets", "chars")
BLINK = ["guard_neutral"]
# seed points (source-image pixels) inside white pockets that are background, not skin
POCKETS = {"guard_wink_diamond": [(420, 1287)], "thief_grin_diamond": [(420, 1312)]}


def cut(path):
    rgb = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    lum = rgb.mean(2)
    white = rgb.min(2) > 228
    lab, _ = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    # enclosed background pockets (e.g. between a raised arm and the head), given as seed points
    for x, y in POCKETS.get(os.path.basename(path)[:-4], []):
        if lab[y, x]:
            bg |= lab == lab[y, x]
    alpha = np.where(bg, 0.0, 1.0)
    ring = ndimage.binary_dilation(bg, iterations=3) & ~bg
    edge_a = np.clip((255 - lum) / 200.0, 0, 1)
    alpha[ring] = edge_a[ring]
    out = rgb.copy()
    out[ring] = 0                                # edge colour → outline black
    rgba = np.dstack([out, alpha * 255]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def blink(im):
    """Find the two dark eye blobs in the upper face and replace them with short lines."""
    a = np.asarray(im).astype(np.int32)
    h, w = a.shape[:2]
    dark = (a[..., :3].max(2) < 60) & (a[..., 3] > 200)
    y0, y1 = int(h * .28), int(h * .38)
    lab, n = ndimage.label(dark[y0:y1])
    blobs = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        bh, bw = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if 30 < bh < 140 and 20 < bw < 90 and bh > bw:         # tall ovals = eyes
            blobs.append((sl[0].start + y0, sl[0].stop + y0, sl[1].start, sl[1].stop))
    d = ImageDraw.Draw(im)
    for t, b, l, r in blobs[:2]:
        skin = tuple(a[t - 6, (l + r) // 2, :3])
        d.ellipse([l - 4, t - 4, r + 4, b + 4], fill=skin + (255,))
        cy = (t + b) // 2 + 10
        d.line([l - 10, cy, r + 10, cy], fill=(15, 15, 15, 255), width=14)
    return im, len(blobs)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ims = {os.path.basename(f)[:-4]: cut(f) for f in sorted(glob.glob(os.path.join(SRC, "*.jpg")))}
    for name in BLINK:
        b, n = blink(ims[name].copy())
        print("blink", name, "eyes found:", n)
        ims[name + "_blink"] = b
    groups = {}
    for k in ims:
        groups.setdefault(k.split("_")[0], []).append(k)
    meta = {}
    for g, names in groups.items():
        boxes = np.array([ims[n].getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox() for n in names])
        box = (boxes[:, 0].min() - 8, boxes[:, 1].min() - 8, boxes[:, 2].max() + 8, boxes[:, 3].max() + 4)
        for n in names:
            c = ims[n].crop(box)
            c.save(os.path.join(OUT, n + ".png"))
            meta[n] = {"w": c.width, "h": c.height}
    json.dump(meta, open(os.path.join(OUT, "meta.json"), "w"), indent=1)
    print(meta)
