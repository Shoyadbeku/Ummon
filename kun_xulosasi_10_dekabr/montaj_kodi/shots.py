"""Render each base shot of the EDL to a 1920x1080/25fps segment (video only)."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from edl import S, END

R = "/tmp/claude-0/s/833341996307/scratchpad"
CL, OUT = f"{R}/clips", f"{R}/seg"
os.makedirs(OUT, exist_ok=True)
FPS = 25
GRADE = "eq=contrast=1.06:saturation=1.08:gamma=0.98"

def frames(t):  # snap to frame grid so the concat is exact
    return round(t * FPS)

def job(i):
    t0, clip, tin, o = S[i]
    t1 = S[i + 1][0] if i + 1 < len(S) else END
    n = frames(t1) - frames(t0)
    dur = n / FPS
    out = f"{OUT}/{i:03d}.mp4"
    if os.path.exists(out) and not os.environ.get("FORCE"):
        return out
    enc = ["-frames:v", str(n), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15",
           "-pix_fmt", "yuv420p", "-an", out]
    if clip.startswith("MAP:") or clip == "BLACK":
        cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0a1424:s=1920x1080:r={FPS}:d={dur+1}"] + enc
        subprocess.run(cmd, check=True); return out
    src = f"{CL}/{clip}.mp4"
    pre = ""
    if "crop" in o:
        x, y, w, h = o["crop"]
        pre = f"crop=trunc(iw*{w}/2)*2:trunc(ih*{h}/2)*2:iw*{x}:ih*{y},"
    z, ay, ax = o.get("z", 1.0), o.get("ay", 0.5), o.get("ax", 0.5)
    W, H = int(1920 * z) // 2 * 2, int(1080 * z) // 2 * 2
    cover = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
             f"crop=1920:1080:(iw-1920)*{ax}:(ih-1080)*{ay}")
    if o.get("fill"):
        vf = (f"[0:v]{pre}split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
              f"gblur=sigma=40,eq=brightness=-0.18:saturation=0.8[bg];"
              f"[b]scale=1920:1080:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,{GRADE},fps={FPS},setsar=1[v]")
    elif o.get("blur"):
        vf = f"[0:v]{pre}{cover},gblur=sigma=28,eq=brightness=-0.22:saturation=0.7,fps={FPS},setsar=1[v]"
    else:
        vf = f"[0:v]{pre}{cover},{GRADE},fps={FPS},setsar=1[v]"
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-ss", str(tin), "-i", src, "-filter_complex", vf, "-map", "[v]"] + enc
    subprocess.run(cmd, check=True)
    # pad if the source ran short
    got = int(subprocess.check_output(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0",
              "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", out]).strip())
    if got < n:
        tmp = out + ".tmp.mp4"; os.rename(out, tmp)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-vf", f"tpad=stop_mode=clone:stop={n-got}"] + enc, check=True)
        os.remove(tmp)
    return out

if __name__ == "__main__":
    idx = range(len(S)) if len(sys.argv) < 2 else [int(a) for a in sys.argv[1:]]
    with ThreadPoolExecutor(4) as ex:
        for o in ex.map(job, idx): print(o, flush=True)
    with open(f"{OUT}/list.txt", "w") as f:
        for i in range(len(S)): f.write(f"file '{OUT}/{i:03d}.mp4'\n")
