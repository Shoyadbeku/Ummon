"""Sahnalarni alohida segment qilib render qiladi, keyin birlashtiradi.
Foydalanish: python3 build.py <yt_papka> <ish_papka> [sahna_indekslari...]"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from edl import S, END, CROPS

YT, WORK = sys.argv[1], sys.argv[2]
ONLY = [int(x) for x in sys.argv[3:]]
FPS = 30
GFX = os.path.join(WORK, "gfx")
SEG = os.path.join(WORK, "seg")
os.makedirs(SEG, exist_ok=True)

GRADE = "eq=contrast=1.06:saturation=1.10:gamma=0.98,vignette=angle=PI/5,unsharp=5:5:0.35"


def frames(t):
    return int(round(t * FPS))


def build(i):
    s = S[i]
    t1 = S[i + 1]["t"] if i + 1 < len(S) else END
    nf = frames(t1) - frames(s["t"])
    dur = nf / FPS
    src = os.path.join(YT, s["src"] + ".mp4")
    sp = s["speed"]
    srcdur = dur * sp + 1.0
    out = os.path.join(SEG, f"{i:03d}.mov")
    args = ["ffmpeg", "-loglevel", "error", "-y", "-ss", str(s["ss"]), "-t", f"{srcdur:.3f}", "-i", src]
    crop = CROPS[s["crop"]]
    zin = (i % 2 == 0) if s["zoom"] == "in" else False
    z = f"1+0.06*on/{nf}" if zin else f"1.06-0.06*on/{nf}"
    pre = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},crop={crop},scale=1920:1080:flags=lanczos,setsar=1"
    zoom = f"scale=2880:1620:flags=bicubic,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps={FPS}"
    chains = []
    if s["kind"] == "split":
        # ikkinchi kadr: Sindarov (matbuot anjumani)
        args += ["-ss", "1545", "-t", f"{srcdur:.3f}", "-i", src]
        chains.append(f"[0:v]{pre},crop=960:1080:420:0,{GRADE}[l]")
        chains.append(f"[1:v]{pre},crop=960:1080:540:0,{GRADE}[r]")
        chains.append("[l][r]hstack=2,drawbox=x=956:y=0:w=8:h=1080:color=0xE10600:t=fill[b0]")
        nextin = 2
    elif s["kind"] == "card":
        chains.append(f"[0:v]{pre},gblur=sigma=22,eq=brightness=-0.20:saturation=0.65,{zoom}[b0]")
        nextin = 1
    else:
        chains.append(f"[0:v]{pre},{zoom},{GRADE}[b0]")
        nextin = 1
    last = "b0"
    ovs = list(s["ov"])
    if s["kind"] != "card":
        ovs = [("bug", -1)] + ovs
    ovs.append(("cr_" + s["src"], -1))
    for k, (name, delay) in enumerate(ovs):
        args += ["-loop", "1", "-t", f"{dur:.3f}", "-i", os.path.join(GFX, name + ".png")]
        idx = nextin + k
        if delay < 0:
            chains.append(f"[{idx}:v]format=rgba[o{k}]")
            chains.append(f"[{last}][o{k}]overlay=0:0[v{k}]")
        else:
            chains.append(f"[{idx}:v]format=rgba,fade=in:st={delay}:d=0.35:alpha=1[o{k}]")
            chains.append(f"[{last}][o{k}]overlay=x='if(lt(t,{delay}+0.35),-70*(1-max(0,t-{delay})/0.35),0)':y=0:eval=frame[v{k}]")
        last = f"v{k}"
    post = []
    if "flash" in s["fx"]:
        post.append("fade=in:st=0:d=0.3:color=white")
    if i == len(S) - 1:
        post.append(f"fade=out:st={dur - 1.5:.3f}:d=1.5")
    post.append("format=yuv420p")
    chains.append(f"[{last}]{','.join(post)}[vout]")
    # tabiiy ovoz
    if s["nat"] > 0:
        at = f"atempo={sp}," if sp != 1.0 else ""
        chains.append(f"[0:a]asetpts=PTS-STARTPTS,{at}aresample=48000,aformat=channel_layouts=stereo,volume={s['nat']},apad,atrim=0:{dur:.4f}[aout]")
    else:
        chains.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{dur:.4f}[aout]")
    args += ["-filter_complex", ";".join(chains), "-map", "[vout]", "-map", "[aout]",
             "-frames:v", str(nf), "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-r", str(FPS),
             "-c:a", "pcm_s16le", out]
    r = subprocess.run(args, capture_output=True, text=True)
    status = "OK" if r.returncode == 0 else "FAIL " + r.stderr[-800:]
    print(f"{i:03d} t={s['t']:.2f} {s['src']} {nf}f {status}", flush=True)
    return r.returncode


idx = ONLY or list(range(len(S)))
with ThreadPoolExecutor(2) as ex:
    codes = list(ex.map(build, idx))
if not ONLY and all(c == 0 for c in codes):
    with open(os.path.join(SEG, "list.txt"), "w") as f:
        for i in range(len(S)):
            f.write(f"file '{i:03d}.mov'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                    os.path.join(SEG, "list.txt"), "-c", "copy", os.path.join(WORK, "picture.mov")], check=True)
    print("CONCAT OK")
