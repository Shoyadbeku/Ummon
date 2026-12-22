"""Turns storyboard.py into pre-cut clips + src/data/timeline.json. usage: build.py [plan|cut]"""
import json, os, sys, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from storyboard import SHOTS, END, PH
from sources import CRED, YT
OUT = "proj/public/clips"; os.makedirs(OUT, exist_ok=True); os.makedirs("proj/src/data", exist_ok=True)
cuts = json.load(open("cuts.json"))+[1682.7]
VICE = "ia/vice.webm"; FILMS = dict(b26="ia/butantan1926.mp4", c41="ia/cobras1941.mp4")
def snap(t, d):
    a = max(c for c in cuts if c <= t); b = min(c for c in cuts if c > t)
    lo, hi = a+0.12, b-0.12
    if hi-lo >= d: return min(max(t, lo), hi-d), 1.0
    return lo, (hi-lo)/d        # shot shorter than needed -> gentle slow motion
tl, jobs, par, warn = [], [], {}, []
def label(k, key=None):
    if k == "v": return YT["kjaz0mynQvk"]["label"]
    c = PH[key][1]; return YT[c]["label"] if c in YT else CRED[c if c != "inat" else PH[key][0]]["label"]
def photo(key, dur, move="in", crop=None, focus=None):
    f = f"p_{key}_{move}_{'_'.join(str(int(x*100)) for x in crop) if crop else 'full'}.mp4"
    if move == "dark": move = "in"
    j = par.get(f) or dict(file=f, src=PH[key][0], key=key+("_"+"_".join(str(int(x*100)) for x in crop) if crop else ""), move=move, dur=0, focus=focus or [0.5, 0.5], crop=crop)
    j["dur"] = max(j["dur"], round(dur+0.35, 2)); par[f] = j; return f
def vclip(t, d, zt=None):
    a, sp = snap(t, d+0.2)
    if sp < 0.6: warn.append(f"short shot v{t}: speed {sp:.2f}")
    f = f"v_{a:.2f}_{d:.2f}{'_z' if zt else ''}.mp4"; jobs.append(("v", f, a, d, sp, zt)); return f, a, sp
for i, (t, k, x, o) in enumerate(SHOTS):
    e = SHOTS[i+1][0] if i+1 < len(SHOTS) else END; d = e-t; assert d > 0, (i, t)
    s = dict(i=i, s=t, e=e, k=k, **{q: o[q] for q in ("fx", "sfx", "tag", "sub", "grade", "stamp", "stampAt", "overlay", "why") if q in o})
    if k == "v": s["file"], s["in"], s["speed"] = vclip(x, d, o.get("zoomTop")); s["label"] = label("v"); s["src"] = "kjaz0mynQvk"
    elif k == "p": s["file"] = photo(x, d, o.get("move", "in"), o.get("crop"), o.get("focus")); s["label"] = label("p", x); s["src"] = x
    elif k == "f":
        s["file"] = f"f_{x[0]}_{x[1]}.mp4"; s["in"] = x[1]; s["src"] = x[0]; s["label"] = CRED[x[0]]["label"]; jobs.append(("f", s["file"], x[1], d, 1, x[0]))
    elif k == "m": s["file"] = x; s["label"] = CRED["eox" if x == "satzoom" else "terr"]["label"]
    else:
        s["g"] = x; s["p"] = {q: w for q, w in o.items() if q not in ("bg", "sfx", "fx", "why")}
        if o.get("bg"):
            b = o["bg"].split(":"); mv = b[2] if len(b) > 2 else "in"
            if b[0] == "p": s["bg"] = photo(b[1], d, "in" if mv == "dark" else mv); s["label"] = label("p", b[1]); s["src"] = b[1]
            else: s["bg"], s["in"], s["speed"] = vclip(float(b[1]), d); s["label"] = label("v"); s["src"] = "kjaz0mynQvk"
            s["bgDark"] = mv == "dark"
        if x in ("map35", "area", "endemic", "habitat"): s["label"] = CRED["eox"]["label"]
        if x == "split": s["left"] = photo("olm2", d, "in"); s["right"] = photo("dips1", d, "out"); s["labelL"] = label("p", "olm2"); s["labelR"] = label("p", "dips1")
        if x == "article": s["label"] = CRED["aabc"]["label"]
    tl.append(s)
used, seen = [], set()
for s in tl:
    for l in (s.get("label"), s.get("labelL"), s.get("labelR")):
        if l and l not in seen: seen.add(l); used.append(l)
json.dump(dict(end=END, scenes=tl, credits=used), open("proj/src/data/timeline.json", "w"), ensure_ascii=False, indent=1)
json.dump(list(par.values()), open("par.json", "w"), indent=1)
print(len(tl), "shots;", len(par), "photo moves;", sum(1 for j in jobs if j[0] == "v"), "VICE cuts, total", round(sum(j[3] for j in jobs if j[0] == "v"), 1), "s"); print("\n".join(warn))
def cut(j):
    kind, f, a, d, sp, x = j; out = f"{OUT}/{f}"
    if os.path.exists(out) and os.path.getsize(out) > 2000: return
    if kind == "v":
        src = VICE if "480" not in sys.argv else "ia/vice480.mp4"
        z = f"scale=iw*{x}:-2,crop=1920:1080:(iw-1920)*0.75:0," if x else ""
        vf = f"scale=1920:1080:flags=lanczos,{z}setpts=PTS/{sp:.4f},fps=30,eq=contrast=1.05:saturation=1.06:brightness=-0.01,format=yuv420p"
        r = ["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", f"{a:.3f}", "-i", src, "-t", f"{d+0.3:.3f}", "-vf", vf, "-an"]
    else:
        vf = "split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,gblur=sigma=40,eq=brightness=-0.22[bg];[b]scale=1440:1080:flags=lanczos,unsharp=5:5:0.4[fg];[bg][fg]overlay=(W-w)/2:0,fps=30,format=yuv420p"
        r = ["ffmpeg", "-v", "error", "-y", "-threads", "1", "-ss", str(a), "-i", FILMS[x], "-t", f"{d+0.3:.3f}", "-filter_complex", vf, "-an"]
    subprocess.run(r+["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "15", out], check=True)
if "cut" in sys.argv:
    with ThreadPoolExecutor(4) as ex: list(ex.map(cut, jobs))
