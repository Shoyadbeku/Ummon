"""clips.json bo'yicha manbalardan 9:16 lavhalar kesadi. python prep_clips.py <yuklangan_papka> <chiqish_papkasi> [nom...]"""
import json, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
src, out = sys.argv[1:3]; only = sys.argv[3:]; C = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'clips.json'))); os.makedirs(out, exist_ok=True)
GR = "curves=all='0/0.012 0.22/0.175 0.5/0.505 0.8/0.84 1/0.985',colorbalance=rs=-0.02:bs=0.035:rh=0.035:bh=-0.04,eq=saturation=0.94"
def run(kv):
    n, c = kv; f = 'file:' + os.path.join(src, c['id'] + '.mp4')
    W, H = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0:s=x', f], text=True).strip().split('x')[:2])
    y0, y1 = c['y']; h = (y1 - y0) * H; oh = 960 if c.get('half') else 1920
    w = c['w'] * W if c.get('fit') else h * 1080 / oh
    x = lambda cx: min(max(cx * W - w / 2, 0), W - w)
    a, b = x(c['cx']), x(c.get('cx2', c['cx'])); X = f"{a:.1f}+({b - a:.1f})*(1-cos(PI*min(t/{c['d']}\\,1)))/2"
    sp = c.get('sp', 1); crop = f"setpts=(PTS-STARTPTS)/{sp},fps=30,crop={int(w)//2*2}:{int(h)//2*2}:'{X}':{y0 * H:.0f}"
    den = "hqdn3d=1.5:1:3:3" if h < 960 else "null"
    if c.get('fit'):
        fh = int(1080 * h / w) // 2 * 2; ft = int(fh * .16); y = (1920 - fh) // 2
        vf = (f"{crop},{den},split[a][b];[b]scale=54:96,gblur=6,scale=1080:1920:flags=bicubic,eq=brightness=-0.03[bg];[a]scale=1080:{fh}:flags=lanczos,unsharp=5:5:0.5,format=yuva420p,"
              f"geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='255*min(1,min(Y,H-Y)/{ft})'[fg];[bg][fg]overlay=0:{y},{GR},setsar=1,format=yuv420p")
    else: vf = f"{crop},{den},scale=1080:{oh}:flags=lanczos,unsharp=5:5:0.45,{GR},setsar=1,format=yuv420p"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(c['ss']), '-t', str((c['d'] + .15) * c.get('sp', 1)), '-i', f, '-an', '-filter_complex', vf, '-t', str(c['d']), '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', '-g', '15', '-threads', '2', os.path.join(out, n + '.mp4')], check=True); return n
with ThreadPoolExecutor(3) as p:
    for n in p.map(run, [(k, v) for k, v in C.items() if not only or k in only]): print(n, end=' ', flush=True)
