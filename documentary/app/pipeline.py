"""The whole automatic pipeline, step by step, with progress saved to job.json.

STEP 1 upload -> STEP 2 transcription -> STEP 3 visual research -> STEP 4 timeline
-> STEP 5 render -> STEP 6 MP4 ready.
"""

import os
import shutil
import threading
import time
import traceback
import uuid

from . import analyze, audio, fast, maps, render, research, transcribe
from .common import DEADLINE, SIZES, WORK_DIR, load_json, save_json

JOBS_DIR = os.path.join(WORK_DIR, "jobs")
os.makedirs(JOBS_DIR, exist_ok=True)
_queue_lock = threading.Lock()  # one heavy job at a time (free CPU servers are small)

STEPS = ["upload", "transcribe", "timeline", "research", "render", "done"]


class Job:
    def __init__(self, job_id):
        self.id = job_id
        self.dir = os.path.join(JOBS_DIR, job_id)
        self.path = os.path.join(self.dir, "job.json")
        self.state = load_json(self.path, {})
        self.secrets = {}  # e.g. a Gemini key: kept in memory only, never written to disk
        self._lock = threading.Lock()

    @classmethod
    def create(cls, audio_src, filename, options):
        job_id = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6]
        job = cls(job_id)
        os.makedirs(job.dir, exist_ok=True)
        ext = os.path.splitext(filename)[1].lower() or ".mp3"
        dst = os.path.join(job.dir, "voice" + ext)
        shutil.copyfile(audio_src, dst)
        job.state = {"id": job_id, "created": time.time(), "filename": filename, "voice": dst,
                     "options": options, "step": "upload", "progress": 0.0, "status": "queued",
                     "log": [], "outputs": {}}
        job.save()
        return job

    def save(self):
        with self._lock:
            save_json(self.path, self.state)

    def log(self, msg):
        print(f"[{self.id}] {msg}", flush=True)
        self.state.setdefault("log", []).append(f"{time.strftime('%H:%M:%S')} {msg}")
        self.save()

    def set(self, **kw):
        self.state.update(kw)
        self.save()

    # ------------------------------------------------------------ steps

    def run(self):
        try:
            self.set(status="waiting")
            with _queue_lock:
                self.set(status="running")
                self._run()
            self.set(status="done", step="done", progress=1.0)
        except Exception as exc:
            traceback.print_exc()
            self.log("Xato: " + str(exc))
            self.set(status="error", error=str(exc))

    def _run(self):
        opts = self.state["options"]
        voice = self.state["voice"]
        dur = transcribe.audio_duration(voice)
        self.set(duration=dur)
        self.log(f"Audio: {dur:.1f} s")

        # STEP 2: speech to text with word timings
        if not self.state.get("words"):
            self.set(step="transcribe", progress=0.0)
            model = opts.get("whisper_model") or os.environ.get("WHISPER_MODEL", "large-v3")
            self.log(f"Whisper ({model}) nutqni matnga aylantirmoqda...")
            words = transcribe.transcribe(voice, model, opts.get("language") or "uz",
                                          progress=lambda p: self.set(progress=p))
            raw_text = " ".join(w["w"] for w in words)
            if (opts.get("script") or "").strip():
                self.log("Ssenariy matni Whisper vaqtlariga moslandi.")
                words = transcribe.align_script(words, opts["script"])
            self.set(words=words, raw_transcript=raw_text,
                     transcript=" ".join(w["w"] for w in words))

        # STEP 3: understand the narration -> timeline of shots
        self.set(step="timeline", progress=0.0)
        self.log("Matn tahlil qilinmoqda: shaxslar, davlatlar, shaharlar...")
        plan = analyze.plan(self.state["words"], dur, gemini_key=self.secrets.get("gemini_key") or
                            os.environ.get("GEMINI_API_KEY"), progress=lambda p: self.set(progress=p),
                            log=self.log)
        if opts.get("style", "tez") == "tez":
            ents = plan["entities"]
            mentions = [dict(ents[m["qid"]], t=m["t"]) for m in plan["mentions"] if m["qid"] in ents]
            tl = fast.build(self.state["words"], dur, mentions, plan["topic"], ents)
            for seg in tl["segments"]:
                for q in (seg.get("focus"), seg.get("country")):
                    if q and q not in ents:
                        e = analyze.wd.entity(q)
                        if e:
                            ents[q] = e
            plan.update(style="tez", timeline=tl, shots=fast.shots_for_ui(tl, ents, dur))
            self.log(f"Tez uslub: {len(tl['segments'])} ta xarita bo'lagi, {len(tl['cards'])} ta kartochka.")
        self.set(plan=plan)
        self.log(f"{len(plan['shots'])} ta sahna rejalashtirildi.")

        # STEP 4: visual research (bounded in time; missing photos fall back to maps)
        self.set(step="research", progress=0.0)
        DEADLINE["t"] = time.time() + float(os.environ.get("RESEARCH_BUDGET_S", "600"))
        try:
            self.research(plan)
        finally:
            DEADLINE["t"] = None

        # STEP 5: render
        self.render_video(opts.get("aspect", "9:16"))

    def research(self, plan):
        ents = plan["entities"]
        shots = plan["shots"]
        cache = {}
        research.prefetch_info([ents[q] for s in shots for q in s["entities"] if q in ents])
        photo_ents = {q for s in shots if s["type"] == "photo" for q in s["entities"]}
        for k, shot in enumerate(shots):
            media = []
            for q in shot["entities"]:
                ent = ents.get(q)
                if not ent:
                    continue
                if shot["type"] == "map" and ent["kind"] == "country":
                    continue  # the map itself is the visual
                if q not in cache:
                    found = research.media_for_entity(ent, extras=q in photo_ents)
                    if ent["kind"] == "event":
                        found += research.archival_videos(ent)
                    cache[q] = found
                found = cache[q]
                if shot["type"] == "card":
                    v = shot.get("variant", 0)
                    if v and q not in photo_ents:
                        found = cache[q] = research.media_for_entity(ent, extras=True)
                        photo_ents.add(q)
                    order = ([m for m in found if m["role"] == "main"] + [m for m in found if m["role"] == "extra"] +
                             [m for m in found if m["role"] == "logo"])
                    picks = order[v:v + 1]
                elif shot["type"] in ("portrait", "gallery") or (shot["type"] == "map"):
                    picks = [m for m in found if m["role"] == "main"][:1] or \
                        ([m for m in found if m["role"] in ("extra",)][:1] if ent["kind"] != "person" else [])
                else:
                    picks = [m for m in found if m["role"] in ("main", "extra")][:4] + \
                        [m for m in found if m["role"] == "logo"][:1]
                    vids = [m for m in found if m["role"] == "video"]
                    if vids and ent["kind"] == "event":
                        picks.append(vids[0])
                        shot["use_video"] = True
                alt = [m for m in found if m not in picks and m["role"] in ("main", "extra")]
                for m in picks:
                    m = dict(m)
                    m["path"] = research.fetch_media(m)
                    if m["path"]:
                        media.append(m)
                shot.setdefault("alternatives", [])
                shot["alternatives"] += [dict(m) for m in alt[:6]]
            shot["media"] = media
            self.set(progress=(k + 1) / len(shots), plan=plan)
            names = ", ".join(m.get("entity_name", "") + " → " + m["title"].replace("File:", "") for m in media)
            if names:
                self.log(f"Sahna {k + 1}: {names}")
        self.set(plan=plan)

    def render_video(self, aspect="9:16", only=None, only_range=None):
        plan = self.state["plan"]
        W, H = SIZES.get(aspect, SIZES["9:16"])
        self.set(step="render", progress=0.0)
        seg_dir = os.path.join(self.dir, "segments_" + aspect.replace(":", "x"))
        self.log(f"Video render qilinmoqda ({W}x{H}, 30 FPS)...")
        t0 = time.time()
        if plan.get("style") == "tez":
            dur = self.state["duration"]
            n = render.render_fast(plan, self.state["words"], dur, W, H, seg_dir, only_range=only_range,
                                   captions=self.state["options"].get("captions", True), log=self.log,
                                   progress_cb=lambda p: self.set(progress=p * 0.92))
            self.log(f"Kadrlar tayyor ({time.time() - t0:.0f} s). Ovoz, musiqa va effektlar aralashtirilmoqda...")
            mix_path = os.path.join(self.dir, "mix.m4a")
            if not os.path.exists(mix_path):
                audio.mix(self.state["voice"], mix_path, plan["shots"], dur, self.dir,
                          music_path=self.state["options"].get("music_path"), events=fast.events_for_sound(plan))
            out = os.path.join(self.dir, f"hujjatli_{aspect.replace(':', 'x')}.mp4")
            render.concat_chunks(seg_dir, n, mix_path, out)
            outputs = dict(self.state.get("outputs", {}))
            outputs[aspect] = os.path.basename(out)
            self.set(outputs=outputs, progress=1.0)
            self.write_sources()
            self.log(f"Tayyor: {os.path.basename(out)} ({os.path.getsize(out) / 1e6:.1f} MB)")
            return
        render.render_all(plan, W, H, seg_dir, only=only, log=self.log,
                          progress_cb=lambda p: self.set(progress=p * 0.92))
        self.log(f"Kadrlar tayyor ({time.time() - t0:.0f} s). Ovoz, musiqa va effektlar aralashtirilmoqda...")
        mix_path = os.path.join(self.dir, "mix.m4a")
        if not os.path.exists(mix_path) or only is not None:
            audio.mix(self.state["voice"], mix_path, plan["shots"], self.state["duration"], self.dir,
                      music_path=self.state["options"].get("music_path"))
        out = os.path.join(self.dir, f"hujjatli_{aspect.replace(':', 'x')}.mp4")
        render.concat_and_mux(seg_dir, len(plan["shots"]), mix_path, out)
        outputs = dict(self.state.get("outputs", {}))
        outputs[aspect] = os.path.basename(out)
        self.set(outputs=outputs, progress=1.0)
        self.write_sources()
        self.log(f"Tayyor: {os.path.basename(out)} ({os.path.getsize(out) / 1e6:.1f} MB)")

    def write_sources(self):
        plan = self.state["plan"]
        items = []
        for s in plan["shots"]:
            for m in s.get("media", []):
                items.append({"scene": s["id"] + 1, "subject": m.get("entity_name"), "title": m.get("title"),
                              "page": m.get("page"), "author": m.get("author"), "license": m.get("license"),
                              "source": m.get("source")})
        maps_credit = maps.credits_used() or [maps.PROVIDERS[0]["credit"]]
        data = {"media": items, "maps": maps_credit + ["Borders: Natural Earth (public domain)"],
                "entities": "Wikidata (CC0)", "music": "Generated by Ummon (no third-party music)"}
        save_json(os.path.join(self.dir, "sources.json"), data)
        lines = ["Manbalar / Sources", ""]
        seen = set()
        for it in items:
            key = it["page"]
            if key in seen:
                continue
            seen.add(key)
            lines.append(f"- {it['subject']}: {it['title'].replace('File:', '')} — {it['author'] or 'unknown'}, "
                         f"{it['license']}, {it['source']} ({it['page']})")
        lines += ["", "Xarita / Maps: " + "; ".join(data["maps"]), "Ma'lumotlar / Data: Wikidata (CC0)",
                  "Musiqa va effektlar / Music & SFX: Ummon (generated)"]
        with open(os.path.join(self.dir, "credits.txt"), "w") as fh:
            fh.write("\n".join(lines) + "\n")

    def regenerate_scene(self, idx, aspect=None):
        """Picks another real photo for one scene (or a new camera move) and re-renders it."""
        plan = self.state["plan"]
        shot = plan["shots"][idx]
        if plan.get("style") == "tez":
            return self._regenerate_fast(idx, aspect)
        alts = shot.get("alternatives") or []
        if alts and shot["type"] in ("photo", "portrait", "map"):
            nxt = alts.pop(0)
            nxt["path"] = research.fetch_media(nxt)
            if nxt["path"]:
                old = [m for m in shot.get("media", []) if m.get("role") != "logo"]
                logos = [m for m in shot.get("media", []) if m.get("role") == "logo"]
                shot["media"] = [nxt] + logos
                alts.extend(old)
        else:
            shot["pick"] = shot.get("pick", 0) + 1
            shot["dir"] = -shot.get("dir", 1)
        self.set(plan=plan, status="running")
        aspects = [aspect] if aspect else list(self.state.get("outputs", {}).keys()) or ["9:16"]
        try:
            with _queue_lock:
                for a in aspects:
                    self.render_video(a, only=[idx])
            self.set(status="done", step="done")
        except Exception as exc:
            traceback.print_exc()
            self.set(status="error", error=str(exc))


def _regen_fast(job, idx, aspect):
    plan = job.state["plan"]
    shot = plan["shots"][idx]
    rng = None
    if shot["type"] == "card" and shot["entities"]:
        ent = plan["entities"].get(shot["entities"][0])
        alts = [m for m in shot.get("alternatives") or [] if m.get("role") in ("main", "extra")]
        if not alts and ent:
            used = {m["title"] for m in shot.get("media", [])}
            alts = [m for m in research.media_for_entity(ent, extras=True)
                    if m["title"] not in used and m["role"] in ("main", "extra")]
        while alts:
            nxt = dict(alts.pop(0))
            nxt["path"] = research.fetch_media(nxt)
            if nxt["path"]:
                alts.extend(dict(m) for m in shot.get("media", []))
                shot["media"] = [nxt]
                break
        shot["alternatives"] = alts
        rng = (shot["start"] - 0.5, shot["end"] + 2.5)
    else:
        # Map: give that country another colour.
        q = shot.get("focus")
        cols = plan["timeline"]["colors"]
        if q in cols:
            cols[q] = fast.PALETTE[(fast.PALETTE.index(cols[q]) + 1) % len(fast.PALETTE)] \
                if cols[q] in fast.PALETTE else fast.PALETTE[0]
    job.set(plan=plan, status="running")
    aspects = [aspect] if aspect else list(job.state.get("outputs", {}).keys()) or ["9:16"]
    try:
        with _queue_lock:
            for a in aspects:
                job.render_video(a, only_range=rng)
        job.set(status="done", step="done")
    except Exception as exc:
        traceback.print_exc()
        job.set(status="error", error=str(exc))


Job._regenerate_fast = lambda self, idx, aspect=None: _regen_fast(self, idx, aspect)


def start(job, target="run", **kw):
    th = threading.Thread(target=getattr(job, target), kwargs=kw, daemon=True)
    th.start()
    return th
