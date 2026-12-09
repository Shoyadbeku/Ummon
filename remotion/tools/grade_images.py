"""
Per-image cinematic colour grade (DaVinci-style node chain, done in numpy).

Every frame is measured first and corrected individually, then pushed into one
shared "look", so all 60 paintings feel like the same film:

  1. Exposure correction      - median luminance pulled toward a common key
  2. White balance            - mid-tone cast moved part-way to a warm-neutral target
  3. Levels / black point     - natural blacks (not crushed), highlight roll-off shoulder
  4. Filmic contrast          - gentle S-curve in log-ish space
  5. Colour separation        - cool, slightly teal shadows / warm amber highlights
  6. Controlled saturation    - normalised per image, skin hues protected
  7. Shadow detail            - lift of the deepest tones to keep detail

Usage: python grade_images.py <src_dir> <dst_dir> [report.json]
"""
import json
import os
import sys

import numpy as np
from PIL import Image

TARGET_KEY = 0.40          # median luminance
TARGET_BAL = np.array([1.08, 1.0, 0.83])  # warm-neutral mid-tone ratio (R,G,B / G)
WB_STRENGTH = 0.5
TARGET_SAT = 0.30
BLACK = 0.03
WHITE = 0.965


def luma(x):
    return x[..., 0] * 0.2126 + x[..., 1] * 0.7152 + x[..., 2] * 0.0722


def rgb_to_hsv(x):
    mx = x.max(-1)
    mn = x.min(-1)
    d = mx - mn + 1e-6
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    s = d / (mx + 1e-6)
    return h, s, mx


def shoulder(x, start=0.8):
    """Soft highlight roll-off above `start`."""
    over = np.maximum(x - start, 0)
    room = 1 - start
    return np.where(x > start, start + room * (1 - np.exp(-over / room)), x)


def grade(img):
    x = np.asarray(img).astype(np.float32) / 255.0
    rep = {}

    # 1. exposure
    L = luma(x)
    med = float(np.median(L))
    gain = (TARGET_KEY / max(med, 1e-3)) ** 0.6
    gain = float(np.clip(gain, 0.8, 1.35))
    x = x * gain
    rep["exposure_gain"] = round(gain, 3)

    # 2. white balance on mid-tones
    L = luma(x)
    mid = (L > 0.2) & (L < 0.8)
    m = x[mid].mean(0) if mid.sum() > 1000 else x.reshape(-1, 3).mean(0)
    bal = m / m[1]
    corr = (TARGET_BAL / bal) ** WB_STRENGTH
    corr = np.clip(corr, 0.8, 1.25)
    x = x * corr
    rep["wb"] = [round(float(c), 3) for c in corr]

    # 3. levels with natural black and highlight roll-off
    L = luma(x)
    lo, hi = np.percentile(L, [0.4, 99.6])
    x = (x - lo) / max(hi - lo, 1e-3)
    x = BLACK + (WHITE - BLACK) * x
    x = shoulder(np.clip(x, 0, None), 0.78)
    x = np.clip(x, 0, 1)

    # 4. filmic S-curve (contrast) around mid grey
    pivot = 0.45
    k = 1.18
    xs = np.where(x < pivot,
                  pivot * (x / pivot) ** k,
                  1 - (1 - pivot) * ((1 - x) / (1 - pivot)) ** k)
    x = 0.75 * xs + 0.25 * x

    # 7. shadow detail lift (after contrast so blacks stay natural, not grey)
    L = luma(x)
    lift = 0.04 * np.exp(-L / 0.08)
    x = x + lift[..., None]

    # 5. colour separation (split toning)
    L = luma(x)[..., None]
    sh = np.clip(1 - L / 0.45, 0, 1) ** 1.5
    hl = np.clip((L - 0.55) / 0.45, 0, 1) ** 1.3
    x = x + sh * np.array([-0.018, 0.004, 0.022]) + hl * np.array([0.022, 0.008, -0.02])

    # 6. controlled saturation with skin protection
    x = np.clip(x, 0, 1)
    h, s, v = rgb_to_hsv(x)
    cur = float(np.mean(s[(v > 0.15)]))
    sat_gain = float(np.clip((TARGET_SAT / max(cur, 1e-3)) ** 0.7, 0.75, 1.2))
    skin = np.exp(-((h - 0.07) / 0.045) ** 2) * (s > 0.15) * (s < 0.7)
    g = sat_gain * (1 - skin * 0.6) + 1.0 * skin * 0.6
    Lc = luma(x)[..., None]
    x = Lc + (x - Lc) * g[..., None]
    rep["sat_in"] = round(cur, 3)
    rep["sat_gain"] = round(sat_gain, 3)

    x = np.clip(x, 0, 1)
    rep["median_out"] = round(float(np.median(luma(x))), 3)
    return Image.fromarray((x * 255 + 0.5).astype(np.uint8)), rep


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    os.makedirs(dst, exist_ok=True)
    report = {}
    for f in sorted(os.listdir(src)):
        if not f.lower().endswith((".jpg", ".jpeg", ".png")):
            continue
        im = Image.open(os.path.join(src, f)).convert("RGB")
        out, rep = grade(im)
        out.save(os.path.join(dst, os.path.splitext(f)[0] + ".jpg"), quality=93, subsampling=0)
        report[f] = rep
        print(f, rep, flush=True)
    if len(sys.argv) > 3:
        json.dump(report, open(sys.argv[3], "w"), indent=1)
