"""Frame rendering -> H.264 segments (one per shot, in parallel) -> concat -> mux with audio."""

import concurrent.futures as cf
import multiprocessing as mp
import os
import subprocess

import cv2
import numpy as np

from . import graphics as gx
from . import maps
from . import scenes
from .common import FPS

WHIP_IN = 8   # frames
WHIP_OUT = 6


def _load_media(shot):
    for m in shot.get("media") or []:
        if m.get("path") and m.get("role") != "video" and m.get("img") is None:
            m["img"] = gx.load_image(m["path"])
    return shot


def _strip(shot):
    s = dict(shot)
    s["media"] = [{k: v for k, v in m.items() if k != "img"} for m in shot.get("media") or []]
    return s


def plan_cameras(plan, W, H):
    """Sequential pass: where each map shot's camera starts (for continuous flights)."""
    ctx = scenes.Ctx(plan, W, H)
    prev = None
    cams = []
    for shot in plan["shots"]:
        light = dict(shot, media=[])
        obj = scenes.make_shot(ctx, light, prev)
        cams.append(prev)
        prev = obj.end_cam() if shot["type"] == "map" else None
    return cams


def prefetch_tiles(plan, W, H, cams, log=print):
    ctx = scenes.Ctx(plan, W, H)
    for shot, cam in zip(plan["shots"], cams):
        obj = scenes.make_shot(ctx, dict(shot, media=[]), cam)
        obj.prefetch()
    log(f"Xarita plitkalari tayyor ({len(maps.TILES.mem)} ta).")


def render_segment(args):
    plan, idx, W, H, prev_cam, out_path, thumb_path, progress = args
    shot = _load_media(dict(plan["shots"][idx]))
    ctx = scenes.Ctx(plan, W, H)
    obj = scenes.make_shot(ctx, shot, prev_cam)
    f0, f1 = round(shot["start"] * FPS), round(shot["end"] * FPS)
    n = max(1, f1 - f0)
    nxt = plan["shots"][idx + 1] if idx + 1 < len(plan["shots"]) else None
    whip_in = shot.get("transition") == "whip" and idx > 0
    whip_out = nxt is not None and nxt.get("transition") == "whip"
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "veryfast"),
         "-crf", os.environ.get("X264_CRF", "20"), "-pix_fmt", "yuv420p", "-g", str(FPS * 2),
         "-threads", "2", "-an", out_path], stdin=subprocess.PIPE)
    d = shot.get("dir", 1)
    try:
        for i in range(n):
            t = i / FPS
            f = obj.frame(t)
            for stat in shot.get("stats", []):
                tl = shot["start"] + t - stat["t"]
                scenes.draw_stat(ctx, f, stat, tl, shot["end"] - (shot["start"] + t))
            if shot["type"] == "map":
                scenes.draw_credit(ctx, f, "Xarita: EOX Sentinel-2 cloudless 2016 (CC BY 4.0), Natural Earth", 0.6)
            gx.apply_vignette(f, 0.3)
            # Whip-pan transitions (direction alternates between shots).
            if whip_in and i < WHIP_IN:
                k = 1 - i / WHIP_IN
                f = _whip(f, d * k * k * W * 0.25, k * 160 * ctx.u)
            if whip_out and i >= n - WHIP_OUT:
                k = (i - (n - WHIP_OUT) + 1) / WHIP_OUT
                f = _whip(f, -nxt.get("dir", 1) * k * k * W * 0.25, k * 160 * ctx.u)
            proc.stdin.write(np.ascontiguousarray(f).tobytes())
            if i == min(n - 1, int(n * 0.6)) and thumb_path:
                th = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
                cv2.imwrite(thumb_path, th, [cv2.IMWRITE_JPEG_QUALITY, 82])
            if progress is not None and i % 10 == 0:
                progress[idx] = i / n
    finally:
        proc.stdin.close()
        proc.wait()
        if hasattr(obj, "close"):
            obj.close()
    if progress is not None:
        progress[idx] = 1.0
    return out_path


def _whip(f, shift, blur):
    H, W = f.shape[:2]
    M = np.float32([[1, 0, shift], [0, 1, 0]])
    f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return gx.motion_blur(f, blur)


def render_all(plan, W, H, seg_dir, only=None, progress_cb=None, log=print):
    """Renders every shot (or only the given indexes) into seg_dir/seg_XXX.mp4."""
    os.makedirs(seg_dir, exist_ok=True)
    cams = plan_cameras(plan, W, H)
    prefetch_tiles(plan, W, H, cams, log)
    todo = [i for i in range(len(plan["shots"])) if only is None or i in only]
    workers = max(1, min(len(todo), int(os.environ.get("RENDER_WORKERS", max(1, (os.cpu_count() or 2) // 2)))))
    mgr = mp.Manager()
    prog = mgr.dict({i: 0.0 for i in todo})
    clean_plan = dict(plan, shots=[_strip(s) for s in plan["shots"]])
    jobs = [(clean_plan, i, W, H, cams[i], os.path.join(seg_dir, f"seg_{i:03d}.mp4"),
             os.path.join(seg_dir, f"thumb_{i:03d}.jpg"), prog) for i in todo]
    weights = {i: plan["shots"][i]["end"] - plan["shots"][i]["start"] for i in todo}
    total = sum(weights.values()) or 1
    ctx = mp.get_context("fork")
    with cf.ProcessPoolExecutor(workers, mp_context=ctx) as ex:
        futs = [ex.submit(render_segment, j) for j in jobs]
        while True:
            done = all(f.done() for f in futs)
            if progress_cb:
                progress_cb(sum(prog.get(i, 0) * weights[i] for i in todo) / total)
            if done:
                break
            cf.wait(futs, timeout=1.0)
        for f in futs:
            f.result()  # raise errors
    mgr.shutdown()


def concat_and_mux(seg_dir, n_shots, audio_path, out_path):
    lst = os.path.join(seg_dir, "list.txt")
    with open(lst, "w") as fh:
        for i in range(n_shots):
            fh.write(f"file 'seg_{i:03d}.mp4'\n")
    video = os.path.join(seg_dir, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video],
                   check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", audio_path, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", out_path], check=True)
    return out_path


# ------------------------------------------------------------------ «tez» style (continuous timeline)

CHUNK_S = 6.0


def _fast_chunk(args):
    from . import fast
    plan, words, W, H, f0, f1, out_path, thumbs, captions, progress, key = args
    plan = dict(plan, shots=[_load_media(dict(s, media=[dict(m) for m in s.get("media") or []]))
                             for s in plan["shots"]])
    tl = fast.Timeline(plan, W, H, words, captions)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "veryfast"),
         "-crf", os.environ.get("X264_CRF", "20"), "-pix_fmt", "yuv420p", "-g", str(FPS * 2),
         "-threads", "2", "-an", out_path], stdin=subprocess.PIPE)
    try:
        for fi in range(f0, f1):
            f = tl.frame(fi / FPS)
            proc.stdin.write(np.ascontiguousarray(f).tobytes())
            if fi in thumbs:
                cv2.imwrite(thumbs[fi], cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA),
                            [cv2.IMWRITE_JPEG_QUALITY, 82])
            if progress is not None and fi % 10 == 0:
                progress[key] = (fi - f0) / max(1, f1 - f0)
    finally:
        proc.stdin.close()
        proc.wait()
    if progress is not None:
        progress[key] = 1.0
    return out_path


def render_fast(plan, words, duration, W, H, seg_dir, only_range=None, captions=True,
                progress_cb=None, log=print):
    """Renders the continuous timeline in chunks; only_range=(t0, t1) re-renders a part."""
    from . import fast
    os.makedirs(seg_dir, exist_ok=True)
    light = dict(plan, shots=[dict(s, media=[]) for s in plan["shots"]])
    cams = fast.Timeline(light, W, H, words, False).all_cams(0.15, duration)
    maps.prefetch_path(cams, W, H)
    log(f"Xarita plitkalari tayyor ({len(maps.TILES.mem)} ta).")
    total_f = int(round(duration * FPS))
    step = int(CHUNK_S * FPS)
    chunks = [(i, i * step, min(total_f, (i + 1) * step)) for i in range((total_f + step - 1) // step)]
    if only_range:
        a, b = int(only_range[0] * FPS), int(only_range[1] * FPS)
        todo = [c for c in chunks if c[2] > a and c[1] < b]
    else:
        todo = chunks
    thumbs = {}
    for s in plan["shots"]:
        fi = min(total_f - 1, int((s["start"] + min(1.2, (s["end"] - s["start"]) * 0.6)) * FPS))
        thumbs[fi] = os.path.join(seg_dir, f"thumb_{s['id']:03d}.jpg")
    clean = dict(plan, shots=[_strip(s) for s in plan["shots"]])
    workers = max(1, min(len(todo), int(os.environ.get("RENDER_WORKERS", max(1, (os.cpu_count() or 2) // 2)))))
    mgr = mp.Manager()
    prog = mgr.dict({c[0]: 0.0 for c in todo})
    jobs = [(clean, words, W, H, f0, f1, os.path.join(seg_dir, f"chunk_{i:03d}.mp4"),
             {k: v for k, v in thumbs.items() if f0 <= k < f1}, captions, prog, i) for i, f0, f1 in todo]
    with cf.ProcessPoolExecutor(workers, mp_context=mp.get_context("fork")) as ex:
        futs = [ex.submit(_fast_chunk, j) for j in jobs]
        while True:
            done = all(f.done() for f in futs)
            if progress_cb:
                progress_cb(sum(prog.get(c[0], 0) * (c[2] - c[1]) for c in todo) /
                            max(1, sum(c[2] - c[1] for c in todo)))
            if done:
                break
            cf.wait(futs, timeout=1.0)
        for f in futs:
            f.result()
    mgr.shutdown()
    return len(chunks)


def concat_chunks(seg_dir, n, audio_path, out_path):
    lst = os.path.join(seg_dir, "list.txt")
    with open(lst, "w") as fh:
        for i in range(n):
            fh.write(f"file 'chunk_{i:03d}.mp4'\n")
    video = os.path.join(seg_dir, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video],
                   check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", audio_path, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", out_path], check=True)
    return out_path
