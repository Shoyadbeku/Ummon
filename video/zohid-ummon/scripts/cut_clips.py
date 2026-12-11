"""Kesish: shots.json bo'yicha har bir kadr uchun manbadan qisqa klip (H.264, tez seek)."""
import json, subprocess, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
shots = json.load(open(root/"src/shots.json"))
out = root/"public/cuts"; out.mkdir(exist_ok=True)
for s in shots:
    dur = s["e"] - s["t"] + 0.6
    dst = out/f'{s["id"]}.mp4'
    if dst.exists() and "-f" not in sys.argv: continue
    subprocess.run(["ffmpeg","-loglevel","error","-y","-ss",str(s["in"]),"-i",str(root/"public/yt"/(s["src"]+".mp4")),
        "-t",f"{dur:.2f}","-an","-vf","scale=-2:1080:flags=lanczos,fps=30","-c:v","libx264","-preset","fast","-crf","16",
        "-g","10","-pix_fmt","yuv420p",str(dst)],check=True)
    print("ok", s["id"])
