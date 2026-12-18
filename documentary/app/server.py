"""Web server: upload a voiceover, watch the steps, preview and download the MP4.

    uvicorn app.server:app --host 0.0.0.0 --port 7860
"""

import os
import re
import shutil
import tempfile

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from . import pipeline

app = FastAPI(title="Ummon Hujjatli")


@app.on_event("startup")
def _warm_up():
    """Downloads the Whisper model in the background so the first video starts faster."""
    import threading

    from . import transcribe

    def load():
        try:
            transcribe.get_model(os.environ.get("WHISPER_MODEL", "large-v3"))
        except Exception as exc:  # the job will retry and report the error
            print("Whisper warm-up failed:", exc)
    # Jobs that were running when the server stopped cannot resume.
    for d in os.listdir(pipeline.JOBS_DIR):
        job = pipeline.Job(d)
        if job.state.get("status") in ("running", "waiting", "queued"):
            job.set(status="error", error="Server qayta ishga tushdi. Videoni qaytadan yarating.")
    if os.environ.get("WARM_UP", "1") == "1":
        threading.Thread(target=load, daemon=True).start()
WEB = os.path.join(os.path.dirname(__file__), "web")
MAX_MB = int(os.environ.get("MAX_UPLOAD_MB", "200"))
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac", ".mp4", ".mov", ".webm", ".opus"}


def _save_upload(up, allowed):
    ext = os.path.splitext(up.filename or "")[1].lower()
    if ext not in allowed:
        raise HTTPException(400, f"Fayl turi qo'llab-quvvatlanmaydi: {ext or '?'}")
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
    size = 0
    while True:
        chunk = up.file.read(1 << 20)
        if not chunk:
            break
        size += len(chunk)
        if size > MAX_MB * 1e6:
            tmp.close()
            os.unlink(tmp.name)
            raise HTTPException(413, f"Fayl {MAX_MB} MB dan katta.")
        tmp.write(chunk)
    tmp.close()
    return tmp.name, ext


def _job(job_id):
    if not re.fullmatch(r"[\w-]{6,64}", job_id):
        raise HTTPException(404)
    job = pipeline.Job(job_id)
    if not job.state:
        raise HTTPException(404, "Topilmadi")
    return job


def _public(state):
    plan = state.get("plan") or {}
    ents = plan.get("entities", {})
    shots = []
    for s in plan.get("shots", []):
        shots.append({
            "id": s["id"], "start": s["start"], "end": s["end"], "type": s["type"],
            "text": s.get("text", ""),
            "subjects": [ents.get(q, {}).get("en", q) for q in s.get("entities", [])],
            "media": [{"title": m.get("title", "").replace("File:", ""), "page": m.get("page"),
                       "license": m.get("license"), "author": m.get("author")} for m in s.get("media", [])],
            "stats": [x["text"] for x in s.get("stats", [])],
        })
    return {k: state.get(k) for k in ("id", "status", "step", "progress", "duration", "transcript",
                                       "raw_transcript", "outputs", "error", "filename")} | {
        "log": state.get("log", [])[-60:], "shots": shots,
        "mentions": plan.get("mentions", []), "aspect": state.get("options", {}).get("aspect")}


@app.post("/api/jobs")
def create_job(audio: UploadFile = File(...), script: str = Form(""), aspect: str = Form("9:16"),
               whisper_model: str = Form(""), gemini_key: str = Form(""), style: str = Form("tez"),
               captions: str = Form("1"), music: UploadFile | None = File(None)):
    path, _ = _save_upload(audio, AUDIO_EXT)
    opts = {"script": script[:20000], "aspect": aspect if aspect in ("9:16", "16:9") else "9:16",
            "style": style if style in ("tez", "klassik") else "tez", "captions": captions not in ("0", "", "off"),
            "whisper_model": whisper_model if whisper_model in ("large-v3", "large-v3-turbo", "medium", "small") else ""}
    try:
        job = pipeline.Job.create(path, audio.filename or "voice.mp3", opts)
    finally:
        os.unlink(path)
    if music is not None and music.filename:
        mpath, mext = _save_upload(music, AUDIO_EXT)
        dst = os.path.join(job.dir, "music" + mext)
        shutil.move(mpath, dst)
        opts["music_path"] = dst
        job.set(options=opts)
    job.secrets = {"gemini_key": gemini_key.strip()} if gemini_key.strip() else {}
    pipeline.start(job)
    return {"id": job.id}


@app.get("/api/jobs/{job_id}")
def get_job(job_id: str):
    return JSONResponse(_public(_job(job_id).state))


@app.get("/api/jobs")
def list_jobs():
    out = []
    for d in sorted(os.listdir(pipeline.JOBS_DIR), reverse=True)[:20]:
        st = pipeline.Job(d).state
        if st:
            out.append({"id": d, "filename": st.get("filename"), "status": st.get("status"),
                        "outputs": st.get("outputs", {})})
    return out


@app.post("/api/jobs/{job_id}/scenes/{idx}/regenerate")
def regenerate(job_id: str, idx: int):
    job = _job(job_id)
    if job.state.get("status") not in ("done", "error"):
        raise HTTPException(409, "Avval joriy ish tugashini kuting.")
    if not (0 <= idx < len(job.state.get("plan", {}).get("shots", []))):
        raise HTTPException(404)
    job.set(status="running", step="render", progress=0.0)
    pipeline.start(job, "regenerate_scene", idx=idx)
    return {"ok": True}


@app.post("/api/jobs/{job_id}/export")
def export(job_id: str, aspect: str = Form("16:9")):
    job = _job(job_id)
    if aspect not in ("9:16", "16:9"):
        raise HTTPException(400)
    if job.state.get("status") not in ("done", "error") or not job.state.get("plan"):
        raise HTTPException(409, "Avval joriy ish tugashini kuting.")

    def run():
        try:
            with pipeline._queue_lock:
                job.render_video(aspect)
            job.set(status="done", step="done")
        except Exception as exc:
            job.set(status="error", error=str(exc))
    job.set(status="running", step="render", progress=0.0)
    import threading
    threading.Thread(target=run, daemon=True).start()
    return {"ok": True}


@app.get("/api/jobs/{job_id}/file/{name}")
def get_file(job_id: str, name: str, download: int = 0):
    job = _job(job_id)
    allowed = set((job.state.get("outputs") or {}).values()) | {"credits.txt", "sources.json"}
    m = re.fullmatch(r"thumb_(\d{3})\.jpg", name)
    if m:
        aspect = job.state.get("options", {}).get("aspect", "9:16").replace(":", "x")
        path = os.path.join(job.dir, "segments_" + aspect, name)
    elif name in allowed:
        path = os.path.join(job.dir, name)
    else:
        raise HTTPException(404)
    if not os.path.exists(path):
        raise HTTPException(404)
    headers = {"Cache-Control": "no-store"}
    return FileResponse(path, headers=headers, filename=name if download else None)


app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
