import sys, os, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from story import *

def make_source(sc_, dur, skip=0.0):
    b = sc_["base"]
    if b[0] == "clip":
        _, id_, t_in, mode, k = b
        return ClipSource(YT + id_ + ".mp4", t_in + skip, dur, mode, **k)
    if b[0] == "photo":
        _, f, kb, k = b
        path = f if f.startswith("/") else TG + f
        return PhotoSource(path, dur, kb, **k)
    if b[0] == "bgpanel":
        _, id_, t_in, mode = b
        return BgSource(dur, panel=ClipSource(YT + id_ + ".mp4", t_in + skip, dur, mode, push=0, size=(832, 468)), rect=(1000, 250, 832, 468))
    return BgSource(dur)

def compose(sc_, src_frame, t, T):
    base = Image.fromarray(src_frame).convert("RGBA")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dur = sc_["t1"] - sc_["t0"]
    for f, k in sc_["ovs"]:
        f(layer, t, dur, **k)
    if sc_["trans"] == "flash" and t < 0.22:
        layer.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (1 - t / 0.22)))))
    if sc_["tick"]:
        if sc_["base"][0] in ("clip", "photo") and sc_["base"][3] != "blur" if sc_["base"][0] == "clip" else sc_["base"][0] == "photo":
            bug(layer, T)
        ticker(layer, T)
    credit(layer, sc_["credit"], 1.0, sc_["tick"])
    base.alpha_composite(layer)
    return np.asarray(base.convert("RGB"))

def stills(times, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    for T in times:
        sc_ = next(s for s in S if s["t0"] <= T < s["t1"])
        rel = T - sc_["t0"]; dur = sc_["t1"] - sc_["t0"]
        src = make_source(sc_, dur, 0)
        n = int(rel * FPS)
        for _ in range(n): src.frame()
        fr = src.frame(); src.close()
        Image.fromarray(compose(sc_, fr, rel, T)).save(f"{out_dir}/s_{T:07.2f}.jpg", quality=88)
        print("still", T, flush=True)

def render(out, t_from=0, t_to=None):
    t_to = t_to or END
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                           stdin=subprocess.PIPE)
    prev = None; t_start = time.time(); total = 0
    for si, sc_ in enumerate(S):
        if sc_["t1"] <= t_from or sc_["t0"] >= t_to: continue
        f0 = int(round(sc_["t0"] * FPS)); f1 = int(round(sc_["t1"] * FPS)); n = f1 - f0
        dur = n / FPS
        src = make_source(sc_, dur + 0.2)
        xf = 6 if (sc_["trans"] == "x" and prev is not None) else 0
        for i in range(n):
            t = i / FPS; T = (f0 + i) / FPS
            fr = compose(sc_, src.frame(), t, T)
            if i < xf:
                a = (i + 1) / (xf + 1)
                fr = (fr.astype(np.float32) * a + prev.astype(np.float32) * (1 - a)).astype(np.uint8)
            enc.stdin.write(fr.tobytes()); prev = fr; total += 1
        src.close()
        el = time.time() - t_start
        print(f"scene {si+1}/{len(S)} t={sc_['t1']:.1f}s frames={total} {total/el:.1f} fps", flush=True)
    enc.stdin.close(); enc.wait()

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        stills([float(x) for x in sys.argv[3].split(",")], sys.argv[2])
    else:
        render(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0, float(sys.argv[4]) if len(sys.argv) > 4 else None)
