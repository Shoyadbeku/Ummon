"""Shrift konturidan 'bo'r bilan yozish' chiziqlarini chiqaradi: outline + skelet yo'li (mask uchun)."""
import sys, json, numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from skimage.morphology import skeletonize
from skimage.measure import label
from PIL import Image, ImageDraw, ImageFont
fontp, out = sys.argv[1], sys.argv[2]; f = TTFont(fontp); f.flavor = None; f.save('/tmp/claude-0/s/471935103147/scratchpad/_f.ttf')
gs = f.getGlyphSet(); cm = f.getBestCmap(); upm = f['head'].unitsPerEm
SZ = 200; pf = ImageFont.truetype('/tmp/claude-0/s/471935103147/scratchpad/_f.ttf', SZ); k = 100 / SZ
def trace(ch):
    im = Image.new('L', (SZ * 2, SZ * 2)); ImageDraw.Draw(im).text((SZ // 2, int(SZ * 1.4)), ch, font=pf, fill=255, anchor='ls')
    sk = skeletonize(np.array(im) > 128); lab = label(sk, connectivity=2); subs = []
    comps = [np.argwhere(lab == i) for i in range(1, lab.max() + 1)]; small = [c for c in comps if len(c) < 9]; comps = [c for c in comps if len(c) >= 9]
    comps.sort(key=lambda c: (-len(c)))
    for c in comps:
        S = {tuple(p) for p in c}; nb = lambda p: [(p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (p[0] + a, p[1] + b) in S]
        left = set(S)
        while left:
            ends = [p for p in left if sum(q in left for q in nb(p)) <= 1] or list(left)
            p = min(ends, key=lambda q: q[0] + q[1] * .6); path = [p]; left.discard(p); d = (0, 0)
            while True:
                c2 = [q for q in nb(p) if q in left]
                if not c2: break
                q = max(c2, key=lambda q: (q[0] - p[0]) * d[0] + (q[1] - p[1]) * d[1]); d = (d[0] * .8 + (q[0] - p[0]), d[1] * .8 + (q[1] - p[1])); path.append(q); left.discard(q); p = q
            if len(path) > 5 or not subs: subs.append(path)
    subs += [[(c[:, 0].min(), c[:, 1].min()), (c[:, 0].max() + 2, c[:, 1].max() + 2)] for c in small]  # 'i' nuqtasi
    return [[[round((x - SZ // 2) * k, 2), round((y - int(SZ * 1.4)) * k, 2)] for y, x in (s[::4] + [s[-1]])] for s in subs]
o = {}
for ch in "AlisherNgovaizhTqdrtfm? ":
    if ord(ch) not in cm: continue
    g = cm[ord(ch)]; pen = SVGPathPen(gs, lambda v: f'{v:.2f}'); s = 100 / upm; gs[g].draw(TransformPen(pen, (s, 0, 0, -s, 0, 0)))
    o[ch] = dict(d=pen.getCommands(), w=round(gs[g].width * s, 2), strokes=trace(ch) if ch != ' ' else [])
json.dump(o, open(out, 'w')); print({c: len(v['strokes']) for c, v in o.items()})
