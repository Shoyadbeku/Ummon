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
