#!/usr/bin/env python3
"""Ovozdan "davlatlar xaritasi + rasm kartochkalari" uslubidagi vertikal video yasash.

Ishlatish:
    python make_video.py                      # input/ papkadan o'qiydi, output/final.mp4
    python make_video.py --preview            # faqat bir nechta tekshiruv kadrlari (PNG)
    python make_video.py --res 720            # tezroq, 720x1280
    python make_video.py --timeline output/timeline.json   # qo'lda tuzatilgan vaqtlar bilan
"""
import argparse
import glob
import json
import multiprocessing as mp
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from vp.geo import CountryDB  # noqa: E402
from vp.render import Plan, Renderer, find_font  # noqa: E402
from vp.sfx import build_track, plan_events  # noqa: E402
from vp.speech import align_text, audio_duration, build_timeline, transcribe  # noqa: E402
from vp.tiles import DEFAULT_TILES, TileSource  # noqa: E402

AUDIO_EXT = (".mp3", ".wav", ".m4a", ".ogg", ".flac", ".aac", ".opus", ".webm", ".mp4", ".mov")

G = {}  # ishchi jarayonlar uchun (fork orqali meros)


def find_voice(inp):
    for ext in AUDIO_EXT:
        p = os.path.join(inp, "voice" + ext)
        if os.path.exists(p):
            return p
    for p in sorted(glob.glob(os.path.join(inp, "*"))):
        if p.lower().endswith(AUDIO_EXT) and "music" not in os.path.basename(p).lower():
            return p
    sys.exit(f"Ovoz fayli topilmadi: {inp}/voice.mp3 qo'ying")


def find_music(inp):
    for p in sorted(glob.glob(os.path.join(inp, "music.*"))):
        if p.lower().endswith(AUDIO_EXT):
            return p
    return None


def render_chunk(args):
    idx, f0, f1, path = args
    r, fps, W, H = G["renderer"], G["fps"], G["W"], G["H"]
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(G["crf"]),
           "-maxrate", G["maxrate"], "-bufsize", "6M",
           "-pix_fmt", "yuv420p", path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        proc.stdin.write(r.frame(f / fps).tobytes())
        if idx == 0 and (f - f0) % 30 == 0:
            print(f"[render] {f - f0}/{f1 - f0} kadr (1-qism)", flush=True)
    proc.stdin.close()
    proc.wait()
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", default=os.path.join(HERE, "input"))
    ap.add_argument("--output", default=os.path.join(HERE, "output"))
    ap.add_argument("--res", type=int, default=1080, help="kenglik: 1080 yoki 720")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--model", default="small", help="Whisper modeli: small, medium, large-v3")
    ap.add_argument("--lang", default=None, help="ovoz tili: uz, en, ru, hi... (bo'sh = avtomatik)")
    ap.add_argument("--timeline", default=None, help="tayyor timeline.json (transkripsiyani o'tkazib yuboradi)")
    ap.add_argument("--tiles", default=DEFAULT_TILES, help="xarita tile URL shabloni {z}/{x}/{y}")
    ap.add_argument("--close-zoom", type=float, default=1.8, help="odamlar ko'rsatilganda yaqinlashish")
    ap.add_argument("--font", default=None)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2)))
    ap.add_argument("--preview", action="store_true", help="faqat tekshiruv kadrlari")
    ap.add_argument("--no-sfx", action="store_true", help="o'tish tovushlarisiz")
    ap.add_argument("--sfx-db", type=float, default=-8, help="o'tish tovushlari balandligi (dB)")
    ap.add_argument("--crf", type=int, default=25, help="sifat/hajm: kichik son = sifatli, katta fayl (18-28)")
    ap.add_argument("--maxrate", default="3M", help="eng yuqori bitreyt (fayl hajmini cheklaydi)")
    ap.add_argument("--no-subs", action="store_true", help="subtitrsiz video")
    ap.add_argument("--frames", default=None, help="--preview uchun aniq soniyalar, masalan 0.5,2,4.6")
    ap.add_argument("--music-db", type=float, default=-24, help="fon musiqasi balandligi (dB)")
    a = ap.parse_args()

    cache = os.path.join(HERE, "cache")
    os.makedirs(a.output, exist_ok=True)
    t_start = time.time()

    script = json.load(open(os.path.join(a.input, "script.json"), encoding="utf-8"))
    voice = find_voice(a.input)
    duration = audio_duration(voice)
    print(f"[1/5] Ovoz: {os.path.basename(voice)} ({duration:.1f} s)")

    if a.timeline:
        timeline = json.load(open(a.timeline, encoding="utf-8"))
        print(f"[2/5] Vaqtlar fayldan olindi: {a.timeline}")
    else:
        lang = a.lang or script.get("language")
        matn_path = os.path.join(a.input, "matn.txt")
        matn = open(matn_path, encoding="utf-8").read().split() if os.path.exists(matn_path) else None
        prompt = None  # matnni prompt qilib berish Whisper gaplarni tashlab ketishiga sabab bo'ladi
        asr = transcribe(voice, cache, a.model, lang, prompt, reference=matn)
        words = align_text(matn, asr, duration) if matn else asr
        print(f"[2/5] {len(words)} so'z vaqti aniqlandi" + (" (matn.txt bilan moslashtirildi)" if matn else ""))
        timeline = build_timeline(script, words, duration)
        timeline["duration"] = duration + 0.6
    timeline["subtitles"] = not a.no_subs and script.get("subtitles", True)
    tl_path = os.path.join(a.output, "timeline.json")
    if os.path.abspath(a.timeline or "") != os.path.abspath(tl_path):
        json.dump(timeline, open(tl_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for sc in timeline["scenes"]:
        ppl = ", ".join(f"{p['name']}@{p['t']:.2f}" for p in sc["people"])
        print(f"      {sc['t']:6.2f}s  {sc['country']}{' (savol)' if sc.get('question') else ''}: {ppl}")

    W = a.res
    H = int(round(W * 16 / 9 / 2) * 2)
    font = find_font(HERE, a.font)
    countries = CountryDB(cache)
    plan = Plan(timeline, countries, W, H, a.input, font, close_zoom=a.close_zoom)
    tiles = TileSource(cache, a.tiles)
    print("[3/5] Xarita bo'laklari tayyorlanmoqda")
    tiles.prefetch(plan.tile_keys(tiles, a.fps))
    renderer = Renderer(plan, tiles)

    if a.preview:
        pdir = os.path.join(a.output, "preview")
        shutil.rmtree(pdir, ignore_errors=True)
        os.makedirs(pdir)
        times = [0.3]
        hook = timeline.get("hook") or {}
        for ti in hook.get("titles", []):
            times.append(ti["t"] + 0.5)
        for c in hook.get("collages", []):
            times.append(c["t"] + 0.9)
        for sc in plan.scenes:
            times.append(sc["t"] + 0.2)
            for p in sc["people"]:
                times.append(p["t"] + 0.45)
        if a.frames:
            times = [float(x) for x in a.frames.split(",")]
        for t in times:
            if t < timeline["duration"]:
                renderer.frame(t).save(os.path.join(pdir, f"t{t:06.2f}.png"))
        print(f"[preview] {len(times)} ta kadr: {pdir}")
        return

    n = int(timeline["duration"] * a.fps)
    workers = max(1, min(a.workers, n // 30))
    tmp = os.path.join(a.output, "_parts")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    bounds = [round(i * n / workers) for i in range(workers + 1)]
    jobs = [(i, bounds[i], bounds[i + 1], os.path.join(tmp, f"p{i:02d}.mp4")) for i in range(workers)]
    G.update(renderer=renderer, fps=a.fps, W=W, H=H, crf=a.crf, maxrate=a.maxrate)
    print(f"[4/5] {n} kadr chizilmoqda ({workers} jarayon)")
    with mp.get_context("fork").Pool(workers) as pool:
        parts = pool.map(render_chunk, jobs)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    silent = os.path.join(tmp, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent],
                   check=True)

    print("[5/5] Ovoz qo'shilmoqda")
    out = os.path.join(a.output, "final.mp4")
    music = find_music(a.input)
    sfx_wav = None
    if not a.no_sfx and script.get("sfx", True):
        sfx_wav = os.path.join(tmp, "sfx.wav")
        build_track(plan_events(plan), timeline["duration"], sfx_wav)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", voice]
    fc = "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,asplit[v1][v2];"
    mix = ["[v1]"]
    idx = 2
    if music:
        cmd += ["-stream_loop", "-1", "-i", music]
        fc += (f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={a.music_db}dB[m];"
               f"[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];")
        mix.append("[md]")
        idx += 1
    else:
        fc += "[v2]anullsink;"
    if sfx_wav:
        cmd += ["-i", sfx_wav]
        fc += f"[{idx}:a]volume={a.sfx_db}dB[fx];"
        mix.append("[fx]")
    fc += f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,alimiter=limit=0.95[a]"
    cmd += ["-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
            "-t", f"{timeline['duration']:.2f}", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Tayyor: {out}  ({time.time() - t_start:.0f} s)")
    if a.tiles == DEFAULT_TILES:
        print("Eslatma: video tavsifiga yozing — Xarita: Esri, Maxar, Earthstar Geographics.")


if __name__ == "__main__":
    main()
