# Builds timeline.json: maps voice timestamps -> images, camera moves, fx, transitions, music, sfx.
import json, sys
HOOK = 6.0          # cold-open length before narration starts
VOICE_LEN = 617.2
TOTAL = round(HOOK + VOICE_LEN + 3.0, 2)

# Camera presets: (z0, z1, x0, y0, x1, y1)
P = {
    "in":    (1.04, 1.20, 0.50, 0.50, 0.50, 0.48),
    "inS":   (1.02, 1.10, 0.50, 0.50, 0.50, 0.50),
    "out":   (1.22, 1.04, 0.50, 0.47, 0.50, 0.50),
    "outS":  (1.12, 1.02, 0.50, 0.50, 0.50, 0.50),
    "panR":  (1.16, 1.16, 0.38, 0.50, 0.62, 0.50),
    "panL":  (1.16, 1.16, 0.62, 0.50, 0.38, 0.50),
    "up":    (1.18, 1.14, 0.50, 0.62, 0.50, 0.38),
    "down":  (1.18, 1.14, 0.50, 0.38, 0.50, 0.62),
}
def push(x, y, z0=1.05, z1=1.45):   # push-in toward a point of interest
    return (z0, z1, 0.5, 0.5, x, y)
def pull(x, y, z0=1.45, z1=1.05):
    return (z0, z1, x, y, 0.5, 0.5)

# (voice_start, img, camera, parallax_px, pdir, fx(list), grade, extra dict)
# transition INTO this shot: key "tr" in extra (default dissolve 0.9s)
S = [
 (0.0,   1, "out",   12, (1, 0), ["dust", "leak"], "warm", {"tr": ("flash", 0.6)}),
 (7.0,   2, "panR",  14, (1, 0), ["dust"], "warm", {}),
 (11.0,  3, "in",    20, (1, 0), ["dust"], "warm", {}),
 (15.0,  4, push(0.45, 0.5, 1.05, 1.3), 10, (0, 1), ["dust"], "warm", {"tr": ("x", 0.5)}),
 (18.0,  3, push(0.42, 0.36, 1.35, 1.6), 14, (1, 0), ["dust"], "warm", {"tr": ("x", 0.5)}),
 (21.0,  7, "panR",  16, (1, 0), ["fog", "leak"], "warm", {"tr": ("burn", 1.2), "fog_amt": 0.12}),
 (29.0,  5, push(0.5, 0.25, 1.05, 1.4), 18, (1, 0), ["dust"], "warm", {}),
 (33.0,  6, "in",    16, (1, 0), ["dust", "leak"], "warm", {"tr": ("x", 0.6), "leak_amt": 0.22}),
 (37.0, 59, "out",    0, (1, 0), ["fog"], "warm", {"tr": ("black", 1.2), "fog_amt": 0.15}),
 (44.0,  8, "in",    18, (1, 0), ["fog", "dust"], "warm", {"fog_amt": 0.12}),
 (54.0, 35, push(0.5, 0.45, 1.05, 1.25), 12, (1, 0), ["rays", "dust"], "dark", {"ray_src": (0.58, 0.0)}),
 (57.0, 15, "panR",  18, (1, 0), ["fog"], "cold", {"fog_amt": 0.12}),
 (62.0, 55, "panL",  12, (1, 0), ["flicker", "dust"], "warm", {}),
 (67.0, 52, push(0.5, 0.5, 1.05, 1.3), 10, (0, 1), ["flicker", "dust"], "warm", {}),
 (71.0, 11, "panR",  10, (1, 0), ["flicker", "dust"], "sepia", {"tr": ("black", 1.0)}),
 (77.0,  9, "panL",  20, (1, 0), ["dust", "fog"], "cold", {"tr": ("whip", 0.5), "fog_amt": 0.1}),
 (82.0, 10, "panR",  16, (1, 0), ["leak"], "warm", {"tr": ("whip", 0.5)}),
 (85.0, 12, "out",   16, (1, 0), ["sand", "leak"], "warm", {"sand_amt": 0.5}),
 (91.0, 15, push(0.75, 0.45, 1.05, 1.3), 18, (1, 0), ["fog"], "cold", {"fog_amt": 0.12}),
 (96.0, 56, "in",    12, (1, 0), ["flicker", "dust"], "warm", {}),
 (102.0, 10, push(0.3, 0.5, 1.3, 1.1), 16, (1, 0), ["leak"], "warm", {}),
 (105.0, 13, "in",   14, (1, 0), ["flicker", "dust"], "warm", {}),
 (112.0, 14, "out",  18, (1, 0), ["dust", "fog"], "cold", {"tr": ("black", 1.0), "fog_amt": 0.12}),
 (122.0,  5, push(0.5, 0.22, 1.3, 1.6), 14, (1, 0), ["dust"], "warm", {}),
 (126.0, 16, "panR", 16, (1, 0), ["dust"], "warm", {}),
 (136.0, 17, "in",   16, (1, 0), ["dust"], "warm", {}),
 (146.0, 17, push(0.45, 0.55, 1.35, 1.55), 16, (1, 0), ["dust"], "warm", {"tr": ("x", 0.6)}),
 (155.0, 18, push(0.5, 0.38, 1.04, 1.3), 20, (1, 0), ["dust"], "cold", {}),
 (161.0, 19, "panR", 16, (1, 0), ["dust", "flicker"], "warm", {}),
 (170.0, 57, push(0.5, 0.35, 1.05, 1.3), 10, (1, 0), ["flicker"], "warm", {}),
 (175.0, 20, "in",   12, (1, 0), ["flicker", "dust"], "warm", {"tr": ("burn", 1.2)}),
 (184.0, 21, push(0.42, 0.35, 1.05, 1.35), 14, (1, 0), ["flicker", "dust"], "dark", {}),
 (195.0, 22, "in",   18, (1, 0), ["flicker", "dust"], "dark", {"tr": ("flash", 0.5)}),
 (200.0, 23, "in",   14, (0, 1), ["flicker", "dust"], "dark", {}),
 (211.0, 24, push(0.5, 0.5, 1.05, 1.5), 16, (0, 1), ["flicker", "dust"], "dark", {}),
 (214.0, 25, "outS", 12, (1, 0), ["rays", "dust"], "dark", {"ray_src": (0.57, 0.08)}),
 (218.0, 26, "down", 12, (0, 1), ["rays", "dust"], "dark", {"ray_src": (0.52, 0.08)}),
 (225.0, 25, push(0.35, 0.45, 1.3, 1.6), 10, (1, 0), ["rays", "dust"], "dark", {"ray_src": (0.57, 0.08)}),
 (228.0, 27, "in",   16, (1, 0), ["flicker", "dust"], "dark", {}),
 (236.0, 28, "in",   14, (1, 0), ["dust"], "cold", {}),
 (249.0,  7, pull(0.5, 0.45), 14, (1, 0), ["fog"], "cold", {"tr": ("black", 1.0), "fog_amt": 0.12}),
 (255.0, 29, "panR", 12, (1, 0), ["dust"], "cold", {}),
 (263.0, 30, "panR", 14, (1, 0), ["sand", "leak"], "warm", {"sand_amt": 0.8}),
 (271.0, 31, "out",  20, (1, 0), ["fog", "dust"], "warm", {"tr": ("burn", 1.2), "fog_amt": 0.14}),
 (281.0, 32, "panL", 16, (1, 0), ["dust", "leak"], "warm", {}),
 (284.0, 33, "in",   18, (1, 0), ["fog"], "cold", {"fog_amt": 0.25}),
 (295.0, 34, push(0.3, 0.45, 1.05, 1.3), 14, (1, 0), ["flicker", "dust"], "warm", {}),
 (301.0, 35, "in",   12, (1, 0), ["rays", "dust"], "dark", {"ray_src": (0.58, 0.0)}),
 (306.0, 11, push(0.62, 0.62, 1.05, 1.35), 8, (1, 0), ["flicker", "dust"], "sepia", {"tr": ("black", 1.0)}),
 (316.0, 36, "out",  20, (1, 0), ["snow", "fog"], "cold", {"tr": ("whip", 0.5), "fog_amt": 0.18, "fog_col": (235, 235, 235)}),
 (323.0, 37, "panL", 20, (1, 0), ["snow"], "cold", {"snow_amt": 1.0}),
 (330.0, 38, "in",   16, (1, 0), ["snow", "fog"], "cold", {"fog_amt": 0.2, "fog_col": (235, 235, 235)}),
 (337.0, 39, push(0.6, 0.45, 1.04, 1.3), 18, (1, 0), ["snow", "fog"], "cold", {"fog_amt": 0.2, "fog_col": (235, 235, 235)}),
 (346.0, 40, "panR", 20, (1, 0), ["sand", "leak"], "warm", {"tr": ("whip", 0.5), "sand_amt": 1.0}),
 (350.0, 41, push(0.4, 0.4, 1.04, 1.35), 14, (1, 0), ["flicker", "embers"], "warm", {}),
]
S += [
 (365.0,  1, push(0.5, 0.55, 1.04, 1.3), 12, (1, 0), ["dust", "leak"], "warm", {"tr": ("flash", 0.6)}),
 (372.0, 42, "in",   18, (1, 0), ["dust", "leak"], "warm", {"tr": ("x", 0.8)}),
 (381.0, 43, "panR", 18, (1, 0), ["dust"], "warm", {}),
 (388.0, 44, push(0.5, 0.45, 1.04, 1.25), 18, (1, 0), ["dust"], "warm", {"tr": ("x", 0.6)}),
 (392.0, 45, push(0.38, 0.35, 1.04, 1.45), 16, (1, 0), ["dust"], "warm", {"tr": ("flash", 0.5)}),
 (406.0, 46, "outS", 14, (1, 0), ["dust", "fog"], "warm", {"tr": ("black", 1.6), "fog_amt": 0.12}),
 (410.0, 47, "in",   16, (1, 0), ["fog"], "cold", {"tr": ("x", 1.2), "fog_amt": 0.2}),
 (421.0, 29, push(0.7, 0.45, 1.05, 1.3), 12, (1, 0), ["dust"], "cold", {}),
 (429.0, 48, "panR", 18, (1, 0), ["dust", "leak"], "warm", {"tr": ("black", 1.2)}),
 (443.0, 46, push(0.4, 0.75, 1.1, 1.35), 12, (1, 0), ["fog"], "warm", {"fog_amt": 0.12}),
 (449.0, 49, "in",   16, (1, 0), ["dust"], "warm", {}),
 (457.0, 44, push(0.5, 0.4, 1.3, 1.5), 14, (1, 0), ["dust"], "sepia", {"tr": ("flash", 0.5)}),
 (461.0, 49, push(0.72, 0.4, 1.1, 1.45), 14, (1, 0), ["dust"], "warm", {}),
 (467.0, 50, "panL", 16, (1, 0), ["flicker", "dust"], "warm", {}),
 (473.0, 51, "in",   14, (1, 0), ["dust", "leak"], "warm", {}),
 (478.0, 52, "inS",  10, (0, 1), ["flicker", "dust"], "warm", {"tr": ("black", 1.0)}),
 (490.0, 53, push(0.5, 0.55, 1.04, 1.3), 14, (1, 0), ["dust", "leak"], "warm", {"leak_amt": 0.1}),
 (502.0, 54, "in",   14, (1, 0), ["flicker", "dust"], "warm", {"tr": ("burn", 1.2)}),
 (514.0, 56, push(0.5, 0.45, 1.05, 1.35), 14, (1, 0), ["flicker", "dust"], "warm", {"tr": ("flash", 0.5)}),
 (518.0, 55, "panR", 12, (1, 0), ["dust", "leak"], "modern", {}),
 (532.0, 58, "out",  12, (1, 0), ["leak"], "modern", {"tr": ("burn", 1.2)}),
 (540.0,  8, pull(0.5, 0.5, 1.3, 1.05), 16, (1, 0), ["fog"], "warm", {"tr": ("black", 1.0), "fog_amt": 0.12}),
 (546.0,  6, push(0.4, 0.3, 1.1, 1.35), 14, (1, 0), ["dust"], "warm", {}),
 (556.0, 35, "in",   12, (1, 0), ["rays", "dust"], "dark", {"ray_src": (0.58, 0.0)}),
 (560.0,  3, "out",  18, (1, 0), ["dust"], "sepia", {}),
 (562.0, 57, push(0.5, 0.35, 1.03, 1.25), 10, (1, 0), ["flicker"], "warm", {}),
 (568.0, 19, push(0.33, 0.45, 1.1, 1.45), 14, (1, 0), ["flicker"], "warm", {}),
 (574.0, 11, pull(0.5, 0.5, 1.35, 1.05), 8, (1, 0), ["flicker", "dust"], "sepia", {}),
 (580.0, 58, "panL", 12, (1, 0), ["leak"], "modern", {"tr": ("burn", 1.2)}),
 (590.0, 59, "in",   12, (1, 0), ["dust"], "modern", {}),
 (600.0, 60, "out",  14, (1, 0), ["leak", "fog"], "modern", {"tr": ("burn", 1.5), "fog_amt": 0.1}),
]

# ---------------- hook (cold open, video time 0..HOOK) ----------------
HK = [  # (start, img, cam, par, fx)
 (0.0, 6, push(0.47, 0.3, 1.15, 1.45), 16, ["dust", "leak"], "warm"),
 (1.3, 4, push(0.42, 0.55, 1.1, 1.5), 12, ["dust"], "warm"),
 (2.4, 5, push(0.5, 0.22, 1.2, 1.7), 16, ["dust"], "warm"),
 (3.6, 3, push(0.5, 0.42, 1.05, 1.35), 22, ["dust"], "warm"),
 (4.8, 46, push(0.45, 0.72, 1.05, 1.3), 14, ["dust", "fog"], "warm"),
]

scenes, trans = [], []
starts = [(h[0], dict(img=h[1], cam=h[2], par=h[3], fx=h[4], grade=h[5], pdir=(1, 0), extra={"shake": 1.0}), ("flash", 0.3)) for h in HK]
for i, h in enumerate(HK):
    starts[i] = (h[0], starts[i][1], ("flash", 0.25) if i else ("cut", 0))
for v, img, cam, par, pdir, fx, gr, ex in S:
    tr = ex.pop("tr", ("x", 0.9))
    starts.append((round(HOOK + v, 3), dict(img=img, cam=cam, par=par, fx=fx, grade=gr, pdir=pdir, extra=ex), tr))
for i, (st, d, tr) in enumerate(starts):
    end = starts[i + 1][0] if i + 1 < len(starts) else TOTAL
    din = tr[1] if i else 0
    dout = starts[i + 1][2][1] if i + 1 < len(starts) else 0
    cam = P[d["cam"]] if isinstance(d["cam"], str) else d["cam"]
    sc = dict(img=d["img"], t0=round(st - din / 2, 3), t1=round(end + dout / 2, 3),
              z0=cam[0], z1=cam[1], x0=cam[2], y0=cam[3], x1=cam[4], y1=cam[5],
              par=d["par"], pdir=list(d["pdir"]), fx=d["fx"], grade=d["grade"])
    sc.update(d["extra"])
    scenes.append(sc)
    if i: trans.append(dict(type=tr[0], dur=tr[1], at=st))
# transitions list must align with boundary i -> i+1
V = lambda x: round(HOOK + x, 3)

music = [
 dict(t0=0, t1=V(0), mood="dark", lv={"drum": 0.8, "drone": 1.0, "choir": 0.6}),
 dict(t0=V(0), t1=V(37), mood="tension", lv={"drum": 0.35}),
 dict(t0=V(37), t1=V(71), mood="mystery"),
 dict(t0=V(71), t1=V(112), mood="tension", lv={"drum": 0.3, "ost": 0.6}),
 dict(t0=V(112), t1=V(195), mood="eastern"),
 dict(t0=V(195), t1=V(249), mood="dark"),
 dict(t0=V(249), t1=V(271), mood="sad"),
 dict(t0=V(271), t1=V(306), mood="eastern", lv={"doira": 0.35}),
 dict(t0=V(306), t1=V(346), mood="epic"),
 dict(t0=V(346), t1=V(365), mood="tension"),
 dict(t0=V(365), t1=V(388), mood="tension", lv={"drum": 0.75, "ost": 0.9, "choir": 0.6}),
 dict(t0=V(388), t1=V(392), mood="silence"),
 dict(t0=V(392), t1=V(406), mood="dark", lv={"drum": 0.0}),
 dict(t0=V(406), t1=V(429), mood="sad"),
 dict(t0=V(429), t1=V(478), mood="eastern", lv={"doira": 0.3}),
 dict(t0=V(478), t1=V(514), mood="sad"),
 dict(t0=V(514), t1=V(540), mood="epic", lv={"drum": 0.6}),
 dict(t0=V(540), t1=V(580), mood="mystery"),
 dict(t0=V(580), t1=TOTAL, mood="calm"),
]

sfx = [
 dict(k="boom", t=0.0, g=0.9), dict(k="shing", t=0.25, g=0.35),
 dict(k="thud", t=1.35, g=0.5), dict(k="thud", t=1.85, g=0.45),
 dict(k="heart", t=2.45, g=0.7), dict(k="heart", t=3.25, g=0.7), dict(k="heart", t=4.0, g=0.75),
 dict(k="riser", t=3.0, g=0.35), dict(k="boom", t=4.8, g=0.7), dict(k="boom", t=HOOK - 0.05, g=0.85),
 dict(k="whoosh", t=V(20.4), g=0.3), dict(k="shing", t=V(35.3), g=0.3), dict(k="boom", t=V(35.4), g=0.55),
 dict(k="rwhoosh", t=V(70.0), g=0.3), dict(k="whoosh", t=V(76.6), g=0.35), dict(k="whoosh", t=V(81.6), g=0.35),
 dict(k="bell", t=V(112.3), g=0.3), dict(k="boom", t=V(195.0), g=0.5), dict(k="thud", t=V(211.5), g=0.4),
 dict(k="boom", t=V(230.5), g=0.4), dict(k="whoosh", t=V(315.6), g=0.35), dict(k="whoosh", t=V(345.6), g=0.35),
 dict(k="boom", t=V(363.2), g=0.6), dict(k="riser", t=V(362.0), g=0.25), dict(k="shing", t=V(365.0), g=0.25),
 dict(k="heart", t=V(383.0), g=0.6), dict(k="heart", t=V(384.6), g=0.6), dict(k="heart", t=V(386.2), g=0.65),
 dict(k="boom", t=V(389.3), g=0.8), dict(k="heart", t=V(401.5), g=0.5), dict(k="heart", t=V(403.2), g=0.55),
 dict(k="boom", t=V(406.0), g=0.75), dict(k="bell", t=V(408.0), g=0.25),
 dict(k="rwhoosh", t=V(428.0), g=0.3), dict(k="boom", t=V(457.2), g=0.45),
 dict(k="riser", t=V(511.5), g=0.3), dict(k="boom", t=V(514.0), g=0.7), dict(k="bell", t=V(516.5), g=0.25),
 dict(k="boom", t=V(562.0), g=0.4), dict(k="bell", t=V(600.5), g=0.25), dict(k="boom", t=V(616.0), g=0.4),
]
hits = [dict(t=V(35.4), amt=0.35), dict(t=V(389.3), amt=0.5), dict(t=V(514.0), amt=0.3), dict(t=HOOK - 0.05, amt=0.0)]

amb = [
 dict(kind="wind", t0=0, t1=V(54), g=0.10), dict(kind="crowd", t0=V(7), t1=V(21), g=0.06),
 dict(kind="wind", t0=V(77), t1=V(96), g=0.08), dict(kind="fire", t0=V(96), t1=V(112), g=0.05),
 dict(kind="hooves", t0=V(155), t1=V(161), g=0.10, per=0.9), dict(kind="fire", t0=V(161), t1=V(195), g=0.05),
 dict(kind="drip", t0=V(200), t1=V(236), g=0.10), dict(kind="quill", t0=V(255), t1=V(263), g=0.06),
 dict(kind="wind", t0=V(263), t1=V(284), g=0.10), dict(kind="wind", t0=V(284), t1=V(295), g=0.07),
 dict(kind="storm", t0=V(316), t1=V(346), g=0.10), dict(kind="hooves", t0=V(346), t1=V(350), g=0.12, per=0.42),
 dict(kind="fire", t0=V(350), t1=V(365), g=0.05), dict(kind="wind", t0=V(365), t1=V(410), g=0.09),
 dict(kind="crowd", t0=V(372), t1=V(388), g=0.04), dict(kind="city", t0=V(410), t1=V(421), g=0.08),
 dict(kind="wind", t0=V(429), t1=V(449), g=0.08), dict(kind="fire", t0=V(478), t1=V(490), g=0.04),
 dict(kind="quill", t0=V(502), t1=V(514), g=0.06), dict(kind="wind", t0=V(580), t1=TOTAL, g=0.06),
]

tl = dict(total=TOTAL, hook=HOOK, grain=3.0, scenes=scenes, transitions=trans, music=music, sfx=sfx, hits=hits,
          ambience=amb, letterbox=[[0, HOOK + 2.5, 132, 2.0]], fadeout_start=TOTAL - 2.5)
json.dump(tl, open("timeline.json", "w"), indent=1)
print(len(scenes), "scenes", len(trans), "transitions", TOTAL)
